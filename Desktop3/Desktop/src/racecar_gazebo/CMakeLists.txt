cmake_minimum_required(VERSION 3.5)
project(racecar_gazebo)

# Default to C++14
if(NOT CMAKE_CXX_STANDARD)
  set(CMAKE_CXX_STANDARD 14)
endif()

if(CMAKE_COMPILER_IS_GNUCXX OR CMAKE_CXX_COMPILER_ID MATCHES "Clang")
  add_compile_options(-Wall -Wextra -Wpedantic)
endif()

find_package(ament_cmake REQUIRED)
find_package(rclcpp REQUIRED)
find_package(ackermann_msgs REQUIRED)
find_package(geometry_msgs REQUIRED)
find_package(sensor_msgs REQUIRED)
find_package(std_msgs REQUIRED)
find_package(cv_bridge REQUIRED)
find_package(image_transport REQUIRED)
# find_package(gazebo_ros REQUIRED)  # Disabled due to DART path issue
find_package(trajectory_msgs REQUIRED)
find_package(OpenCV REQUIRED)

add_executable(findLine src/findLine.cpp)
ament_target_dependencies(findLine
  rclcpp
  ackermann_msgs
  geometry_msgs
  sensor_msgs
  std_msgs
  cv_bridge
  image_transport
  # gazebo_ros  # Disabled
  trajectory_msgs
  OpenCV
)

# Install executable
install(TARGETS findLine
  DESTINATION lib/${PROJECT_NAME}
)

# Install directories
install(
  DIRECTORY config launch map model worlds
  DESTINATION share/${PROJECT_NAME}
)

# Install python scripts
install(PROGRAMS
  scripts/findLine.py
  scripts/gazebo_odometry.py
  scripts/global_hybrid_A_star.py
  scripts/keyboard_teleop.py
  scripts/light_contrl.py
  scripts/path_pursuit.py
  scripts/ackermann_to_twist.py
  DESTINATION lib/${PROJECT_NAME}
)

ament_package()
