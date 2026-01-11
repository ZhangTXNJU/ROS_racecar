# F1TENTH 项目 ROS1→ROS2 迁移实施指南

## 🔄 迁移策略

本项目采用**渐进式迁移策略**：
1. 更新 `package.xml` 和 `CMakeLists.txt`
2. 逐个转换 Python 脚本
3. 创建 ROS2 launch 文件
4. 测试和验证

---

## 第 1 步：更新项目配置文件

### 1.1 更新 `package.xml`

所有 3 个包的 `package.xml` 都需要从 ROS1 格式升级。

**racecar_control/package.xml**
```xml
<?xml version="1.0"?>
<package format="2">
  <name>racecar_control</name>
  <version>0.0.1</version>
  <description>Racecar control package for ROS2</description>
  <maintainer email="user@example.com">Your Name</maintainer>
  <license>Apache-2.0</license>

  <buildtool_depend>ament_cmake</buildtool_depend>
  <buildtool_depend>ament_cmake_python</buildtool_depend>

  <depend>rclpy</depend>
  <depend>ackermann_msgs</depend>
  <depend>geometry_msgs</depend>
  <depend>std_msgs</depend>

  <exec_depend>rclpy</exec_depend>
  <exec_depend>ackermann_msgs</exec_depend>

  <export>
    <build_type>ament_cmake</build_type>
  </export>
</package>
```

**racecar_gazebo/package.xml**
```xml
<?xml version="1.0"?>
<package format="2">
  <name>racecar_gazebo</name>
  <version>0.0.1</version>
  <description>Gazebo simulation for racecar</description>
  <maintainer email="user@example.com">Your Name</maintainer>
  <license>Apache-2.0</license>

  <buildtool_depend>ament_cmake</buildtool_depend>
  <buildtool_depend>ament_cmake_python</buildtool_depend>

  <depend>rclpy</depend>
  <depend>gazebo_ros</depend>
  <depend>nav_msgs</depend>
  <depend>geometry_msgs</depend>
  <depend>ackermann_msgs</depend>
  <depend>sensor_msgs</depend>
  <depend>std_msgs</depend>
  <depend>tf2</depend>

  <exec_depend>rclpy</exec_depend>
  <exec_depend>gazebo_ros</exec_depend>

  <export>
    <build_type>ament_cmake</build_type>
  </export>
</package>
```

**racecar_description/package.xml**
```xml
<?xml version="1.0"?>
<package format="2">
  <name>racecar_description</name>
  <version>0.0.1</version>
  <description>URDF and model files for F1TENTH racecar</description>
  <maintainer email="user@example.com">Your Name</maintainer>
  <license>Apache-2.0</license>

  <buildtool_depend>ament_cmake</buildtool_depend>

  <export>
    <build_type>ament_cmake</build_type>
  </export>
</package>
```

---

## 第 2 步：转换 Python 脚本

### 2.1 键盘遥控脚本 (keyboard_teleop.py)

**原 ROS1 版本问题：**
- 使用 `rospy`
- 直接发布到 topic

**ROS2 迁移版本：**

