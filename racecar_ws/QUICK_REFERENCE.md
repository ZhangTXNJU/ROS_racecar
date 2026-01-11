# ⚡ ROS2 快速参考卡片

## 一页纸速查

### 🚀 最常用的 3 个命令

```bash
# 1. 启动仿真 (Gazebo)
ros2 launch racecar_gazebo racecar.launch.py

# 2. 键盘遥控小车
ros2 run racecar_control keyboard_teleop

# 3. 启动可视化 (RViz)
ros2 launch racecar_gazebo racecar_rviz.launch.py
```

---

## 🎯 4 种场景一览

| 场景 | 命令 1 | 命令 2 | 命令 3 | 命令 4 |
|------|--------|--------|--------|--------|
| **1️⃣ 仅 Gazebo** | `ros2 launch racecar_gazebo racecar.launch.py` | - | - | - |
| **2️⃣ 遥控** | `ros2 launch racecar_gazebo racecar.launch.py` | `ros2 run racecar_control keyboard_teleop` | - | - |
| **3️⃣ SLAM建图** | `ros2 launch racecar_gazebo racecar.launch.py` | `ros2 launch racecar_gazebo gmapping.launch.py` | `ros2 launch racecar_gazebo racecar_rviz.launch.py` | 终端4遥控 |
| **4️⃣ 自主导航** | `ros2 launch racecar_gazebo racecar_runway_navigation.launch.py` | `ros2 launch racecar_gazebo racecar_rviz.launch.py` | - | - |

---

## 📊 关键 ROS2 命令

### 节点和运行
```bash
ros2 run <package> <executable>        # 运行节点
ros2 launch <package> <launch_file>    # 启动文件
ros2 node list                         # 列出所有节点
ros2 node info /node_name              # 节点信息
```

### Topic 操作
```bash
ros2 topic list                        # 所有 topic
ros2 topic echo /topic_name            # 查看数据
ros2 topic hz /topic_name              # 频率
ros2 topic info /topic_name            # Topic 信息
```

### 编译
```bash
cd ~/f1tenth_project/racecar_ws
colcon build                           # 编译所有
colcon build --packages-select pkg     # 编译单包
colcon list                            # 列出包
source install/setup.bash              # 生效环境
```

---

## 🔄 ROS1 → ROS2 速查表

| 功能 | ROS1 | ROS2 |
|------|------|------|
| 导入 | `import rospy` | `import rclpy` |
| 初始化 | `rospy.init_node('name')` | `rclpy.init(); node = Node('name')` |
| 发布 | `rospy.Publisher(...)` | `node.create_publisher(...)` |
| 订阅 | `rospy.Subscriber(...)` | `node.create_subscription(...)` |
| 定时器 | `rospy.Timer()` | `node.create_timer()` |
| 时间 | `rospy.Time.now()` | `node.get_clock().now()` |
| 主循环 | `rospy.spin()` | `rclpy.spin(node)` |
| Msg 时间戳 | `msg.header.stamp = rospy.Time.now()` | `msg.header.stamp = node.get_clock().now().to_msg()` |

---

## 📁 项目文件速查

```
racecar_ws/
├── START_HERE.md                    ← 文档导航
├── MIGRATION_ROADMAP.md             ← 迁移步骤
├── PROJECT_OVERVIEW.md              ← 项目架构
├── ROS2_MIGRATION_GUIDE.md          ← 迁移指南
├── ROS2_MIGRATION_IMPLEMENTATION.md ← 代码示例
├── QUICK_START_GUIDE.md             ← 运行指南
│
└── src/
    ├── racecar_control/scripts/
    │   ├── keyboard_teleop.py       ← 键盘遥控
    │   └── servo_commands.py
    │
    ├── racecar_gazebo/
    │   ├── scripts/
    │   │   ├── path_pursuit.py      ← 路径追踪
    │   │   ├── gazebo_odometry.py   ← 里程计
    │   │   ├── findLine.py          ← 线检测
    │   │   └── light_contrl.py      ← 灯光控制
    │   ├── launch/
    │   │   ├── racecar.launch.py    ← 基础启动
    │   │   ├── racecar_rviz.launch.py
    │   │   ├── gmapping.launch.py   ← SLAM
    │   │   └── ...
    │   ├── worlds/
    │   │   ├── racecar_runway.world ← 跑道
    │   │   ├── racecar_tunnel.world ← 隧道
    │   │   └── ...
    │   └── config/
    │       ├── amcl_params.yaml      ← 定位参数
    │       ├── teb_local_planner_params.yaml
    │       └── racecar_rviz.rviz
    │
    └── racecar_description/urdf/
        ├── racecar.xacro           ← 机器人模型
        └── racecar.gazebo          ← Gazebo 配置
```

---

## 🛠️ 常见快速修复

### Gazebo 黑屏
```bash
export LIBGL_ALWAYS_SOFTWARE=1
ros2 launch racecar_gazebo racecar.launch.py
```

### 激光无数据
```bash
# 检查 topic
ros2 topic echo /scan

# 修改 URDF 中的 update_rate > 0
gedit ~/f1tenth_project/racecar_ws/src/racecar_description/urdf/racecar.gazebo
```

### 编译失败
```bash
# 清理并重新编译
cd ~/f1tenth_project/racecar_ws
rm -rf build install log
colcon build --event-handlers console_direct+
```

### 小车不动
```bash
# 检查命令发送
ros2 topic pub /vesc/ackermann_cmd_mux/input/teleop \
  ackermann_msgs/AckermannDriveStamped \
  "{drive: {speed: 0.5, steering_angle: 0.1}}"
```

