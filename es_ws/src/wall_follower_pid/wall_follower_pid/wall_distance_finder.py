import rclpy
from rclpy.node import Node
from sensor_msgs.msg import LaserScan
from std_msgs.msg import Float32

class WallDistanceFinder(Node):
    def __init__(self):
        super().__init__('wall_distance_finder')
        self.subscription = self.create_subscription(
            LaserScan, '/scan', self.scan_callback, 10)
        self.error_pub = self.create_publisher(Float32, '/pid_error', 10)
        self.desired_distance = 0.7  # 期望离墙距离

    def scan_callback(self, msg):
        # 使用右侧方向的激光数据
        right_idx = 350  
        distance = msg.ranges[right_idx]

        error = self.desired_distance - distance
        self.error_pub.publish(Float32(data=error))

def main(args=None):
    rclpy.init(args=args)
    node = WallDistanceFinder()
    rclpy.spin(node)
    node.destroy_node()
    rclpy.shutdown()
