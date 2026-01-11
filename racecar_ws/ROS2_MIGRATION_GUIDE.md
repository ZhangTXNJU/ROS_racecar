# F1TENTH 无人车仿真项目 - ROS2 适配指南

## 📋 目录
1. [项目概述](#项目概述)
2. [ROS1 到 ROS2 的迁移](#ros1-到-ros2-的迁移)
3. [环境配置](#环境配置)
4. [项目编译](#项目编译)
5. [运行指南](#运行指南)
6. [常见问题](#常见问题)

---

## 项目概述

### 📌 项目目标
这是一个基于 ROS2 Foxy 和 Gazebo 的自主无人车仿真竞速系统。通过虚拟仿真环境，实现：
- 自主路径规划与导航
- 激光雷达 SLAM 建图
- 动态圈速优化
- 传感器数据融合
- 控制策略优化

### 🎯 核心功能模块

| 模块 | 功能 | ROS2 对应 |
|------|------|---------|
| **racecar_description** | 车辆模型和传感器 URDF | URDF 格式兼容 ROS2 |
| **racecar_gazebo** | 仿真环境、路径规划、SLAM | launch 文件需改写 |
| **racecar_control** | 车辆控制、遥控 | Python 脚本需迁移 |
| **system** | ROS 消息和驱动 | 需要 ROS2 版本 |

### 🏗️ 系统架构

```
┌─────────────────────────────────────┐
│      ROS2 节点通信层 (DDS)          │
├─────────────────────────────────────┤
│   传感器模块          控制模块       │
│  - 激光雷达        - 车辆控制      │
│  - 摄像头          - 键盘遥控      │
│  - IMU/里程计      - 速度控制      │
├─────────────────────────────────────┤
│         Gazebo 仿真引擎             │
│  (物理模拟、碰撞检测、传感器模拟)  │
├─────────────────────────────────────┤
│     算法层                          │
│  - 路径规划 (A*, TEB)             │
│  - 定位 (AMCL)                    │
│  - SLAM (GMapping)                │
│  - 轨迹跟踪                       │
└─────────────────────────────────────┘
```

---

## ROS1 到 ROS2 的迁移

### 📝 主要变更点

#### 1. **Python API 迁移**

| ROS1 | ROS2 | 说明 |
|-----|-----|-----|
| `import rospy` | `import rclpy` | 核心库变更 |
| `rospy.init_node()` | `rclpy.init()` + node 创建 | 初始化方式改变 |
| `rospy.Publisher()` | `node.create_publisher()` | 发布者 API |
| `rospy.Subscriber()` | `node.create_subscription()` | 订阅者 API |
| `rospy.spin()` | `rclpy.spin()` | 主循环 |
| `rospy.Timer()` | `node.create_timer()` | 定时器 |
| `rospy.Time.now()` | `node.get_clock().now()` | 时间获取 |
| `msg.data` | `msg.data`（类型更严格） | 消息字段 |

#### 2. **Launch 文件迁移**

ROS1 使用 XML 格式：
```xml
<launch>
  <node pkg="racecar_gazebo" type="path_pursuit.py" name="path_pursuit" output="screen"/>
</launch>
```

ROS2 使用 Python 格式（推荐）：
```python
from launch import LaunchDescription
from launch_ros.actions import Node

def generate_launch_description():
    return LaunchDescription([
        Node(
            package='racecar_gazebo',
            executable='path_pursuit',
            name='path_pursuit',
            output='screen'
        ),
    ])
```

#### 3. **package.xml 迁移**

ROS1：
```xml
<package>
  <depend>rospy</depend>
  <depend>gazebo-ros</depend>
</package>
```

ROS2：
```xml
<package format="2">
  <depend>rclpy</depend>
  <depend>gazebo-ros</depend>
</package>
```

#### 4. **CMakeLists.txt 迁移**

ROS1 使用 `catkin_package()`，ROS2 使用 `ament_cmake`：

```cmake
# ROS2 示例
cmake_minimum_required(VERSION 3.5)
project(racecar_gazebo)

find_package(ament_cmake REQUIRED)
find_package(rclcpp REQUIRED)
find_package(rclpy REQUIRED)
find_package(gazebo_ros REQUIRED)

ament_package()
```

---

## 环境配置

### 前置要求
- ✅ Ubuntu 20.04 LTS
- ✅ ROS2 Foxy（已安装）
- ✅ Gazebo 11+
- ✅ Python 3.8+

### 验证环境

```bash
# 验证 ROS2 安装
echo $ROS_DISTRO
# 输出: foxy

# 验证 Python 版本
python3 --version
# 输出: Python 3.8.x

# 验证 Gazebo
gazebo --version
```

### 安装必要依赖

```bash
# 更新包列表
sudo apt update

# 安装 ROS2 开发工具
sudo apt install -y \
  python3-colcon-common-extensions \
  python3-rosdep \
  ros-foxy-gazebo-ros \
  ros-foxy-nav2-bringup \
  ros-foxy-teb-local-planner \
  ros-foxy-amcl

# 初始化 rosdep
sudo rosdep init
rosdep update

# 安装工作空间依赖（在 racecar_ws 目录下）
rosdep install --from-paths src --ignore-src -r -y
```

### 设置环境变量

```bash
# 添加到 ~/.bashrc
echo "source /opt/ros/foxy/setup.bash" >> ~/.bashrc
echo "source ~/racecar_ws/install/setup.bash" >> ~/.bashrc
source ~/.bashrc
```

---

## 项目编译

### 编译步骤

```bash
# 1. 进入工作空间
cd ~/f1tenth_project/racecar_ws

# 2. 清理构建文件（首次可跳过）
rm -rf build install log

# 3. 编译所有包
colcon build

# 4. 生效环境
source install/setup.bash

# 5. 验证编译
colcon list
```

### 单包编译

如果只需编译特定包：

```bash
colcon build --packages-select racecar_gazebo
colcon build --packages-select racecar_control
colcon build --packages-select racecar_description
```

### 编译故障排查

```bash
# 查看详细编译信息
colcon build --event-handlers console_direct+

# 只编译不测试
colcon build --cmake-args -DCMAKE_BUILD_TYPE=Release
```

---

## 运行指南

### 🚀 快速启动（三终端方案）

#### **终端 1：启动 Gazebo 仿真**
```bash
cd ~/f1tenth_project/racecar_ws
source install/setup.bash

# 启动 Gazebo 仿真环境
ros2 launch racecar_gazebo racecar_runway_navigation.launch.py
```

#### **终端 2：启动导航系统**
```bash
cd ~/f1tenth_project/racecar_ws
source install/setup.bash

# 启动 RViz2 可视化
ros2 launch racecar_gazebo racecar_rviz.launch.py
```

#### **终端 3：运行控制脚本**
```bash
cd ~/f1tenth_project/racecar_ws
source install/setup.bash

# 选项 1：键盘遥控
ros2 run racecar_control keyboard_teleop

# 选项 2：路径追踪（需要在 RViz 中设置目标点）
ros2 run racecar_gazebo path_pursuit
```

### 📊 关键 ROS2 命令

```bash
# 列出所有 topic
ros2 topic list

# 监听指定 topic
ros2 topic echo /vesc/odom

# 查看 topic 消息频率
ros2 topic hz /vesc/odom

# 列出所有节点
ros2 node list

# 查看节点信息
ros2 node info /gazebo

# 设置日志等级
export ROS_LOG_LEVEL=INFO
ros2 launch racecar_gazebo racecar.launch.py

# 重新映射 topic
ros2 run racecar_gazebo path_pursuit --ros-args -r /pf/pose/odom:=/custom_odom
```

### 🗺️ SLAM 建图流程

```bash
# 终端 1：启动 Gazebo
ros2 launch racecar_gazebo racecar_runway.launch.py

# 终端 2：启动 GMapping SLAM
ros2 launch racecar_gazebo gmapping.launch.py

# 终端 3：键盘遥控小车运动（数据采集）
ros2 run racecar_control keyboard_teleop

# 终端 4：启动 RViz 查看地图
rviz2

# 在 RViz 中：
# - 添加 Map 显示，订阅 /map topic
# - 添加 LaserScan 显示，订阅 /scan topic

# 地图保存：
ros2 run nav2_map_server map_saver_cli -f ~/racecar_ws/my_map
```

### 🧭 自主导航流程

```bash
# 终端 1：启动 Gazebo
ros2 launch racecar_gazebo racecar_runway_navigation.launch.py

# 终端 2：启动 RViz
ros2 launch racecar_gazebo racecar_rviz.launch.py

# 终端 3：启动路径追踪
ros2 run racecar_gazebo path_pursuit

# RViz 中的操作：
# 1. 点击 "Nav2 Goal" 按钮
# 2. 在地图上点击目标位置
# 3. 小车自动规划路径并导航
```

---

## 常见问题

### ❓ Q1：Gazebo 启动黑屏

**解决方案：**

```bash
# 方案 1：禁用 3D 加速（虚拟机推荐）
export LIBGL_ALWAYS_SOFTWARE=1
ros2 launch racecar_gazebo racecar.launch.py

# 方案 2：更新 Gazebo
sudo apt update && sudo apt upgrade gazebo

# 方案 3：清除 Gazebo 缓存
rm -rf ~/.gazebo/
gazebo
```

### ❓ Q2：找不到某个 topic

**排查步骤：**

```bash
# 检查节点是否运行
ros2 node list

# 检查所有 topic
ros2 topic list

# 查看 topic 消息内容
ros2 topic echo /topic_name

# 查看节点发布的 topic
ros2 node info /node_name
```

### ❓ Q3：Python 脚本导入错误

**常见错误和解决：**

```bash
# ModuleNotFoundError: No module named 'rclpy'
# 原因：环境未生效
source /opt/ros/foxy/setup.bash
source install/setup.bash

# ImportError: cannot import name 'AckermannDriveStamped'
# 原因：ackermann_msgs 未安装
sudo apt install ros-foxy-ackermann-msgs
```

### ❓ Q4：编译失败 - OpenCV 路径错误

**解决方案：**

```bash
# 查找 OpenCV 配置
locate OpenCVConfig.cmake
# 输出: /usr/share/opencv4/OpenCVConfig.cmake

# 修改 CMakeLists.txt
# set(OpenCV_DIR /opt/ros/foxy/share/OpenCV-3.3.1-dev/)
# 改为：
# set(OpenCV_DIR /usr/share/opencv4/)
```

### ❓ Q5：小车无法接收控制命令

**检查步骤：**

```bash
# 1. 检查遥控命令是否发送
ros2 topic echo /vesc/ackermann_cmd_mux/input/teleop

# 2. 检查 Gazebo 是否接收
ros2 topic echo /vesc/low_level/ackermann_cmd_mux/input/navigation

# 3. 查看小车的 topic 订阅
ros2 node info /racecar
```

### ❓ Q6：激光雷达无数据

**解决方案：**

```bash
# 1. 检查激光 topic
ros2 topic list | grep scan
# 应该显示: /scan

# 2. 检查激光数据
ros2 topic echo /scan

# 3. 查看 URDF 是否启用
# 编辑 racecar_description/urdf/racecar.gazebo
# 确保 <update_rate>40.0</update_rate> 存在且值>0

# 4. 重新编译
colcon build --packages-select racecar_description
```

---

## 📚 参考资源

- [ROS2 官方文档](https://docs.ros.org/en/foxy/)
- [ROS2 Python API](https://docs.ros.org/en/foxy/api/rclpy/)
- [Gazebo + ROS2 集成](https://classic.gazebosim.org/tutorials?tut=ros_overview)
- [TEB 本地规划器](http://wiki.ros.org/teb_local_planner)
- [AMCL 定位](http://wiki.ros.org/amcl)
- [GMapping SLAM](http://wiki.ros.org/gmapping)

---

## 📝 迁移检查清单

- [ ] 验证 ROS2 环境配置
- [ ] 安装所有依赖包
- [ ] 更新 `package.xml` 为 ROS2 格式
- [ ] 转换 Python 脚本（rospy → rclpy）
- [ ] 转换 launch 文件（XML → Python）
- [ ] 更新 CMakeLists.txt
- [ ] 编译工作空间
- [ ] 启动仿真环境测试
- [ ] 测试传感器数据
- [ ] 测试控制命令

