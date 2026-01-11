# ROS2 迁移实施路线图

## 📌 概述

你当前拥有一个 **ROS1 (Kinetic/Noetic)** 的 F1TENTH 项目，需要迁移到 **ROS2 Foxy**。本文档提供具体的实施步骤和检查清单。

---

## 🎯 迁移目标

| 目标 | 状态 | 说明 |
|------|------|------|
| ROS1 代码识别和分析 | ✅ 完成 | 已识别所有 ROS1 特性 |
| ROS2 文档和指南编写 | ✅ 完成 | 已生成 4 份详细文档 |
| Python 脚本迁移 | ⏳ 待做 | 下一步骤 |
| Launch 文件转换 | ⏳ 待做 | Python 格式 |
| 配置文件更新 | ⏳ 待做 | package.xml、CMakeLists.txt |
| 集成测试 | ⏳ 待做 | 验证所有模块 |
| 性能优化 | ⏳ 待做 | 可选 |

---

## 🚀 4 个核心文档已生成

### 1. **PROJECT_OVERVIEW.md** - 项目完整介绍
   - 项目目标和特性
   - 系统架构详解
   - 核心模块说明
   - 性能优化建议
   - **文件位置**：`~/f1tenth_project/racecar_ws/PROJECT_OVERVIEW.md`

### 2. **ROS2_MIGRATION_GUIDE.md** - ROS1→ROS2 迁移指南
   - ROS1 和 ROS2 主要区别
   - API 对应表
   - 环境配置步骤
   - 编译和运行指令
   - 常见问题解决
   - **文件位置**：`~/f1tenth_project/racecar_ws/ROS2_MIGRATION_GUIDE.md`

### 3. **ROS2_MIGRATION_IMPLEMENTATION.md** - 实施细节
   - 逐个包的迁移步骤
   - 完整的代码示例
   - CMakeLists.txt 更新
   - Launch 文件转换示例
   - **文件位置**：`~/f1tenth_project/racecar_ws/ROS2_MIGRATION_IMPLEMENTATION.md`

### 4. **QUICK_START_GUIDE.md** - 快速开始指南
   - 30 分钟快速启动
   - 常用命令速查表
   - 3 种运行场景
   - 监控和诊断工具
   - **文件位置**：`~/f1tenth_project/racecar_ws/QUICK_START_GUIDE.md`

---

## 📋 具体迁移步骤

### 第 1 阶段：环境准备（1-2 小时）

#### 步骤 1.1：验证当前环境
```bash
echo $ROS_DISTRO           # 应输出：foxy
python3 --version          # 应输出：Python 3.8+
gazebo --version           # 应输出：Gazebo 11.x+
```

#### 步骤 1.2：安装必要依赖
```bash
# 参考 ROS2_MIGRATION_GUIDE.md 中的"安装必要依赖"部分
sudo apt update
sudo apt install -y \
  python3-colcon-common-extensions \
  python3-rosdep \
  ros-foxy-gazebo-ros \
  ros-foxy-nav2-bringup \
  ros-foxy-teb-local-planner \
  ros-foxy-amcl \
  python3-tf-transformations
```

#### 步骤 1.3：配置环境变量
```bash
echo "source /opt/ros/foxy/setup.bash" >> ~/.bashrc
echo "source ~/f1tenth_project/racecar_ws/install/setup.bash" >> ~/.bashrc
source ~/.bashrc
```

**✓ 第 1 阶段检查清单：**
- [ ] 验证 ROS2 Foxy 已安装
- [ ] 所有依赖包已安装
- [ ] 环境变量已配置
- [ ] 工作空间已验证

---

### 第 2 阶段：配置文件更新（1 小时）

这一步相对简单，但很关键。需要更新 3 个包的配置。

#### 步骤 2.1：更新 package.xml

**racecar_control/package.xml**

```bash
# 打开编辑
gedit ~/f1tenth_project/racecar_ws/src/racecar_control/package.xml

# 替换整个文件为 ROS2 格式
# 参考：ROS2_MIGRATION_IMPLEMENTATION.md 中的"package.xml 迁移"部分
```

**racecar_gazebo/package.xml** 和 **racecar_description/package.xml** 类似

