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


class LightController(Node):
    def __init__(self):
        super().__init__('light_contrl')
        self.bridge = CvBridge()
        
        self.image_sub = self.create_subscription(
            Image,
            '/camera/zed/rgb/image_rect_color',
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
        self.get_logger().info('Light controller node started')

    def image_callback(self, msg):
        # Image processing callback
        # This is a placeholder - the original code was incomplete
        # Add your light control logic here
        cv2.waitKey(3)


def main(args=None):
    rclpy.init(args=args)
    node = LightController()
    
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
