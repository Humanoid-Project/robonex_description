cmake_minimum_required(VERSION 3.8)
project(ver2_description)

find_package(ament_cmake REQUIRED)

install(
  DIRECTORY config launch meshes mjcf urdf xacro
  DESTINATION share/${PROJECT_NAME}
)

ament_package()