```python
#!/usr/bin/env python3

import rclpy
from rclpy.node import Node
from ackermann_msgs.msg import AckermannDriveStamped
from geometry_msgs.msg import Twist

import sys
import select
import termios
import tty

class KeyboardTeleop(Node):
    def __init__(self):
        super().__init__('keyboard_teleop')
        
        self.publisher = self.create_publisher(
            AckermannDriveStamped,
            '/vesc/ackermann_cmd_mux/input/teleop',
            10
        )
        
        self.speed = 0.5
        self.steering = 0.25
        self.max_speed = 1.0
        self.max_steering = 0.5
        
        print(self._banner())
    
    def _banner(self):
        return """
Reading from the keyboard and Publishing to AckermannDriveStamped!
------------------------------------------------------------------
Moving around:
        w
   a    s    d
        
w/s: increase/decrease speed
a/d: steer left/right
space: stop
CTRL-C to quit
"""
    
    def send_command(self, speed, steering_angle):
        msg = AckermannDriveStamped()
        msg.header.stamp = self.get_clock().now().to_msg()
        msg.drive.speed = float(speed)
        msg.drive.steering_angle = float(steering_angle)
        self.publisher.publish(msg)
    
    def get_key(self):
        tty.setraw(sys.stdin.fileno())
        select.select([sys.stdin], [], [], 0)
        key = sys.stdin.read(1)
        termios.tcsetattr(sys.stdin, termios.TCSADRAIN, self.settings)
        return key
    
    def run(self):
        self.settings = termios.tcgetattr(sys.stdin)
        
        try:
            while True:
                key = self.get_key()
                
                if key == 'w':
                    self.speed = min(self.speed + 0.05, self.max_speed)
                    print(f"Speed: {self.speed:.2f}")
                elif key == 's':
                    self.speed = max(self.speed - 0.05, -self.max_speed)
                    print(f"Speed: {self.speed:.2f}")
                elif key == 'a':
                    self.steering = min(self.steering + 0.05, self.max_steering)
                    print(f"Steering: {self.steering:.2f}")
                elif key == 'd':
                    self.steering = max(self.steering - 0.05, -self.max_steering)
                    print(f"Steering: {self.steering:.2f}")
                elif key == ' ':
                    self.speed = 0.0
                    self.steering = 0.0
                    print("Stop")
                elif key == '\x03':
                    break
                
                self.send_command(self.speed, self.steering)
        
        except KeyboardInterrupt:
            pass
        finally:
            termios.tcsetattr(sys.stdin, termios.TCSADRAIN, self.settings)
            self.send_command(0.0, 0.0)
            print("\nExiting...")

def main(args=None):
    rclpy.init(args=args)
    node = KeyboardTeleop()
    node.run()
    node.destroy_node()
    rclpy.shutdown()

if __name__ == '__main__':
    main()
```

### 2.2 路径追踪脚本 (path_pursuit.py)

**ROS2 迁移版本（核心部分）：**

