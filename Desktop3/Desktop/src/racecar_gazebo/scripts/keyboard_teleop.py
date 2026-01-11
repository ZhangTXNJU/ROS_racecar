#!/usr/bin/env python3

import sys
import select
import termios
import tty
import rclpy
from rclpy.node import Node
from ackermann_msgs.msg import AckermannDriveStamped

key_bindings = {
    'w': (1.0, 0.0),
    's': (-1.0, 0.0),
    'a': (0.0, 1.0),
    'd': (0.0, -1.0),
    ' ': (0.0, 0.0)
}

class KeyboardTeleop(Node):
    def __init__(self):
        super().__init__('keyboard_teleop')
        self.publisher_ = self.create_publisher(AckermannDriveStamped, '/vesc/ackermann_cmd_mux/input/teleop', 10)
        self.settings = termios.tcgetattr(sys.stdin)
        self.speed = 0.5
        self.turn = 0.25
        self.timer = self.create_timer(0.1, self.loop)
        self.key = None
        self.print_usage()

    def getKey(self):
        tty.setraw(sys.stdin.fileno())
        select.select([sys.stdin], [], [], 0)
        key = sys.stdin.read(1)
        termios.tcsetattr(sys.stdin, termios.TCSADRAIN, self.settings)
        return key

    def print_usage(self):
        print("Control the car:")
        print("w: Forward")
        print("s: Backward")
        print("a: Left")
        print("d: Right")
        print("Space: Stop")
        print("Ctrl+C to quit")

    def loop(self):
        # Non-blocking key check is hard in simple loop without threading or select
        # But here we loop efficiently
        # Actually for teleop usually we block on key inside a loop, creating msgs
        pass

def main(args=None):
    rclpy.init(args=args)
    node = KeyboardTeleop()
    
    # We use a raw loop for input to avoid blocking issues with spin
    # Ideally standard teleop_twist_keyboard approach
    
    try:
        while rclpy.ok():
            key = node.getKey()
            if key == '\x03':
                break
            
            speed = 0.0
            turn = 0.0
            
            if key in key_bindings.keys():
                v = key_bindings[key]
                if key == 'w':
                    speed = node.speed
                elif key == 's':
                    speed = -node.speed
                elif key == 'a':
                    turn = node.turn
                elif key == 'd':
                    turn = -node.turn
                elif key == ' ':
                    speed = 0.0
                    turn = 0.0
            else:
                continue

            msg = AckermannDriveStamped()
            msg.header.stamp = node.get_clock().now().to_msg()
            msg.header.frame_id = 'base_link'
            msg.drive.speed = float(speed)
            msg.drive.steering_angle = float(turn)
            
            node.publisher_.publish(msg)
            
    except Exception as e:
        print(e)
    finally:
        msg = AckermannDriveStamped()
        node.publisher_.publish(msg)
        node.destroy_node()
        rclpy.shutdown()
        termios.tcsetattr(sys.stdin, termios.TCSADRAIN, node.settings)

if __name__ == '__main__':
    main()