**关键变更：**
- 添加 `format="2"` 属性
- 改用 `<buildtool_depend>ament_cmake</buildtool_depend>`
- 改用 `<exec_depend>` 替代 `<depend>`
- 添加 `<export>` 标签

#### 步骤 2.2：更新 CMakeLists.txt

**三个包都需要更新：**

```bash
# racecar_control/CMakeLists.txt
gedit ~/f1tenth_project/racecar_ws/src/racecar_control/CMakeLists.txt
# 参考 ROS2_MIGRATION_IMPLEMENTATION.md 中的示例

# racecar_gazebo/CMakeLists.txt
gedit ~/f1tenth_project/racecar_ws/src/racecar_gazebo/CMakeLists.txt

# racecar_description/CMakeLists.txt
gedit ~/f1tenth_project/racecar_ws/src/racecar_description/CMakeLists.txt
```

**关键变更：**
- 使用 `ament_cmake` 替代 `catkin_package()`
- 使用 `ament_python_install_package()` 安装 Python 包
- 使用 `install()` 而非 catkin_install_python()

**✓ 第 2 阶段检查清单：**
- [ ] 3 个 package.xml 已更新
- [ ] 3 个 CMakeLists.txt 已更新
- [ ] 文件格式检查无错

---

### 第 3 阶段：Python 脚本迁移（2-3 小时）

这是最关键的一步。需要将所有 ROS1 Python 脚本转换为 ROS2。

#### 需要迁移的脚本

```
racecar_control/scripts/
├── keyboard_teleop.py       # 键盘遥控
└── servo_commands.py        # 舵机命令 (参考示例)

racecar_gazebo/scripts/
├── path_pursuit.py          # 路径追踪 (核心算法)
├── gazebo_odometry.py       # 里程计发布 (重要)
├── findLine.py              # 线检测 (视觉处理)
├── light_contrl.py          # 灯光控制 (可选)
└── global_hybrid_A_star.py  # 路径规划 (可选高级)
```

#### 步骤 3.1：转换 keyboard_teleop.py

```bash
# 1. 打开原文件查看
gedit ~/f1tenth_project/racecar_ws/src/racecar_control/scripts/keyboard_teleop.py

# 2. 备份原文件
cp keyboard_teleop.py keyboard_teleop.py.bak

# 3. 使用 ROS2 版本替换
# 参考 ROS2_MIGRATION_IMPLEMENTATION.md 中的完整代码
```

**关键变更点：**
```python
# ROS1
import rospy
rospy.init_node('keyop')
pub = rospy.Publisher('/vesc/ackermann_cmd_mux/input/teleop', AckermannDriveStamped, queue_size=5)
rospy.spin()

# ROS2
import rclpy
from rclpy.node import Node
class KeyboardTeleop(Node):
    def __init__(self):
        super().__init__('keyboard_teleop')
        self.publisher = self.create_publisher(AckermannDriveStamped, '/vesc/ackermann_cmd_mux/input/teleop', 10)
rclpy.spin(node)
```

#### 步骤 3.2：转换 path_pursuit.py

```bash
# 这是最复杂的脚本，建议逐个函数转换
gedit ~/f1tenth_project/racecar_ws/src/racecar_gazebo/scripts/path_pursuit.py
```

**关键函数转换：**
- `rospy.Subscriber()` → `self.create_subscription()`
- `rospy.Publisher()` → `self.create_publisher()`
- `rospy.Timer()` → `self.create_timer()`
- `rospy.Time.now()` → `self.get_clock().now()`

#### 步骤 3.3：转换 gazebo_odometry.py

```bash
gedit ~/f1tenth_project/racecar_ws/src/racecar_gazebo/scripts/gazebo_odometry.py
```

这个脚本订阅 Gazebo link states 并发布里程计。相对简洁，参考文档中的完整示例。

#### 步骤 3.4：转换其他脚本

- **findLine.py**：涉及 OpenCV，转换过程类似
- **light_contrl.py**：灯光控制脚本
- **servo_commands.py**：舵机命令（如需要）

**转换工具（可选）：**
```bash
# 使用 Python 2to3 工具和手动修改结合
2to3 -w keyboard_teleop.py  # 自动转换 Python 2→3 语法
# 然后手动修改 ROS API
```