```python
#!/usr/bin/env python3

import rclpy
from rclpy.node import Node
from nav_msgs.msg import Path, Odometry
from ackermann_msgs.msg import AckermannDriveStamped
from geometry_msgs.msg import PoseStamped

import math
import numpy as np
from numpy import linalg as LA
from tf_transformations import euler_from_quaternion

class PathPursuit(Node):
    def __init__(self):
        super().__init__('path_pursuit')
        
        # 参数配置
        self.declare_parameter('max_velocity', 0.5)
        self.declare_parameter('lookahead_distance', 0.4)
        
        self.max_velocity = self.get_parameter('max_velocity').value
        self.lookahead_distance = self.get_parameter('lookahead_distance').value
        
        # 订阅者
        self.current_pose_sub = self.create_subscription(
            Odometry,
            '/pf/pose/odom',
            self.callback_read_current_position,
            10
        )
        
        self.path_sub = self.create_subscription(
            Path,
            '/move_base/TebLocalPlannerROS/global_plan',
            self.callback_read_path,
            10
        )
        
        # 发布者
        self.cmd_publisher = self.create_publisher(
            AckermannDriveStamped,
            '/vesc/low_level/ackermann_cmd_mux/input/navigation',
            10
        )
        
        # 状态变量
        self.current_pose = None
        self.path_info = []
        self.goal = None
        
        self.get_logger().info("Path Pursuit Node initialized")
    
    def callback_read_path(self, data):
        """处理接收到的路径"""
        self.path_info = []
        for path_pose in data.poses:
            x = path_pose.pose.position.x
            y = path_pose.pose.position.y
            qx = path_pose.pose.orientation.x
            qy = path_pose.pose.orientation.y
            qz = path_pose.pose.orientation.z
            qw = path_pose.pose.orientation.w
            
            euler = euler_from_quaternion([qx, qy, qz, qw])
            yaw = euler[2]
            
            self.path_info.append([x, y, yaw])
        
        if self.path_info:
            self.goal = self.path_info[-1]
    
    def callback_read_current_position(self, data):
        """处理当前位置"""
        self.current_pose = data.pose.pose
    
    def compute_control(self):
        """计算控制命令"""
        if self.current_pose is None or not self.path_info:
            return 0.0, 0.0
        
        # 这里添加 Pure Pursuit 算法实现
        # 简化版本：直接跟踪路径
        
        current_x = self.current_pose.position.x
        current_y = self.current_pose.position.y
        
        # 寻找最近的路径点
        min_dist = float('inf')
        nearest_idx = 0
        for i, pose in enumerate(self.path_info):
            dist = math.sqrt((pose[0] - current_x)**2 + (pose[1] - current_y)**2)
            if dist < min_dist:
                min_dist = dist
                nearest_idx = i
        
        # 选择前向参考点
        lookahead_idx = min(nearest_idx + 5, len(self.path_info) - 1)
        target_x = self.path_info[lookahead_idx][0]
        target_y = self.path_info[lookahead_idx][1]
        
        # 计算方向误差
        dx = target_x - current_x
        dy = target_y - current_y
        target_angle = math.atan2(dy, dx)
        
        # 获取当前朝向
        qx = self.current_pose.orientation.x
        qy = self.current_pose.orientation.y
        qz = self.current_pose.orientation.z
        qw = self.current_pose.orientation.w
        euler = euler_from_quaternion([qx, qy, qz, qw])
        current_yaw = euler[2]
        
        # 计算转向角
        angle_diff = target_angle - current_yaw
        angle_diff = math.atan2(math.sin(angle_diff), math.cos(angle_diff))
        steering = min(max(angle_diff, -0.5), 0.5)
        
        return self.max_velocity, steering
    
    def run(self):
        """主循环"""
        rate = self.create_rate(10)  # 10 Hz
        
        while rclpy.ok():
            speed, steering = self.compute_control()
            
            msg = AckermannDriveStamped()
            msg.header.stamp = self.get_clock().now().to_msg()
            msg.drive.speed = speed
            msg.drive.steering_angle = steering
            
            self.cmd_publisher.publish(msg)
            rate.sleep()

def main(args=None):
    rclpy.init(args=args)
    node = PathPursuit()
    node.run()
    node.destroy_node()
    rclpy.shutdown()

if __name__ == '__main__':
    main()
```

### 2.3 里程计发布脚本 (gazebo_odometry.py)

```python
#!/usr/bin/env python3

import rclpy
from rclpy.node import Node
from nav_msgs.msg import Odometry
from gazebo_msgs.msg import LinkStates
from geometry_msgs.msg import Pose, Twist, Transform, TransformStamped, Vector3, Quaternion
from std_msgs.msg import Header
from tf_transformations import quaternion_from_euler
import math

class GazeboOdometryNode(Node):
    def __init__(self):
        super().__init__('gazebo_odometry_node')
        
        self.pub_odom = self.create_publisher(Odometry, '/vesc/odom', 10)
        self.pub_tf = self.create_publisher(TransformStamped, '/tf', 10)
        
        self.link_states_sub = self.create_subscription(
            LinkStates,
            '/gazebo/link_states',
            self.link_states_callback,
            10
        )
        
        self.last_time = self.get_clock().now()
        self.last_x = 0.0
        self.last_y = 0.0
        self.last_yaw = 0.0
        self.vx = 0.0
        self.vy = 0.0
        self.vyaw = 0.0
        
        # 创建定时器用于发布里程计
        self.create_timer(0.05, self.publish_odom)
    
    def link_states_callback(self, msg):
        """处理 Gazebo link states"""
        # 查找 racecar 的索引
        try:
            idx = msg.name.index('racecar::base_link')
        except ValueError:
            return
        
        # 获取位置和速度
        current_time = self.get_clock().now()
        dt = (current_time - self.last_time).nanoseconds / 1e9
        
        x = msg.pose[idx].position.x
        y = msg.pose[idx].position.y
        vx = msg.twist[idx].linear.x
        vy = msg.twist[idx].linear.y
        
        # 更新速度
        if dt > 0:
            self.vx = vx
            self.vy = vy
        
        # 存储当前状态
        self.last_x = x
        self.last_y = y
        self.last_time = current_time
    
    def publish_odom(self):
        """发布里程计消息"""
        current_time = self.get_clock().now()
        
        odom = Odometry()
        odom.header.stamp = current_time.to_msg()
        odom.header.frame_id = 'odom'
        odom.child_frame_id = 'base_link'
        
        odom.pose.pose.position.x = self.last_x
        odom.pose.pose.position.y = self.last_y
        odom.pose.pose.position.z = 0.0
        
        q = quaternion_from_euler(0, 0, self.last_yaw)
        odom.pose.pose.orientation.x = q[0]
        odom.pose.pose.orientation.y = q[1]
        odom.pose.pose.orientation.z = q[2]
        odom.pose.pose.orientation.w = q[3]
        
        odom.twist.twist.linear.x = self.vx
        odom.twist.twist.linear.y = self.vy
        odom.twist.twist.angular.z = self.vyaw
        
        self.pub_odom.publish(odom)

def main(args=None):
    rclpy.init(args=args)
    node = GazeboOdometryNode()
    rclpy.spin(node)
    node.destroy_node()
    rclpy.shutdown()

if __name__ == '__main__':
    main()
```

