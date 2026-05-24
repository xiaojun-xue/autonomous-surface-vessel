cmake_minimum_required(VERSION 3.8)
project(aqua_msgs)

find_package(ament_cmake REQUIRED)
find_package(rosidl_default_generators REQUIRED)
find_package(std_msgs REQUIRED)

rosidl_generate_interfaces(${PROJECT_NAME}
  "msg/MotorCmd.msg"
  "msg/MotorCmdArray.msg"
  "msg/Telemetry.msg"
  "msg/VesselStatus.msg"
  "msg/Detection.msg"
  "msg/MissionGoal.msg"
  "msg/ModeCommand.msg"
  DEPENDENCIES std_msgs
)

ament_export_dependencies(rosidl_default_runtime)
ament_package()
