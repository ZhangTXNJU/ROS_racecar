# 无人车竞速说明
- ROS1版本、ROS2版本均可。附带参考资料为ROS1（Melody）版本。
- ROS1版本需为Noetic！！！
- 同等实现下，ROS2版本评分更高。
- 项目文档已附新版参考网址，这里附件racecar教程为老板本，注意版本名称的替换，仅供参考。

## 基础赛道地图
如附件中文件：racecar_runway_barrierfree.world

---

# 项目提交
按队伍提交压缩包，内容包括：
1. 工程源码, src文件夹。
2. 技术报告，参见模板。
3. 录屏视频，mp4格式, 包含如下两个视频，总共不大于200M
    a) 无障碍物建图
    b) 随机加入障碍物后导航
4. 说明文件，包括组成队员，各自负责的工作等。
5. 使用手册。

### 提交格式
压缩包，文件名为“姓名1学号1姓名2学号2….zip”

---

# 嵌入式系统概论课程项目
## 课程项目介绍
### 方案一、基础:F1TENTH 无人车竞速赛
自动驾驶需要在模拟环境中进行大量开发，以便在将算法应用于汽车之前对其做出良好评估。对于仿真竞赛，使用 F1TENTH Gym，这是一个用 Python 编写的异步 2D 模拟器。该模拟器运行速度比实时执行快 30 倍，提供真实的车辆模拟和碰撞检测，可运行多个车辆实例，并发布激光扫描和里程计数据。

线上仿真以ROS 机器人操作系统为核心，在Gazebo 仿真平台中进行竞赛，Gazebo 仿真平台是一个独立的开源机器人仿真平台，支持多种开源物理引擎，能够模拟机器人常用的传感器(如激光雷达、摄像头、IMU 等)，在仿真环境中操控无人车，精确模拟各种自动驾驶驾驶情境，如路径规划、传感器模拟和实时数据反馈，以提高无人车的性能和效率。

#### 按以下要求进阶:
1. 在仿真环境下，按照帮助文档部署，了解整体流程及使用的算法
2. 优化，提升圈速
3. 按照费楼7 楼走廊布局制作地图，并作为比赛地图
4. 如有可能，尝试实际机器人的建图和运行(以在机器人上有相关资源)

#### Racecar 参考
- https://github.com/f1tenth/f1tenth_gym_ros
- https://docs.tianbot.com/competition/f1tenth_online/env-config.html
- https://docs.tianbot.com/competition/f1tenth_online/contest-rules.html
- https://icra2024-race.f1tenth.org/f1tenth_ressources.html
- https://blog.csdn.net/weixin_51772802/article/details/129150396