---

## 📍 5 份文档快速导航

| 文档 | 用途 | 何时看 |
|------|------|--------|
| **START_HERE.md** | 文档导航和总结 | 🔴 首先看 |
| **MIGRATION_ROADMAP.md** | 迁移4大步骤 | 📋 制定计划 |
| **PROJECT_OVERVIEW.md** | 项目架构详解 | 📚 深度学习 |
| **ROS2_MIGRATION_GUIDE.md** | 技术细节转换 | 🔍 查阅参考 |
| **ROS2_MIGRATION_IMPLEMENTATION.md** | 完整代码示例 | 💻 写代码时 |
| **QUICK_START_GUIDE.md** | 命令和场景 | ⚡ 日常操作 |

---

## ⏱️ 预计时间

```
阅读文档      2-3 h   (可选，快速上手可跳过)
环境准备      1-2 h   (必做)
代码迁移      3-4 h   (必做)
编译测试      1-2 h   (必做)
功能验证      1-2 h   (建议)
━━━━━━━━━━━━━━━━━━
总计          8-13 h
```

---

## 💾 快速启动模板

### 复制粘贴启动脚本

```bash
#!/bin/bash
# 保存为 ~/start_racecar.sh

cd ~/f1tenth_project/racecar_ws
source install/setup.bash

echo "选择场景:"
echo "1) 仅 Gazebo"
echo "2) Gazebo + 键盘遥控 (需新终端)"
echo "3) SLAM 建图 (需多终端)"
echo "4) 自主导航"
read -p "选择 (1-4): " choice

case $choice in
  1) ros2 launch racecar_gazebo racecar.launch.py ;;
  2) echo "启动 Gazebo，然后在新终端运行:"; 
     echo "ros2 run racecar_control keyboard_teleop"
     ros2 launch racecar_gazebo racecar.launch.py ;;
  3) echo "启动多终端: 1)Gazebo 2)GMapping 3)RViz 4)键盘遥控"
     ros2 launch racecar_gazebo racecar.launch.py ;;
  4) ros2 launch racecar_gazebo racecar_runway_navigation.launch.py ;;
esac
```

使用方法：
```bash
chmod +x ~/start_racecar.sh
~/start_racecar.sh
```

---

## 🔧 参数调整快速表

| 参数 | 文件 | 作用 | 范围 |
|------|------|------|------|
| `max_vel_x` | `teb_local_planner_params.yaml` | 最大前进速度 | 0-3 m/s |
| `max_vel_theta` | `teb_local_planner_params.yaml` | 最大转向速度 | 0-2 rad/s |
| `particles` | `gmapping.launch.py` | SLAM 精度 | 10-50 |
| `update_rate` | `racecar.gazebo` | 激光频率 | 10-40 Hz |
| `dt_ref` | `teb_local_planner_params.yaml` | 采样时间 | 0.05-0.2 s |

---

## 📋 快速检查清单

启动项目前检查：
- [ ] `source install/setup.bash` 已执行
- [ ] 工作目录在 `~/f1tenth_project/racecar_ws`
- [ ] 所有终端都激活了 ROS2 环境
- [ ] Gazebo 不在运行（避免冲突）
- [ ] 足够的 CPU 和内存（建议 4+ 核心）

---

## 🎯 3 个必记命令

```bash
# 1️⃣ 进入工作空间并激活
cd ~/f1tenth_project/racecar_ws && source install/setup.bash

# 2️⃣ 启动基础仿真
ros2 launch racecar_gazebo racecar.launch.py

# 3️⃣ 查看 topic（排查问题用）
ros2 topic list && ros2 topic echo /scan
```

---

## 🆘 快速 SOS

问题 | 解决命令 | 文档位置\n---|---|---\n黑屏 | `export LIBGL_ALWAYS_SOFTWARE=1` | QUICK_START_GUIDE.md\n编译失败 | `colcon build --event-handlers console_direct+` | MIGRATION_ROADMAP.md\n看不到激光 | `ros2 topic echo /scan` | QUICK_START_GUIDE.md\n小车不动 | `ros2 node list` + `ros2 topic list` | QUICK_START_GUIDE.md\n找不到文件 | `ls -la src/racecar_*` | 本快速卡片

---

## 📚 推荐学习顺序

```
Day 1:
  1. 读本卡片 (5 min)
  2. 读 START_HERE.md (10 min)
  3. 读 MIGRATION_ROADMAP.md (30 min)
  4. 执行第 1 阶段 (1-2 h)

Day 2:
  5. 执行第 2-4 阶段 (3-4 h)
  6. 查阅 ROS2_MIGRATION_IMPLEMENTATION.md (随需)

Day 3:
  7. 编译和测试 (1-2 h)
  8. 使用 QUICK_START_GUIDE.md 运行 (1 h)

Day 4+:
  9. 读 PROJECT_OVERVIEW.md 深度学习
  10. 实验和优化
```

---

## ⭐ 核心概念速记

```
ROS2 = Node(节点) 通过 Topic(话题) 通信
Topic 通过 Publisher(发布) 和 Subscriber(订阅) 连接

SLAM = 建图 (使用激光雷达)
路径规划 = 全局规划 (A*) + 局部规划 (TEB)
导航 = 定位 (AMCL) + 规划 + 控制

Gazebo = 物理仿真 + 传感器模拟
URDF = 机器人模型描述
Launch = 启动多个节点
```

---

**打印本卡片或保存为书签，随时查询！** 📍