---

## 第 3 步：CMakeLists.txt 更新

**racecar_control/CMakeLists.txt**

```cmake
cmake_minimum_required(VERSION 3.5)
project(racecar_control)

if(NOT CMAKE_CXX_STANDARD)
  set(CMAKE_CXX_STANDARD 14)
endif()

find_package(ament_cmake REQUIRED)
find_package(ament_cmake_python REQUIRED)
find_package(rclpy REQUIRED)
find_package(ackermann_msgs REQUIRED)

# Python 执行文件
ament_python_install_package(${PROJECT_NAME})

install(PROGRAMS
  scripts/keyboard_teleop.py
  scripts/servo_commands.py
  DESTINATION lib/${PROJECT_NAME}
)

install(DIRECTORY
  config launch
  DESTINATION share/${PROJECT_NAME}
)

ament_package()
```

**racecar_gazebo/CMakeLists.txt**

```cmake
cmake_minimum_required(VERSION 3.5)
project(racecar_gazebo)

if(NOT CMAKE_CXX_STANDARD)
  set(CMAKE_CXX_STANDARD 14)
endif()

find_package(ament_cmake REQUIRED)
find_package(ament_cmake_python REQUIRED)
find_package(rclpy REQUIRED)
find_package(gazebo_ros REQUIRED)

ament_python_install_package(${PROJECT_NAME})

install(PROGRAMS
  scripts/keyboard_teleop.py
  scripts/path_pursuit.py
  scripts/gazebo_odometry.py
  scripts/findLine.py
  scripts/light_contrl.py
  DESTINATION lib/${PROJECT_NAME}
)

install(DIRECTORY
  config launch worlds scripts
  DESTINATION share/${PROJECT_NAME}
)

ament_package()
```

**racecar_description/CMakeLists.txt**

```cmake
cmake_minimum_required(VERSION 3.5)
project(racecar_description)

find_package(ament_cmake REQUIRED)

install(DIRECTORY
  urdf models meshes
  DESTINATION share/${PROJECT_NAME}
)

ament_package()
```

---

## 第 4 步：创建 ROS2 Launch 文件

### 4.1 主启动文件

**racecar_gazebo/launch/racecar.launch.py**

