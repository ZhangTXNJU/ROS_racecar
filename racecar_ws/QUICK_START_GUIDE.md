# F1TENTH ROS2 项目快速运行指南

## 🚀 30 分钟快速开始

### 前置条件检查

```bash
# 检查 ROS2 环境
echo $ROS_DISTRO  # 应输出：foxy

# 检查 Python
python3 --version  # 应输出：Python 3.8 或更高版本

# 检查 Gazebo
gazebo --version  # 应输出：Gazebo 11.x

# 检查工作空间
ls ~/f1tenth_project/racecar_ws/src
```

### 一键编译脚本

创建 `~/build.sh`：

```bash
#!/bin/bash
cd ~/f1tenth_project/racecar_ws

echo "=== 清理旧构建 ==="
rm -rf build install log

echo "=== 安装依赖 ==="
rosdep install --from-paths src --ignore-src -r -y

echo "=== 编译项目 ==="
colcon build --symlink-install

echo "=== 生效环境 ==="
source install/setup.bash

echo "=== 编译完成 ==="
colcon list
```

运行：
```bash
chmod +x ~/build.sh
~/build.sh
```

---

## 📋 三种运行场景

### 场景 1：仅启动仿真环境（Gazebo）

**目标**：验证物理模拟和传感器是否正常工作

```bash
# 终端 1
cd ~/f1tenth_project/racecar_ws
source install/setup.bash
ros2 launch racecar_gazebo racecar.launch.py
```

**预期结果：**
- Gazebo 窗口打开，显示赛道和小车
- 无报错信息

**验证命令（新终端）：**
```bash
source ~/f1tenth_project/racecar_ws/install/setup.bash
ros2 topic list
# 应该显示类似：
# /clock
# /gazebo/link_states
# /scan （激光雷达）
# /camera/zed/rgb/image_rect_color （摄像头）
```

---

### 场景 2：手动遥控小车（键盘控制）

**目标**：测试车辆控制系统和输入响应

**三终端配置：**

```bash
# 终端 1：启动 Gazebo
cd ~/f1tenth_project/racecar_ws
source install/setup.bash
ros2 launch racecar_gazebo racecar.launch.py
```

```bash
# 终端 2：启动键盘遥控
cd ~/f1tenth_project/racecar_ws
source install/setup.bash
ros2 run racecar_control keyboard_teleop
```

```bash
# 终端 3：监听小车运动
cd ~/f1tenth_project/racecar_ws
source install/setup.bash
ros2 topic echo /vesc/odom
```

**操作步骤：**
1. 在终端 2 中按 `w` - 小车应加速前进
2. 在终端 2 中按 `a`/`d` - 小车应转向
3. 在终端 2 中按 `space` - 小车应停止
4. 在终端 3 查看小车实时位置和速度

---

### 场景 3：自主导航（SLAM 建图 + 自主导航）

**目标**：实现完整的自主导航流程

#### 3.1 SLAM 建图（采集地图数据）

```bash
# 终端 1：启动 Gazebo
cd ~/f1tenth_project/racecar_ws
source install/setup.bash
ros2 launch racecar_gazebo racecar.launch.py
```

```bash
# 终端 2：启动 GMapping SLAM
cd ~/f1tenth_project/racecar_ws
source install/setup.bash
ros2 launch racecar_gazebo gmapping.launch.py
```

```bash
# 终端 3：启动 RViz 查看地图
cd ~/f1tenth_project/racecar_ws
source install/setup.bash
ros2 launch racecar_gazebo racecar_rviz.launch.py
```

```bash
# 终端 4：遥控小车运动采集数据
cd ~/f1tenth_project/racecar_ws
source install/setup.bash
ros2 run racecar_control keyboard_teleop
```

**操作步骤：**
1. 在 RViz 中观察 LaserScan 和 Map
2. 使用键盘遥控小车绕赛道行驶一圈或多圈
3. 观察 RViz 中的地图逐渐完整化
4. 小车位置应在地图上正确显示

