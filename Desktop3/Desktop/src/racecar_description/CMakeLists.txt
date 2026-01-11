cmake_minimum_required(VERSION 3.5)
project(racecar_description)

find_package(ament_cmake REQUIRED)

install(
  DIRECTORY meshes models urdf
  DESTINATION share/${PROJECT_NAME}
)

ament_package()