```python
import os
from launch import LaunchDescription
from launch.actions import IncludeLaunchDescription
from launch.launch_description_sources import PythonLaunchDescriptionSource
from launch_ros.actions import Node
from ament_index_python.packages import get_package_share_directory

def generate_launch_description():
    pkg_gazebo_ros = get_package_share_directory('gazebo_ros')
    pkg_racecar = get_package_share_directory('racecar_gazebo')
    pkg_racecar_desc = get_package_share_directory('racecar_description')
    
    # Gazebo 参数
    gazebo_env = {'GAZEBO_MASTER_URI': 'http://localhost:11345', 
                  'GAZEBO_MODEL_PATH': os.path.join(pkg_racecar, 'models'),
                  'GAZEBO_RESOURCE_PATH': os.path.join(pkg_racecar)}
    
    gazebo = IncludeLaunchDescription(
        PythonLaunchDescriptionSource(
            os.path.join(pkg_gazebo_ros, 'launch', 'gazebo.launch.py')
        ),
        launch_arguments={'world': os.path.join(pkg_racecar, 'worlds', 'racecar_runway.world'),
                          'verbose': 'false'}.items(),
        env=gazebo_env
    )
    
    # 加载机器人模型
    spawn_robot = Node(
        package='gazebo_ros',
        executable='spawn_entity.py',
        arguments=['-entity', 'racecar',
                   '-file', os.path.join(pkg_racecar_desc, 'urdf', 'racecar.xacro'),
                   '-x', '0.0', '-y', '0.0', '-z', '0.1'],
        output='screen'
    )
    
    return LaunchDescription([
        gazebo,
        spawn_robot,
    ])
```

### 4.2 导航启动文件

**racecar_gazebo/launch/racecar_runway_navigation.launch.py**

```python
import os
from launch import LaunchDescription
from launch_ros.actions import Node
from launch.actions import IncludeLaunchDescription
from launch.launch_description_sources import PythonLaunchDescriptionSource
from ament_index_python.packages import get_package_share_directory

def generate_launch_description():
    pkg_racecar = get_package_share_directory('racecar_gazebo')
    
    # 启动 Gazebo
    gazebo_launch = IncludeLaunchDescription(
        PythonLaunchDescriptionSource(
            os.path.join(pkg_racecar, 'launch', 'racecar.launch.py')
        )
    )
    
    # 启动 Nav2
    nav2_launch = IncludeLaunchDescription(
        PythonLaunchDescriptionSource(
            os.path.join(get_package_share_directory('nav2_bringup'), 
                        'launch', 'bringup_launch.py')
        ),
        launch_arguments={'use_sim_time': 'true'}.items()
    )
    
    # 启动定位 (AMCL)
    amcl = Node(
        package='nav2_amcl',
        executable='amcl',
        name='amcl',
        parameters=[os.path.join(pkg_racecar, 'config', 'amcl_params.yaml')],
        remappings=[('/tf', 'tf'), ('/tf_static', 'tf_static')],
        output='screen'
    )
    
    return LaunchDescription([
        gazebo_launch,
        nav2_launch,
        amcl,
    ])
```

### 4.3 RViz 启动文件

**racecar_gazebo/launch/racecar_rviz.launch.py**

```python
import os
from launch import LaunchDescription
from launch_ros.actions import Node
from ament_index_python.packages import get_package_share_directory

def generate_launch_description():
    pkg_racecar = get_package_share_directory('racecar_gazebo')
    rviz_config = os.path.join(pkg_racecar, 'config', 'racecar_rviz.rviz')
    
    rviz = Node(
        package='rviz2',
        executable='rviz2',
        name='rviz2',
        arguments=['-d', rviz_config],
        output='screen'
    )
    
    return LaunchDescription([
        rviz,
    ])
```

---

## 第 5 步：编译和测试

```bash
# 1. 进入工作空间
cd ~/f1tenth_project/racecar_ws

# 2. 安装依赖
rosdep install --from-paths src --ignore-src -r -y

# 3. 编译
colcon build

# 4. 生效环境
source install/setup.bash

# 5. 测试启动
ros2 launch racecar_gazebo racecar.launch.py

# 6. 在另一个终端验证 topic
ros2 topic list
```

---

## 常见迁移问题

| 问题 | 原因 | 解决方案 |
|------|------|--------|
| `ModuleNotFoundError: rclpy` | ROS2 环境未生效 | `source /opt/ros/foxy/setup.bash` |
| `No module named 'tf_transformations'` | 缺少 TF 库 | `pip3 install tf-transformations` |
| Launch 文件格式错误 | XML 格式在 ROS2 中不兼容 | 使用 Python launch 文件 |
| Gazebo 无法找到模型 | 环境变量未设置 | 设置 `GAZEBO_MODEL_PATH` |