**保存地图：**
```bash
cd ~/f1tenth_project/racecar_ws
mkdir -p maps
ros2 run nav2_map_server map_saver_cli -f maps/my_map
```

#### 3.2 自主导航

```bash
# 终端 1：启动 Gazebo
cd ~/f1tenth_project/racecar_ws
source install/setup.bash
ros2 launch racecar_gazebo racecar_runway_navigation.launch.py
```

```bash
# 终端 2：启动 RViz
cd ~/f1tenth_project/racecar_ws
source install/setup.bash
ros2 launch racecar_gazebo racecar_rviz.launch.py
```

```bash
# 终端 3：启动路径追踪（可选）
cd ~/f1tenth_project/racecar_ws
source install/setup.bash
ros2 run racecar_gazebo path_pursuit
```

**RViz 操作：**
1. 在 RViz 中看到加载的地图
2. 点击工具栏 "Nav2 Goal"
3. 在地图上点击目标位置
4. 小车应自动规划路径并导航到目标点

---

## 🔧 常用 ROS2 命令速查表

```bash
# ========== 环境和配置 ==========
source /opt/ros/foxy/setup.bash          # 激活 ROS2
echo $ROS_DISTRO                         # 查看 ROS 版本
env | grep ROS                           # 查看所有 ROS 环境变量

# ========== 工作空间管理 ==========
cd ~/f1tenth_project/racecar_ws
source install/setup.bash                # 激活工作空间
colcon build                             # 编译所有包
colcon build --packages-select pkg_name  # 编译特定包
colcon list                              # 列出所有包

# ========== 运行节点和启动文件 ==========
ros2 run package_name script_name        # 运行脚本
ros2 launch package_name file.launch.py  # 启动文件
ros2 launch package_name file.launch.py --show-args  # 查看参数

# ========== Topic 操作 ==========
ros2 topic list                          # 列出所有 topic
ros2 topic echo /topic_name              # 实时显示 topic 内容
ros2 topic hz /topic_name                # 显示 topic 频率
ros2 topic pub /topic_name msg_type "{data: value}"  # 发布消息
ros2 topic info /topic_name              # 显示 topic 信息

# ========== Node 操作 ==========
ros2 node list                           # 列出所有节点
ros2 node info /node_name                # 显示节点详情（topic、service）
ros2 run package executable --ros-args -r /old_topic:=/new_topic  # Topic 重映射

# ========== 服务 (Service) 操作 ==========
ros2 service list                        # 列出所有服务
ros2 service call /service_name msg_type "{data: value}"  # 调用服务

# ========== 参数 (Parameter) 操作 ==========
ros2 param list                          # 列出所有参数
ros2 param get /node_name param_name     # 获取参数值
ros2 param set /node_name param_name value  # 设置参数值

# ========== 日志和调试 ==========
export ROS_LOG_LEVEL=DEBUG               # 设置日志级别
ros2 node info /node_name                # 查看节点状态
ros2 doctor --report                     # 系统诊断

# ========== Gazebo 特定命令 ==========
gazebo                                   # 启动 Gazebo
gazebo --verbose file.world              # 启动指定世界文件
killall gzserver && killall gzclient     # 强制关闭 Gazebo

# ========== TF 变换 ==========
ros2 run tf2_tools view_frames.py         # 生成 TF 树图
ros2 run tf2_ros tf2_echo frame1 frame2   # 查看两个 frame 的变换
```

---

## 📊 监控和诊断

### 实时监控脚本

创建 `monitor.sh`：

```bash
#!/bin/bash

echo "=== ROS2 节点状态 ==="
ros2 node list

echo -e "\n=== 关键 Topic 状态 ==="
for topic in /scan /vesc/odom /cmd_vel /move_base/status; do
    echo -n "$topic: "
    ros2 topic hz $topic 2>&1 | head -1
done

echo -e "\n=== Gazebo 状态 ==="
ros2 topic echo /gazebo/link_states --once | head -5

echo -e "\n=== 完成 ==="
```

