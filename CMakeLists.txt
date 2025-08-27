cmake_minimum_required(VERSION 3.8)
project(omuni_pkg)

if(CMAKE_COMPILER_IS_GNUCXX OR CMAKE_CXX_COMPILER_ID MATCHES "Clang")
  add_compile_options(-Wall -Wextra -Wpedantic)
endif()

# find dependencies
find_package(ament_cmake REQUIRED)
find_package(rclcpp REQUIRED)
find_package(rclcpp_components REQUIRED)
find_package(geometry_msgs REQUIRED)
find_package(sensor_msgs REQUIRED)
find_package(std_msgs REQUIRED)
find_package(Eigen3 REQUIRED)

add_library(omuni_control SHARED src/control_omuni.cpp)

ament_target_dependencies(omuni_control
  rclcpp rclcpp_components
  geometry_msgs std_msgs sensor_msgs
  Eigen3
)

rclcpp_components_register_node(
 omuni_control
 PLUGIN "omuni_control::OmuniControl"
 EXECUTABLE omuni_control_node
)

ament_export_targets(export_component)
install(TARGETS omuni_control
        EXPORT export_component
        ARCHIVE DESTINATION lib
        LIBRARY DESTINATION lib
        RUNTIME DESTINATION bin
)

include_directories(${EIGEN3_INCLUDE_DIR})

if(BUILD_TESTING)
  find_package(ament_lint_auto REQUIRED)
  # the following line skips the linter which checks for copyrights
  # comment the line when a copyright and license is added to all source files
  set(ament_cmake_copyright_FOUND TRUE)
  # the following line skips cpplint (only works in a git repo)
  # comment the line when this package is in a git repo and when
  # a copyright and license is added to all source files
  set(ament_cmake_cpplint_FOUND TRUE)
  ament_lint_auto_find_test_dependencies()
endif()

install(
  DIRECTORY src launch config description world
  DESTINATION share/${PROJECT_NAME}
)

ament_package()
