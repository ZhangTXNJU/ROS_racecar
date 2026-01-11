#!/usr/bin/env python3

import rclpy
from rclpy.node import Node
from std_msgs.msg import Float64
from ackermann_msgs.msg import AckermannDriveStamped


class ServoCommands(Node):
    def __init__(self):
        super().__init__('servo_commands')
        
        # Publishers for wheel velocity controllers
        self.pub_vel_left_rear_wheel = self.create_publisher(
            Float64, '/racecar/left_rear_wheel_velocity_controller/command', 1)
        self.pub_vel_right_rear_wheel = self.create_publisher(
            Float64, '/racecar/right_rear_wheel_velocity_controller/command', 1)
        self.pub_vel_left_front_wheel = self.create_publisher(
            Float64, '/racecar/left_front_wheel_velocity_controller/command', 1)
        self.pub_vel_right_front_wheel = self.create_publisher(
            Float64, '/racecar/right_front_wheel_velocity_controller/command', 1)
        
        # Publishers for steering hinge position controllers
        self.pub_pos_left_steering_hinge = self.create_publisher(
            Float64, '/racecar/left_steering_hinge_position_controller/command', 1)
        self.pub_pos_right_steering_hinge = self.create_publisher(
            Float64, '/racecar/right_steering_hinge_position_controller/command', 1)
        
        # Subscriber
        self.subscription = self.create_subscription(
            AckermannDriveStamped,
            '/racecar/ackermann_cmd_mux/output',
            self.set_throttle_steer,
            10)
        
        # Also subscribe to the topic used by keyboard_teleop
        self.subscription2 = self.create_subscription(
            AckermannDriveStamped,
            '/vesc/low_level/ackermann_cmd_mux/output',
            self.set_throttle_steer,
            10)
        
        self.get_logger().info('Servo commands node started')

    def set_throttle_steer(self, data):
        # Velocity is in terms of radians per second.
        # Want to go 1 m/s with a wheel of radius 0.05m. This translates to 19.97 radians per second, roughly 20.
        # However, at a multiplication factor of 20 speed is half of what it should be, so doubled to 40.
        throttle = data.drive.speed * 40.0
        steer = data.drive.steering_angle

        vel_msg = Float64()
        pos_msg = Float64()
        
        vel_msg.data = throttle
        self.pub_vel_left_rear_wheel.publish(vel_msg)
        self.pub_vel_right_rear_wheel.publish(vel_msg)
        self.pub_vel_left_front_wheel.publish(vel_msg)
        self.pub_vel_right_front_wheel.publish(vel_msg)
        
        pos_msg.data = steer
        self.pub_pos_left_steering_hinge.publish(pos_msg)
        self.pub_pos_right_steering_hinge.publish(pos_msg)


def main(args=None):
    rclpy.init(args=args)
    node = ServoCommands()
    
    try:
        rclpy.spin(node)
    except KeyboardInterrupt:
        pass
    finally:
        node.destroy_node()
        rclpy.shutdown()


if __name__ == '__main__':
    main()