运行：
```bash
chmod +x monitor.sh
./monitor.sh
```

### 故障排查流程图

```
问题：小车无法移动
  ├─ 检查 Gazebo 是否运行
  │   └─ ros2 topic list | grep gazebo
  ├─ 检查控制命令是否发送
  │   └─ ros2 topic echo /vesc/ackermann_cmd_mux/input/teleop
  ├─ 检查激光雷达数据
  │   └─ ros2 topic echo /scan
  └─ 检查 URDF 模型是否加载
      └─ ros2 topic echo /gazebo/link_states

问题：地图建不了
  ├─ 检查 GMapping 是否运行
  │   └─ ros2 node list | grep gmapping
  ├─ 检查激光扫描数据
  │   └─ ros2 topic hz /scan
  └─ 检查小车位置是否变化
      └─ ros2 topic echo /odom
```

---

## 📁 项目文件结构速查

```
racecar_ws/
├── src/
│   ├── racecar_control/
│   │   ├── scripts/
│   │   │   ├── keyboard_teleop.py      # 键盘遥控
│   │   │   └── servo_commands.py       # 舵机命令
│   │   └── launch/
│   │       └── teleop.launch.py        # 遥控启动文件
│   │
│   ├── racecar_gazebo/
│   │   ├── scripts/
│   │   │   ├── path_pursuit.py         # 路径追踪
│   │   │   ├── gazebo_odometry.py      # 里程计发布
│   │   │   ├── findLine.py             # 线检测
│   │   │   └── light_contrl.py         # 灯光控制
│   │   ├── launch/
│   │   │   ├── racecar.launch.py       # 基础启动
│   │   │   ├── racecar_rviz.launch.py  # RViz 启动
│   │   │   ├── gmapping.launch.py      # SLAM 启动
│   │   │   └── ...
│   │   ├── worlds/
│   │   │   ├── racecar_runway.world    # 跑道场景
│   │   │   ├── racecar_tunnel.world    # 隧道场景
│   │   │   └── ...
│   │   ├── config/
│   │   │   ├── amcl_params.yaml        # 定位参数
│   │   │   ├── racecar_rviz.rviz       # RViz 配置
│   │   │   └── ...
│   │   └── models/
│   │       ├── cone/                   # 路锥模型
│   │       ├── levine_track/           # 赛道模型
│   │       └── ...
│   │
│   └── racecar_description/
│       ├── urdf/
│       │   ├── racecar.xacro           # 主 URDF
│       │   ├── racecar.gazebo          # Gazebo 配置
│       │   └── ...
│       └── models/
│           └── （3D 模型文件）
│
├── install/                    # 编译输出
├── build/                      # 编译中间文件
└── ROS2_MIGRATION_GUIDE.md    # 本指南
```

---

## 🎯 任务检查清单

- [ ] ROS2 环境已安装和配置
- [ ] 工作空间已编译成功
- [ ] Gazebo 可以启动
- [ ] 能看到小车模型和赛道
- [ ] 激光雷达 topic 有数据
- [ ] 键盘遥控可以控制小车
- [ ] RViz 可以可视化
- [ ] 地图可以建立
- [ ] 路径规划可以工作
- [ ] 自主导航成功运行

---

## 📞 获取帮助

### 查看完整文档
```bash
cat ~/f1tenth_project/racecar_ws/ROS2_MIGRATION_GUIDE.md
cat ~/f1tenth_project/racecar_ws/ROS2_MIGRATION_IMPLEMENTATION.md
```

### 搜索特定问题
```bash
# 在文档中搜索关键词
grep -n "问题关键词" ROS2_MIGRATION_GUIDE.md
```

### ROS2 官方资源
- 官方文档：https://docs.ros.org/en/foxy/
- 社区问答：https://answers.ros.org/
- GitHub 讨论：https://github.com/ros2/ros2/discussions

