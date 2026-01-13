嵌入式小组：
张天翔，凌龙，倪鸣

#SLAM建图完整步骤：


环境，每个终端都要有：
source /opt/ros/noetic/setup.bash
source devel/setup.bash


# 终端1：启动square_spurs环境，这是在gazebo中加载我们自己的费楼地图
roslaunch racecar_gazebo racecar.launch world_name:=spurs_new

# 终端2：启动SLAM建图
roslaunch racecar_gazebo gmapping.launch

# 终端3：启动RViz可视化界面 ⭐⭐⭐（关键步骤！）
roslaunch racecar_gazebo racecar_rviz.launch

# 保存地图：
rosrun map_server map_saver -f spurs_map

#导航完整操作流程
# 启动导航系统（使用保存的地图）
roslaunch racecar_gazebo racecar_spurs_navigation.launch

指定地图和建模运行：
roslaunch racecar_gazebo racecar_navigation_custom.launch map_file:=spurs_my.yaml world_name:=square_spurs