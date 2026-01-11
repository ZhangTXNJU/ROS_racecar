cd /home/zhangtx/f1tenth_project/Desktop3/Desktop
rm -rf build/ install/ log/
source /opt/ros/foxy/setup.bash
colcon build --symlink-install --allow-overriding ackermann_msgs
source install/setup.bash

启动方式：
A：启动Gazebo仿真
cd /home/zhangtx/f1tenth_project/Desktop3/Desktop
source /opt/ros/foxy/setup.bash
source install/setup.bash
ros2 launch racecar_gazebo racecar.launch.py

B：启动键盘遥控
cd /home/zhangtx/f1tenth_project/Desktop3/Desktop
source /opt/ros/foxy/setup.bash
source install/setup.bash
ros2 launch racecar_control teleop.launch.py