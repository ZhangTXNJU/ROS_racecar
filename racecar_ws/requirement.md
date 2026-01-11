无人车竞速项目要求与实现方案（ROS2+Ubuntu20.04 版）
一、项目核心要求

    组队要求：2-3 人一组，确定选题后需填写在线表格（https://docs.qq.com/sheet/DTGhBc3hsWFBrb2JM?no_promotion=1&tab=BB08J2），优先级参考项目内容与提交顺序。
    功能要求：
        基于 ROS（支持 ROS1 Noetic/ROS2，ROS2 评分更高）和 Gazebo 仿真平台，部署 F1TENTH Gym 仿真环境，掌握路径规划、传感器模拟等核心流程与算法。
        优化控制策略与路径规划算法，提升无人车圈速。
        按费楼 7 楼走廊布局制作自定义比赛地图，替换默认基础赛道（racecar_runway_barrierfree.world）。
        条件允许时，对接真实机器人完成建图与运行验证。
    提交要求：
        压缩包命名格式为 “姓名 1 学号 1 姓名 2 学号 2….zip”，包含工程源码（src 文件夹）、技术报告（按模板）、录屏视频（2 个 MP4 文件，总计≤200M：无障碍物建图 + 随机障碍物导航）、队员分工说明、使用手册。

二、实现方案（ step-by-step ）
1. 环境搭建

    虚拟机安装：下载 VMware Workstation Pro 14/15 版本（提供密钥：FU51H-67Z03-H89LQ-XMN5G-WZ094 等 12 组），安装路径避免中文。创建自定义虚拟机，配置 1 个处理器（4 核，不超过实际线程数 2/3）、1GB 内存、20GB 虚拟磁盘（NAT 网络模式）。
    Ubuntu 系统安装：下载 Ubuntu 20.04 桌面版镜像（http://mirrors.ustc.edu.cn/ubuntu-releases/20.04/），挂载镜像后安装，选择 “清除整个磁盘并安装 Ubuntu”，设置上海时区、汉语键盘布局及用户密码。
    VMware Tools 安装：启动 Ubuntu 后，点击 “虚拟机→安装 VMware Tools”，将压缩包复制到 /opt 文件夹（权限不足时用sudo nautilus打开文件管理器），解压后执行./vmware-install.pl，一路回车默认安装（遇到 [no] 时输入 y），重启虚拟机生效。后续可设置共享文件夹（主机路径如 D:\myshare，虚拟机在 /mnt/hgfs/myshare 访问），并通过 “查看” 菜单调整窗口大小（全屏快捷键 Ctrl+Alt+Enter）。
    ROS2 安装（以 Foxy 为例）：
        更换南京大学镜像（http://mirrors.nju.edu.cn/ubuntu），勾选 main/universe/restricted/multiverse 选项并重载。
        配置软件源和密钥：sudo sh -c 'echo "deb http://packages.ros.org/ros/ubuntu $(lsb_release -sc) main" > /etc/apt/sources.list.d/ros-latest.list'，再添加两个密钥（具体命令参考 ROS2 官方文档）。
        更新并安装 ROS2 桌面版：sudo apt-get update && sudo apt-get install ros-foxy-desktop-full。
        配置环境变量：echo "source /opt/ros/foxy/setup.bash" >> ~/.bashrc && source ~/.bashrc。
        安装依赖工具：sudo apt install python3-colcon-common-extensions python3-rosdep2，初始化 rosdep：sudo rosdep init && rosdep update。
    核心依赖包安装：sudo apt-get install ros-foxy-amcl ros-foxy-gmapping ros-foxy-move-base-flex ros-foxy-teb-local-planner ros-foxy-rtabmap-ros ros-foxy-gazebo-ros-control python3-rosinstall python-rosinstall-generator python-wstool build-essential。
    F1TENTH Gym_ros2 部署：克隆 ROS2 适配版源码（https://github.com/f1tenth/f1tenth_gym_ros2）到 ROS2 工作空间（如racecar2_ws/src），编译并配置环境变量：cd ~/racecar2_ws && colcon build && echo "source ~/racecar2_ws/install/setup.bash" >> ~/.bashrc && source ~/.bashrc。

2. 核心功能实现

    仿真环境启动：
        打开终端启动 ROS2 核心：ros2 launch ros2 launch（替代 roslaunch）。
        启动 Gazebo 仿真（加载赛道）：cd ~/racecar2_ws && ros2 launch racecar_gazebo racecar_runway_navigation.launch。
        启动 RViz2 可视化：cd ~/racecar2_ws && ros2 launch racecar_gazebo racecar_rviz.launch。
    自主导航实现：在 RViz2 中点击 “2D Nav Goal” 按钮设置目标点，启动路径跟踪脚本：ros2 run racecar_gazebo path_pursuit.py，无人车将通过 move_base-flex（全局规划用 A*/Dijkstra 算法，本地规划用动态窗口算法）实现自主导航，AMCL 算法负责定位。
    自定义地图制作：采集费楼 7 楼走廊实际尺寸（长度、宽度、转弯角度等），使用 Gazebo 地图编辑工具制作.world 格式地图，放入racecar_gazebo/worlds目录，修改 launch 文件中的地图路径即可加载。
    圈速优化：
        调整路径规划参数：修改racecar_gazebo/config中全局 / 本地规划器参数（如路径平滑系数、速度阈值）。
        优化控制参数：在racecar_control/config中调整转向 PID 参数，减少转向延迟和速度波动。
        传感器参数调整：在racecar_description/urdf中，分别在和注释下修改激光雷达、摄像头参数，提升检测精度。

3. 常见问题排查

    Gazebo 启动黑屏：1. 下载模型文件到本地：cd ~/.gazebo/models && wget http://file.ncnynl.com/ros/gazebo_models.txt && wget -i gazebo_models.txt && ls model.tar.g* | xargs -n1 tar xzvf；2. 关闭 3D 图形加速：export LIBGL_ALWAYS_SOFTWARE=1。
    报错 exitcode139/134：1. 更新 Gazebo 到适配版本：sudo apt update && sudo apt upgrade；2. 重启 Gazebo：killall gzserver && killall gzclient。
    找不到 OpenCV 头文件：执行locate OpenCVConfig.cmake获取路径，修改racecar2_ws/src/racecar_gazebo/CMakeLists.txt第 7 行，替换为实际路径（如set(OpenCV_DIR /opt/ros/foxy/share/OpenCV-3.3.1-dev/)）。
    源码编译报错：确保 package.xml 声明所有 ROS2 依赖，用colcon build --packages-select racecar_gazebo指定包编译。

4. 可选扩展：真实机器人运行
若有相关资源，可将仿真算法迁移到真实 F1TENTH 无人车，连接激光雷达、摄像头等传感器，适配硬件驱动参数（修改 system 文件夹中阿克曼消息转换文件），在费楼 7 楼走廊完成实地建图与竞速测试。