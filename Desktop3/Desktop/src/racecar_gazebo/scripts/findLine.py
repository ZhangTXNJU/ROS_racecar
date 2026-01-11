#!/usr/bin/env python3
# BEGIN ALL

import rclpy
from rclpy.node import Node
import cv2
from cv_bridge import CvBridge
import numpy as np
from sensor_msgs.msg import Image
from std_msgs.msg import Float64
from ackermann_msgs.msg import AckermannDriveStamped


class Follower(Node):
    def __init__(self):
        super().__init__('follower')
        self.bridge = CvBridge()
        
        self.image_sub = self.create_subscription(
            Image,
            '/zed_camera_left_sensor/image_raw',
            self.image_callback,
            10)
        
        self.cmd_vel_pub = self.create_publisher(
            AckermannDriveStamped,
            '/vesc/low_level/ackermann_cmd_mux/input/teleop',
            1)
        
        self.err_pub = self.create_publisher(
            Float64,
            'err',
            1)
        
        self.ack = AckermannDriveStamped()
        self.last_err = 0.0
        self.get_logger().info('Follower node started')

    def image_callback(self, msg):
        image = self.bridge.imgmsg_to_cv2(msg, desired_encoding='bgr8')
        hsv = cv2.cvtColor(image, cv2.COLOR_BGR2HSV)
        
        h, w, d = image.shape
        
        # Try multiple color detection methods
        # Method 1: Detect white/light colored lines
        lower_white = np.array([0, 0, 150])
        upper_white = np.array([180, 60, 255])
        mask_white = cv2.inRange(hsv, lower_white, upper_white)
        
        # Method 2: Detect yellow lines
        lower_yellow = np.array([15, 80, 80])
        upper_yellow = np.array([35, 255, 255])
        mask_yellow = cv2.inRange(hsv, lower_yellow, upper_yellow)
        
        # Method 3: Detect gray road markings (very bright areas)
        gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)
        _, mask_bright = cv2.threshold(gray, 180, 255, cv2.THRESH_BINARY)
        
        # Combine all masks
        mask = cv2.bitwise_or(mask_white, mask_yellow)
        mask = cv2.bitwise_or(mask, mask_bright)
        
        # Only look at the lower portion of the image (where the road is)
        # search_top = int(h * 0.5)
        search_top = 0
        search_bot = h - 5
        mask[0:search_top, 0:w] = 0
        mask[search_bot:h, 0:w] = 0
        
        M = cv2.moments(mask)
        if M['m00'] > 50:  # Lower threshold
            cx = int(M['m10']/M['m00'])
            cy = int(M['m01']/M['m00'])
            cv2.circle(image, (cx, cy), 10, (0, 255, 0), -1)
            cv2.circle(mask, (cx, cy), 10, (255, 255, 255), -1)
            
            # Calculate error from center
            err = cx - w/2
            self.last_err = err
            
            # Slower speed for more stable control
            self.ack.drive.speed = 0.2  # Reduced from 0.5 to 0.2
            # Proportional control with reduced gain
            angle = -float(err) / 700  # Reduced gain for smoother control
            max_angle = 0.4  # Reduced max steering angle
            angle = max(-max_angle, min(max_angle, angle))
            
            self.ack.drive.steering_angle = angle
            self.cmd_vel_pub.publish(self.ack)
            
            self.get_logger().info(f'Line detected: cx={cx}, err={err:.1f}, angle={angle:.3f}')

            err_msg = Float64()
            err_msg.data = float(err)
            self.err_pub.publish(err_msg)
        else:
            # No line detected - just go straight slowly
            self.get_logger().warn(f'No line detected! m00={M["m00"]:.0f}')
            self.ack.drive.speed = 0.15  # Very slow when no line
            self.ack.drive.steering_angle = 0.0
            self.cmd_vel_pub.publish(self.ack)
        
        # Draw search region
        cv2.line(image, (0, search_top), (w, search_top), (0, 0, 255), 2)
        cv2.line(image, (0, search_bot), (w, search_bot), (0, 0, 255), 2)
        
        cv2.imshow("Line Detection", mask)
        cv2.imshow("Camera View", image)
        cv2.waitKey(3)


def main(args=None):
    rclpy.init(args=args)
    node = Follower()
    
    try:
        rclpy.spin(node)
    except KeyboardInterrupt:
        pass
    finally:
        cv2.destroyAllWindows()
        node.destroy_node()
        rclpy.shutdown()


if __name__ == '__main__':
    main()
# END ALL
