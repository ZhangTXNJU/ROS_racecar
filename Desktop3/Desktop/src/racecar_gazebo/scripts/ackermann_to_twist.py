#!/usr/bin/env python3

import rclpy
from rclpy.node import Node
from ackermann_msgs.msg import AckermannDriveStamped
from geometry_msgs.msg import Twist
import math

class AckermannToTwist(Node):
    def __init__(self):
        super().__init__('ackermann_to_twist')
        
        # Subscribe to the topic published by keyboard_teleop
        self.subscription = self.create_subscription(
            AckermannDriveStamped,
            '/vesc/ackermann_cmd_mux/input/teleop', 
            self.listener_callback,
            10)
            
        # Also subscribe to the topic used by findLine.cpp (legacy)
        self.subscription_legacy = self.create_subscription(
            AckermannDriveStamped,
            '/vesc/low_level/ackermann_cmd_mux/input/teleop', 
            self.listener_callback,
            10)

        # Publish to cmd_vel for Gazebo plugin
        self.publisher_ = self.create_publisher(Twist, '/cmd_vel', 10)
        
        self.wheelbase = 0.335 # Standard MIT Racecar wheelbase
        self.get_logger().info('Ackermann to Twist converter started.')

    def listener_callback(self, msg):
        twist = Twist()
        speed = msg.drive.speed
        steering_angle = msg.drive.steering_angle
        
        # Limit steering angle
        max_steer = 0.65 # Safe limit
        if steering_angle > max_steer: steering_angle = max_steer
        if steering_angle < -max_steer: steering_angle = -max_steer

        twist.linear.x = speed
        
        # Calculate angular velocity (yaw rate)
        # Omega = (v / L) * tan(delta)
        if abs(speed) > 0.01:
            twist.angular.z = (speed / self.wheelbase) * math.tan(steering_angle)
        else:
            # If speed is zero, we can't turn in place with Ackermann, but for simulation 
            # we might want to show wheel turning? 
            # The standard plugin needs speed to turn. 
            twist.angular.z = 0.0
            
        self.publisher_.publish(twist)

def main(args=None):
    rclpy.init(args=args)
    node = AckermannToTwist()
    try:
        rclpy.spin(node)
    except KeyboardInterrupt:
        pass
    finally:
        node.destroy_node()
        rclpy.shutdown()

if __name__ == '__main__':
    main()