**✓ 第 3 阶段检查清单：**
- [ ] keyboard_teleop.py 已转换
- [ ] path_pursuit.py 已转换
- [ ] gazebo_odometry.py 已转换
- [ ] findLine.py 已转换
- [ ] 所有脚本都添加了 `#!/usr/bin/env python3` shebang
- [ ] Python 文件权限设置为可执行 (`chmod +x *.py`)

---

### 第 4 阶段：Launch 文件转换（1-2 小时）

ROS1 使用 XML launch 文件，ROS2 推荐使用 Python launch 文件。

#### 需要转换的 Launch 文件

```
racecar_gazebo/launch/
├── racecar.launch.xml → racecar.launch.py
├── racecar_rviz.launch.xml → racecar_rviz.launch.py
├── gmapping.launch.xml → gmapping.launch.py
├── racecar_runway_navigation.launch.xml → racecar_runway_navigation.launch.py
└── ...其他 launch 文件
```

#### 步骤 4.1：创建基础启动文件

```bash
# 创建 racecar.launch.py
cd ~/f1tenth_project/racecar_ws/src/racecar_gazebo/launch
gedit racecar.launch.py
```

**参考 ROS2_MIGRATION_IMPLEMENTATION.md 中的完整代码**

#### 步骤 4.2：创建 RViz 启动文件

```bash
gedit racecar_rviz.launch.py
```

#### 步骤 4.3：创建 SLAM 启动文件

```bash
gedit gmapping.launch.py
```

#### 步骤 4.4：创建导航启动文件

```bash
gedit racecar_runway_navigation.launch.py
```

**✓ 第 4 阶段检查清单：**
- [ ] 所有 launch 文件已转换为 .py 格式
- [ ] 每个 launch.py 文件包含 `generate_launch_description()` 函数
- [ ] 测试各个 launch 文件能否执行

---

### 第 5 阶段：编译验证（1 小时）

#### 步骤 5.1：首次编译

```bash
cd ~/f1tenth_project/racecar_ws

# 清理旧构建
rm -rf build install log

# 安装依赖
rosdep install --from-paths src --ignore-src -r -y

# 编译
colcon build

# 生效环境
source install/setup.bash

# 验证
colcon list
```

#### 步骤 5.2：排查编译错误

常见错误和解决方案参考 **ROS2_MIGRATION_GUIDE.md** 中的"常见问题"部分。

**典型错误：**
```
ModuleNotFoundError: No module named 'rclpy'
→ 检查环境是否激活：source install/setup.bash

Cannot find OpenCV
→ 修改 CMakeLists.txt 中的 OpenCV_DIR 路径

Package not found: ament_cmake
→ 需要 build_export 声明
```

#### 步骤 5.3：逐包编译

```bash
# 如果全局编译失败，尝试逐包编译
colcon build --packages-select racecar_description
colcon build --packages-select racecar_control
colcon build --packages-select racecar_gazebo

# 显示详细信息
colcon build --event-handlers console_direct+
```

**✓ 第 5 阶段检查清单：**
- [ ] 编译无 ERROR（警告可以忽略）
- [ ] `colcon list` 显示所有 3 个包
- [ ] `source install/setup.bash` 无错误
- [ ] 可以执行 `ros2 run` 命令

---

### 第 6 阶段：功能测试（2-3 小时）

#### 测试场景 1：仅启动 Gazebo

```bash
# 终端 1
cd ~/f1tenth_project/racecar_ws
source install/setup.bash
ros2 launch racecar_gazebo racecar.launch.py

# 预期：
# ✓ Gazebo 窗口打开
# ✓ 看到小车模型和赛道
# ✓ 无报错信息

# 终端 2：验证 topic
source install/setup.bash
ros2 topic list | head -20
```

#### 测试场景 2：激光雷达数据

```bash
# 确保 Gazebo 运行后
ros2 topic echo /scan --once
# 预期：显示激光扫描数据

ros2 topic hz /scan
# 预期：显示 40 Hz 频率（或你配置的频率）
```

#### 测试场景 3：键盘遥控

