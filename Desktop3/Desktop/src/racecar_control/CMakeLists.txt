cmake_minimum_required(VERSION 3.5)
project(racecar_control)

find_package(ament_cmake REQUIRED)

install(
  DIRECTORY config launch
  DESTINATION share/${PROJECT_NAME}
)

install(PROGRAMS
  scripts/keyboard_teleop.py
  scripts/servo_commands.py
  DESTINATION lib/${PROJECT_NAME}
)

ament_package()
