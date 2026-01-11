import rclpy
from rclpy.node import Node
from std_msgs.msg import Float32
from ackermann_msgs.msg import AckermannDriveStamped

class PIDController(Node):
    def __init__(self):
        super().__init__('pid_controller')

        self.create_subscription(Float32, '/pid_error', self.pid_callback, 10)
        self.drive_pub = self.create_publisher(AckermannDriveStamped, '/drive', 10)

        self.Kp = 1.0
        self.Ki = 0.0
        self.Kd = 0.5

        self.prev_error = 0.0
        self.integral = 0.0

    def pid_callback(self, msg):
        error = msg.data
        self.integral += error
        derivative = error - self.prev_error

        angle = self.Kp * error + self.Ki * self.integral + self.Kd * derivative

        drive_msg = AckermannDriveStamped()
        drive_msg.drive.steering_angle = angle
        drive_msg.drive.speed = 1.0

        self.drive_pub.publish(drive_msg)
        self.prev_error = error

def main(args=None):
    rclpy.init(args=args)
    node = PIDController()
    rclpy.spin(node)
    node.destroy_node()
    rclpy.shutdown()