```bash
# 终端 1
ros2 launch racecar_gazebo racecar.launch.py

# 终端 2
ros2 run racecar_control keyboard_teleop

# 预期：
# ✓ 显示键盘操作提示
# ✓ 按 'w' 小车前进
# ✓ 按 'a'/'d' 小车转向
# ✓ Gazebo 中小车实时运动
```

#### 测试场景 4：SLAM 建图

```bash
# 终端 1
ros2 launch racecar_gazebo racecar.launch.py

# 终端 2
ros2 launch racecar_gazebo gmapping.launch.py

# 终端 3
ros2 launch racecar_gazebo racecar_rviz.launch.py

# 终端 4
ros2 run racecar_control keyboard_teleop

# 预期：
# ✓ RViz 显示地图和小车位置
# ✓ 遥控小车移动时地图逐渐构建
```

#### 测试场景 5：自主导航

```bash
# 终端 1
ros2 launch racecar_gazebo racecar_runway_navigation.launch.py

# 终端 2
ros2 launch racecar_gazebo racecar_rviz.launch.py

# RViz 中：
# 1. 点击工具栏 "Nav2 Goal"
# 2. 在地图上点击目标位置
# 3. 预期：小车自动规划路径并导航

# 预期：
# ✓ 小车成功导航到目标位置
# ✓ 无碰撞
# ✓ 路径平滑
```

**✓ 第 6 阶段检查清单：**
- [ ] Gazebo 可以启动
- [ ] 激光雷达有数据
- [ ] 键盘遥控可以控制小车
- [ ] SLAM 建图成功
- [ ] 自主导航成功

---

## ⏱️ 时间估计

| 阶段 | 任务 | 预计时间 | 难度 |
|------|------|---------|------|
| 1 | 环境准备 | 1-2 h | ⭐ |
| 2 | 配置文件更新 | 1 h | ⭐ |
| 3 | Python 脚本迁移 | 2-3 h | ⭐⭐⭐ |
| 4 | Launch 文件转换 | 1-2 h | ⭐⭐ |
| 5 | 编译验证 | 1 h | ⭐ |
| 6 | 功能测试 | 2-3 h | ⭐⭐ |
| **总计** | - | **8-12 h** | - |

---

## 📖 文档使用指南

### 遇到问题时
1. **查看 ROS2_MIGRATION_GUIDE.md** 的常见问题部分
2. **查看 QUICK_START_GUIDE.md** 的故障排查流程图
3. **查看 ROS2_MIGRATION_IMPLEMENTATION.md** 的具体代码示例

### 想要深入了解
1. **读 PROJECT_OVERVIEW.md** 理解项目架构
2. **读 ROS2_MIGRATION_GUIDE.md** 理解 ROS1→ROS2 差异
3. **查看官方文档** https://docs.ros.org/en/foxy/

### 快速参考
- **QUICK_START_GUIDE.md** - 常用命令速查表
- **ROS2_MIGRATION_IMPLEMENTATION.md** - 代码示例

---

## 🎯 成功标志

当以下条件都满足时，迁移就成功了：

- ✅ 项目编译无 ERROR
- ✅ 所有节点可以启动
- ✅ ROS2 topic/node 通信正常
- ✅ 键盘遥控可以控制小车
- ✅ Gazebo 物理模拟正常
- ✅ 激光雷达和摄像头数据可用
- ✅ SLAM 建图成功
- ✅ 自主导航成功
- ✅ 所有传感器数据频率正常

---

## 🚀 下一步

迁移完成后的优化和扩展方向：

1. **性能优化**
   - 调整 Gazebo 物理参数
   - 优化路径规划算法
   - 调试圈速

2. **功能扩展**
   - 添加障碍物避障
   - 实现多目标路径规划
   - 集成对象检测

3. **实物验证**
   - 适配真实 F1TENTH 小车
   - 测试传感器和驱动
   - 现实环境验证

---

## 📞 技术支持

- 官方文档：https://docs.ros.org/en/foxy/
- ROS Answers：https://answers.ros.org/
- 本项目文档：见 PROJECT_OVERVIEW.md 和 ROS2_MIGRATION_GUIDE.md

---

**现在你已经有了完整的迁移路线图！开始第 1 阶段吧！** 🚀

