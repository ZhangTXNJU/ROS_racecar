# F1TENTH 无人车仿真项目 - ROS2 完整介绍

## 📖 目录

1. [项目概述](#项目概述)
2. [系统架构](#系统架构)
3. [核心模块详解](#核心模块详解)
4. [环境搭建](#环境搭建)
5. [编译和运行](#编译和运行)
6. [功能演示](#功能演示)
7. [性能优化](#性能优化)
8. [常见问题](#常见问题)

---

## 项目概述

### 🎯 项目目标

这是一个基于 **ROS2 Foxy** 和 **Gazebo11** 的自主无人驾驶小车竞速仿真系统。项目面向以下场景：

- **教学应用**：学习 ROS2、自主驾驶、路径规划等核心概念
- **算法研究**：开发和验证新的规划、控制、感知算法
- **竞赛平台**：学校内部无人车竞速比赛
- **实物验证**：算法可迁移到真实 F1TENTH 小车

### 💡 核心特性

| 特性 | 描述 |
|------|------|
| **完整仿真** | 20+ 个预制赛道场景，包括直线、隧道、停车场、竞赛场等 |
| **多传感器** | 虚拟激光雷达、摄像头、IMU、轮式里程计模拟 |
| **自主导航** | 完整的感知→规划→控制流水线 |
| **SLAM 建图** | 支持 GMapping 和 RTAbMap 实时建图 |
| **灵活扩展** | 模块化设计，易于集成新算法 |
| **ROS2 原生** | 采用现代 ROS2 架构，DDS 通信 |

### 🚗 虚拟小车规格

```
基础参数：
├─ 轴距 (wheelbase): 0.33 m
├─ 轮距 (track): 0.26 m
├─ 最大速度: 3.0 m/s
├─ 最大转向角: ±0.5 rad
├─ 质量: ~1.6 kg
└─ 车轮: 差速驱动

传感器配置：
├─ 激光雷达：Hokuyo 扫描仪
│  ├─ 扫描范围: -90° ~ +90°
│  ├─ 最大测距: 10 m
│  └─ 扫描频率: 40 Hz
├─ 摄像头：ZED 立体视觉
│  ├─ 分辨率: 1920×1080
│  └─ 频率: 30 Hz
├─ IMU：6 轴惯性测量
│  └─ 频率: 50 Hz
└─ 里程计：虚拟轮式编码器
   └─ 频率: 20 Hz
```

---

## 系统架构

### 🏗️ 整体架构图

```
┌────────────────────────────────────────────────────────────┐
│                    ROS2 DDS 通信层                         │
│              (节点间消息传递、服务调用)                    │
└────────────────────────────────────────────────────────────┘
            │                    │                    │
    ┌───────▼────────┐  ┌───────▼────────┐  ┌───────▼────────┐
    │   感知模块     │  │   规划模块     │  │   控制模块     │
    ├────────────────┤  ├────────────────┤  ├────────────────┤
    │ • 激光扫描处理 │  │ • 全局路径规划 │  │ • 速度控制     │
    │ • 摄像头处理   │  │   (A*/Dijkstra)│  │ • 转向控制     │
    │ • 里程计融合   │  │ • 局部轨迹优化 │  │ • 防碰撞检查   │
    │ • SLAM 建图    │  │   (TEB/DWA)   │  │ • 动力学补偿   │
    │ • AMCL 定位    │  │ • 目标跟踪     │  │                │
    └────────────────┘  └────────────────┘  └────────────────┘
            │                    │                    │
            └────────────────────┼────────────────────┘
                                 │
                    ┌────────────▼─────────────┐
                    │   Gazebo 仿真引擎       │
                    ├────────────────────────┤
                    │ • 物理模拟              │
                    │ • 碰撞检测              │
                    │ • 传感器模拟            │
                    │ • 光学光照              │
                    │ • 真实感物理特性        │
                    └────────────────────────┘
                                 │
                    ┌────────────▼─────────────┐
                    │   虚拟世界 (Worlds)      │
                    ├────────────────────────┤
                    │ • racecar_runway       │
                    │ • racecar_tunnel       │
                    │ • racecar_parking      │
                    │ • walker_racecourse    │
                    │ • ...更多赛道          │
                    └────────────────────────┘
```

### 📡 核心通信拓扑

```
数据流：

激光雷达 ──→ SLAM 节点 ──→ 地图、位置估计
    ↓           ↓
 扫描数据    位置和地图
    ↓           ↓
用户脚本 ← ─ ─ ─ ─ ← ─ ─ 全局规划器
    ↓               ↓
命令发送  →  本地规划器 (TEB)
    ↓               ↓
Gazebo   ← ─ ─ ─ ─ ← ─ ─ 速度和转向命令
    ↓
物理模拟、传感器更新
```

---

## 核心模块详解

### 1️⃣ 感知模块 (racecar_description + Gazebo)

#### URDF 模型结构

```xml
racecar (基座)
├── base_link (基座连接点)
├── rear_axle_link (后轴)
│   ├── left_rear_wheel
│   └── right_rear_wheel
├── front_axle_link (前轴)
│   ├── left_front_wheel
│   └── right_front_wheel
├── laser_link (激光雷达)
│   └── 传感器数据：/scan
├── camera_link (摄像头)
│   └── 传感器数据：/camera/zed/rgb/image_rect_color
└── imu_link (IMU)
    └── 传感器数据：/imu/data
```

#### 激光雷达特性

- **模型**：虚拟 Hokuyo 扫描仪
- **扫描范围**：-90° 到 +90°（180° FOV）
- **分辨率**：0.5° (360 个数据点)
- **最大测距**：10 m
- **频率**：40 Hz
- **Topic**：`/scan` (sensor_msgs/LaserScan)

```python
# 订阅激光数据
laser_sub = node.create_subscription(
    LaserScan,
    '/scan',
    callback,
    10
)

# 数据结构
scan.angle_min        # -π/2
scan.angle_max        # π/2
scan.angle_increment  # 0.00873 rad (0.5°)
scan.time_increment   # 激光点之间时间
scan.ranges           # 距离数组 [0.5, 0.51, ..., 9.99] (m)
scan.header.frame_id  # 'laser' 
scan.header.stamp     # 时间戳
```

#### 摄像头特性

- **分辨率**：1920×1080
- **频率**：30 Hz
- **Topic**：`/camera/zed/rgb/image_rect_color`
- **消息类型**：`sensor_msgs/Image`

#### 里程计

- **来源**：模拟车轮编码器 (Gazebo 仿真)
- **频率**：20 Hz
- **Topic**：`/vesc/odom`
- **消息类型**：`nav_msgs/Odometry`

```python
odom.pose.pose.position  # x, y, z 位置
odom.pose.pose.orientation  # 四元数方向
odom.twist.twist.linear  # 线速度
odom.twist.twist.angular  # 角速度
```

### 2️⃣ 规划模块 (racecar_gazebo)

#### 全局路径规划器

**算法**：A* 或 Dijkstra（通过 move_base_flex）

**输入**：
- 起点：从 AMCL 定位器获取
- 目标点：从 RViz 用户设置或任务队列
- 栅格地图：从 GMapping 或地图文件加载

**输出**：`/move_base/TebLocalPlannerROS/global_plan` (nav_msgs/Path)

#### 本地轨迹规划器 (TEB - Timed Elastic Band)

**参数调整**：编辑 `config/teb_local_planner_params.yaml`

关键参数：
```yaml
# 机器人物理约束
acc_lim_x: 2.5          # 线加速度限制
acc_lim_theta: 3.2      # 角加速度限制
max_vel_x: 1.0          # 最大前进速度
max_vel_theta: 1.5      # 最大转向速度

# 轨迹参数
dt_ref: 0.1             # 采样时间间隔
dt_hysteresis: 0.015    # 时间步长斜坡

# 代价函数权重
weight_max_vel_x: 2     # 速度优化权重
weight_max_vel_theta: 1 # 转向权重
weight_acc_lim_x: 1     # 加速度限制权重
weight_obstacle: 100    # 碰撞避免权重
```

#### 定位模块 (AMCL)

**算法**：自适应蒙特卡洛定位

**功能**：
- 将激光扫描与已知地图配准
- 估计机器人在全局地图中的精确位置
- 融合里程计数据

**输出**：
- `/amcl_pose` (geometry_msgs/PoseWithCovarianceStamped)
- `/particlecloud` (geometry_msgs/PoseArray)

### 3️⃣ 控制模块 (racecar_control)

#### 转向控制

**模式 1：阿克曼转向角（Ackermann Steering）**
```
消息类型：ackermann_msgs/AckermannDriveStamped

msg.drive.speed              # 前进速度 (-1.0 ~ 1.0 m/s)
msg.drive.steering_angle     # 转向角 (-0.5 ~ 0.5 rad)
msg.drive.acceleration       # 加速度 (optional)
msg.drive.jerk               # 加加速度 (optional)
```

**模式 2：速度命令（Twist）**
```
消息类型：geometry_msgs/Twist

msg.linear.x                 # 前进速度
msg.angular.z                # 转向角速度
```

#### 键盘遥控实现

```python
# 按键映射
'w' → 增加速度 (+0.05 m/s)
's' → 减少速度 (-0.05 m/s)
'a' → 向左转向 (+0.05 rad)
'd' → 向右转向 (-0.05 rad)
' ' → 停止 (0 speed, 0 angle)
```

### 4️⃣ SLAM 建图模块

#### GMapping SLAM

**配置文件**：`config/gmapping.launch.py`

关键参数：
```yaml
scan_topic: scan            # 激光 topic
map_frame: map              # 地图坐标系
odom_frame: odom            # 里程计坐标系
base_frame: base_link       # 基座坐标系

# 地图参数
map_update_interval: 5      # 更新间隔 (扫描次数)
maxRange: 10.0              # 最大测距范围
linearUpdate: 1.0           # 线性移动阈值 (m)
angularUpdate: 0.5          # 角度更新阈值 (rad)

# 粒子滤波参数
particles: 30               # 粒子数量
iterations: 5               # 每次扫描迭代次数
```

**输出**：
- `/map` (nav_msgs/OccupancyGrid) - 占用栅格地图
- `/map_metadata` (nav_msgs/MapMetaData)

**地图文件格式**：
```
- my_map.yaml          # 地图配置
- my_map.pgm           # 栅格地图图像 (灰度图)
```

---

## 环境搭建

### 前置要求

```bash
# 操作系统
- Ubuntu 20.04 LTS

# ROS2
- ROS2 Foxy
- Python 3.8+

# 仿真环境
- Gazebo 11+
- Qt5

# 开发工具
- colcon build system
- CMake 3.5+
- Git
```

### 一键安装脚本

创建 `setup_environment.sh`：

```bash
#!/bin/bash
set -e

echo "=== F1TENTH ROS2 环境一键安装 ==="

# 1. 更新系统
echo "[1/6] 更新系统包..."
sudo apt update
sudo apt upgrade -y

# 2. 安装 ROS2 Foxy（如未安装）
if [ -z "$ROS_DISTRO" ]; then
    echo "[2/6] 安装 ROS2 Foxy..."
    sudo apt install -y software-properties-common
    sudo add-apt-repository universe
    sudo curl -sSL https://repo.ros.org/ros.key -o /usr/share/keyrings/ros-archive-keyring.gpg
    echo "deb [arch=$(dpkg --print-architecture) signed-by=/usr/share/keyrings/ros-archive-keyring.gpg] http://packages.ros.org/ros2/ubuntu $(source /etc/os-release && echo $VERSION_CODENAME) main" | sudo tee /etc/apt/sources.list.d/ros2.list > /dev/null
    sudo apt update
    sudo apt install -y ros-foxy-desktop-full
else
    echo "[2/6] ROS2 已安装，跳过..."
fi

# 3. 安装依赖包
echo "[3/6] 安装依赖包..."
sudo apt install -y \
    python3-colcon-common-extensions \
    python3-rosdep \
    ros-foxy-gazebo-ros \
    ros-foxy-nav2-bringup \
    ros-foxy-teb-local-planner \
    ros-foxy-amcl \
    ros-foxy-gmapping \
    ros-foxy-ackermann-msgs \
    ros-foxy-move-base-flex \
    python3-tf-transformations \
    python-is-python3

# 4. 配置环境变量
echo "[4/6] 配置环境变量..."
if ! grep -q "source /opt/ros/foxy/setup.bash" ~/.bashrc; then
    echo "source /opt/ros/foxy/setup.bash" >> ~/.bashrc
    echo "source ~/f1tenth_project/racecar_ws/install/setup.bash" >> ~/.bashrc
fi

# 5. 初始化 rosdep
echo "[5/6] 初始化 rosdep..."
sudo rosdep init
rosdep update

# 6. 编译工作空间
echo "[6/6] 编译工作空间..."
cd ~/f1tenth_project/racecar_ws
source /opt/ros/foxy/setup.bash
colcon build --symlink-install

echo "=== 安装完成 ==="
echo "请运行: source ~/.bashrc"
echo "然后运行项目命令"
```

运行安装：
```bash
chmod +x setup_environment.sh
./setup_environment.sh
source ~/.bashrc
```

---

## 编译和运行

### 编译工作空间

```bash
# 进入工作空间
cd ~/f1tenth_project/racecar_ws

# 清理（首次编译可跳过）
rm -rf build install log

# 安装依赖
rosdep install --from-paths src --ignore-src -r -y

# 编译
colcon build --symlink-install

# 应用环境
source install/setup.bash
```

### 编译选项

```bash
# 并行编译（更快）
colcon build -j$(nproc)

# 编译特定包
colcon build --packages-select racecar_gazebo

# 编译并测试
colcon build --packages-select racecar_gazebo --ctest-args -V

# 发布版本（优化）
colcon build --cmake-args -DCMAKE_BUILD_TYPE=Release
```

### 验证编译

```bash
# 检查编译输出
colcon list

# 应该输出：
# racecar_control        (ament_cmake_python)
# racecar_description    (ament_cmake)
# racecar_gazebo         (ament_cmake_python)
```

---

## 功能演示

### 演示 1：基础仿真（Gazebo 可视化）

```bash
# 启动
ros2 launch racecar_gazebo racecar.launch.py

# 验证
- Gazebo 窗口打开
- 看到小车和赛道模型
- 无报错
```

### 演示 2：传感器数据采集

```bash
# 终端 1
ros2 launch racecar_gazebo racecar.launch.py

# 终端 2
ros2 topic list
ros2 topic echo /scan --once
ros2 topic hz /scan
```

### 演示 3：手动遥控

```bash
# 终端 1
ros2 launch racecar_gazebo racecar.launch.py

# 终端 2
ros2 run racecar_control keyboard_teleop

# 操作：w/a/s/d 控制
```

### 演示 4：SLAM 建图

```bash
# 终端 1
ros2 launch racecar_gazebo racecar.launch.py

# 终端 2
ros2 launch racecar_gazebo gmapping.launch.py

# 终端 3
ros2 launch racecar_gazebo racecar_rviz.launch.py

# 终端 4
ros2 run racecar_control keyboard_teleop

# 操作：遥控小车，观察地图构建
```

### 演示 5：自主导航

```bash
# 终端 1
ros2 launch racecar_gazebo racecar_runway_navigation.launch.py

# 终端 2
ros2 launch racecar_gazebo racecar_rviz.launch.py

# RViz 中：
# 1. 点击 "Nav2 Goal"
# 2. 在地图上选择目标
# 3. 小车自动导航
```

---

## 性能优化

### 1. 物理模拟优化

```yaml
# 编辑 racecar.gazebo
<physics type='ode'>
  <max_step_size>0.001</max_step_size>    # 时间步长
  <real_time_factor>1</real_time_factor>  # 实时因子
  <ode>
    <solver type='quick'/>
  </ode>
</physics>
```

### 2. 激光雷达性能

```yaml
# 降低扫描率加快模拟
<update_rate>20.0</update_rate>  # 从 40 Hz 降到 20 Hz

# 或增加 ray 数量提高精度
<horizontal_samples>360</horizontal_samples>
```

### 3. Gazebo 渲染优化

```bash
# 禁用阴影（虚拟机）
export GAZEBO_MODEL_DATABASE_URI=""
export LIBGL_ALWAYS_SOFTWARE=1

# 或使用 ogre2  渲染引擎
export OGRE_RTT_MODE=Copy
```

### 4. 算法参数优化

**路径规划速度优化**：
```yaml
# teb_local_planner_params.yaml
max_vel_x: 1.5              # 提高最大速度
max_vel_theta: 2.0          # 提高转向速度
weight_optimaltime: 1.0     # 加权时间优化

# 但要小心：速度过高可能导致碰撞
```

**SLAM 精度优化**：
```yaml
# gmapping_params
particles: 50               # 增加粒子数
iterations: 7               # 增加迭代
linearUpdate: 0.5           # 更频繁更新
```

---

## 常见问题

### Q1: Gazebo 启动黑屏或卡顿

**原因**：图形加速问题或模型加载缓慢

**解决**：
```bash
# 方案 1：禁用硬件加速（虚拟机推荐）
export LIBGL_ALWAYS_SOFTWARE=1
ros2 launch racecar_gazebo racecar.launch.py

# 方案 2：清除缓存
rm -rf ~/.gazebo/
rm -rf ~/.cache/gazebo/

# 方案 3：预先加载模型
gazebo --verbose racecar_runway.world &
```

### Q2: 激光雷达无数据

**原因**：URDF 中激光模块禁用

**检查**：
```bash
# 1. 查看 topic
ros2 topic list | grep scan

# 2. 检查数据
ros2 topic echo /scan

# 3. 修复 URDF
# 编辑 racecar_description/urdf/racecar.gazebo
# 将 <update_rate>0</update_rate> 改为 <update_rate>40.0</update_rate>

# 4. 重新编译
cd ~/f1tenth_project/racecar_ws
colcon build --packages-select racecar_description
source install/setup.bash
```

### Q3: 小车无法接收控制命令

**原因**：Topic 名称不匹配或 Gazebo 插件未加载

**排查**：
```bash
# 1. 检查控制 topic 是否存在
ros2 topic list | grep cmd

# 2. 尝试手动发送命令
ros2 topic pub /vesc/ackermann_cmd_mux/input/teleop \
  ackermann_msgs/AckermannDriveStamped \
  "{drive: {speed: 0.5, steering_angle: 0.1}}"

# 3. 检查 Gazebo 插件
grep -n "ackermann\|control" racecar.gazebo

# 4. 检查小车是否加载
ros2 topic echo /gazebo/link_states --once
```

### Q4: 编译失败 - OpenCV 错误

**原因**：OpenCV 路径不正确

**解决**：
```bash
# 1. 查找 OpenCV 位置
find /usr -name "OpenCVConfig.cmake" 2>/dev/null

# 2. 修改 CMakeLists.txt
# 找到 set(OpenCV_DIR ...) 行
# 改为正确的路径，例如：
# set(OpenCV_DIR /usr/share/opencv4/)

# 3. 重新编译
colcon build --packages-select racecar_gazebo
```

### Q5: 地图无法保存

**原因**：目录权限或路径不存在

**解决**：
```bash
# 创建地图目录
mkdir -p ~/f1tenth_project/racecar_ws/maps

# 保存地图
cd ~/f1tenth_project/racecar_ws/maps
ros2 run nav2_map_server map_saver_cli -f my_map

# 验证
ls -la ~/f1tenth_project/racecar_ws/maps/
# 应该有 my_map.yaml 和 my_map.pgm
```

### Q6: RViz 无法显示地图

**原因**：Topic 映射错误或地图尚未生成

**解决**：
```bash
# 1. 检查 /map topic
ros2 topic list | grep map

# 2. 查看地图数据
ros2 topic echo /map --once | head -20

# 3. 在 RViz 中手动添加 Map 显示
# 左下角 "+ Add"
# 选择 Map
# Topic: /map

# 4. 调整地图 frame_id
# Global Options -> Fixed Frame -> map
```

---

## 📚 推荐阅读

### 官方文档
- [ROS2 官方文档](https://docs.ros.org/en/foxy/)
- [Gazebo 用户指南](https://classic.gazebosim.org/)
- [TEB 轨迹规划器](http://wiki.ros.org/teb_local_planner)

### 论文和资源
- **SLAM**：GMapping 论文 (Gmapping.pdf)
- **路径规划**：A* 算法详解
- **控制**：Pure Pursuit 跟踪算法

### 社区资源
- ROS Answers：https://answers.ros.org/
- ROS Discourse：https://discourse.ros.org/
- GitHub Issues：项目 GitHub 页面

---

## 📋 完整启动步骤速查

```bash
# 1. 环境准备
source /opt/ros/foxy/setup.bash
cd ~/f1tenth_project/racecar_ws
source install/setup.bash

# 2. 场景选择

# 场景 A：仅仿真
ros2 launch racecar_gazebo racecar.launch.py

# 场景 B：仿真 + 遥控
# 终端 1
ros2 launch racecar_gazebo racecar.launch.py
# 终端 2
ros2 run racecar_control keyboard_teleop

# 场景 C：仿真 + 建图
# 终端 1
ros2 launch racecar_gazebo racecar.launch.py
# 终端 2
ros2 launch racecar_gazebo gmapping.launch.py
# 终端 3
ros2 launch racecar_gazebo racecar_rviz.launch.py
# 终端 4
ros2 run racecar_control keyboard_teleop

# 场景 D：仿真 + 自主导航
# 终端 1
ros2 launch racecar_gazebo racecar_runway_navigation.launch.py
# 终端 2
ros2 launch racecar_gazebo racecar_rviz.launch.py
```

