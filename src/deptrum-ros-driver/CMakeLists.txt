cmake_minimum_required(VERSION 3.5)

# Set the project name to match package.xml exactly
project(deptrum-ros-driver-aurora930)

set(STREAM_SDK_TYPE "AURORA930" CACHE STRING "Type of Device SDK to build")
string(TOLOWER ${STREAM_SDK_TYPE} LOWER_STREAM_SDK_TYPE)

# Default to C99/C++17
if(NOT CMAKE_C_STANDARD)
  set(CMAKE_C_STANDARD 99)
endif()
if(NOT CMAKE_CXX_STANDARD)
  set(CMAKE_CXX_STANDARD 17)
endif()

# Ensure that the installed executable can find the shared libraries
set(CMAKE_INSTALL_RPATH "${CMAKE_INSTALL_PREFIX}/lib")
set(CMAKE_INSTALL_RPATH_USE_LINK_PATH TRUE)

# Find ROS 2 base packages
find_package(ament_cmake REQUIRED)
find_package(rclcpp REQUIRED)

# Detect ROS Distro
string(FIND "${rclcpp_DIR}" "galactic" substring_index)
if(NOT "${substring_index}" EQUAL -1)
  set(ROS_DISTRO galactic)
endif()
string(FIND "${rclcpp_DIR}" "foxy" substring_index)
if(NOT "${substring_index}" EQUAL -1)
  set(ROS_DISTRO foxy)
endif()
string(FIND "${rclcpp_DIR}" "humble" substring_index)
if(NOT "${substring_index}" EQUAL -1)
  set(ROS_DISTRO humble)
endif()

set(CMAKE_MODULE_PATH ${PROJECT_SOURCE_DIR}/cmake ${CMAKE_MODULE_PATH})
add_definitions(-DSTREAM_SDK_TYPE_${STREAM_SDK_TYPE})

# Optimization for Jetson Orin Nano (Cortex-A78AE)
if(CMAKE_SYSTEM_PROCESSOR MATCHES "aarch64")
    add_compile_options(-O3 -march=armv8.2-a+fp16+rcpc+dotprod+crypto -mtune=cortex-a78ae -pthread -Wall)
else()
    add_compile_options(-std=c++17 -O3 -march=native -pthread -Wall)
endif()

# Version Definitions for Aurora 930
set(ROS_MAJOR_VERSION_AURORA930 0)
set(ROS_MINOR_VERSION_AURORA930 2)
set(ROS_REVISION_VERSION_AURORA930 1001)

# SDK Configuration
set(DEPTRUM_STREAM_SDK_VERSION 1.1.19)
set(STREAM_SDK_LIBS deptrum_stream_aurora900)
set(STREAM_SDK_PKG_NAME "deptrum-stream-aurora900-linux-aarch64-v1.1.19-18.04")

# Generate version header
configure_file(
  "${CMAKE_CURRENT_SOURCE_DIR}/version_ros_aurora930.h.in"
  "${CMAKE_CURRENT_SOURCE_DIR}/version_ros_aurora930.h"
)

# Set paths for includes and libraries from 'ext' directory
set(STREAM_SDK_PACKAGE_PATH ${CMAKE_CURRENT_SOURCE_DIR}/ext/${STREAM_SDK_PKG_NAME})
set(GLOG_PATH ${CMAKE_CURRENT_SOURCE_DIR}/ext/glog-0.4.0)
set(GFLAGS_PATH ${CMAKE_CURRENT_SOURCE_DIR}/ext/gflags-2.2.2)

include_directories(include)
include_directories(${STREAM_SDK_PACKAGE_PATH}/include)
include_directories(${GLOG_PATH}/include)
include_directories(${GFLAGS_PATH}/include)

link_directories(${STREAM_SDK_PACKAGE_PATH}/lib)
link_directories(${GLOG_PATH}/lib)
link_directories(${GFLAGS_PATH}/lib)

# Find ROS 2 and System dependencies
find_package(std_msgs REQUIRED)
find_package(sensor_msgs REQUIRED)
find_package(cv_bridge REQUIRED)
find_package(OpenCV REQUIRED COMPONENTS core highgui imgproc videoio)
find_package(geometry_msgs REQUIRED)
find_package(tf2 REQUIRED)
find_package(tf2_ros REQUIRED)
find_package(tf2_geometry_msgs REQUIRED)
find_package(angles REQUIRED)

# Build the node
add_executable(aurora930_node 
  src/ros2_node.cc 
  src/ros2_device.cc 
  src/aurora900_ros2_device.cc 
  src/camera_parameters.cc
)

# Explicitly link atomic and dl for embedded ARM platforms
target_link_libraries(aurora930_node 
  ${STREAM_SDK_LIBS} 
  ${OpenCV_LIBS}
  glog
  gflags
  pthread
  atomic
  dl
)

ament_target_dependencies(aurora930_node 
  rclcpp std_msgs sensor_msgs cv_bridge geometry_msgs tf2 tf2_ros tf2_geometry_msgs angles
)

# Install rules
install(TARGETS aurora930_node 
  DESTINATION lib/${PROJECT_NAME}
)

# Install launch files
install(DIRECTORY launch_aurora930/launch 
  DESTINATION share/${PROJECT_NAME} 
  FILES_MATCHING PATTERN "*.py"
)

# Install shared libraries to lib folder
# Fixed: Install using directory matching or specific existing files to avoid symlink errors
install(DIRECTORY ${STREAM_SDK_PACKAGE_PATH}/lib/
  DESTINATION lib
  FILES_MATCHING PATTERN "libdeptrum_stream_aurora900.so*"
)

# Only install glog/gflags if they are needed for standalone runtime
# Using a more robust way to install these third-party libs
if(EXISTS "${GLOG_PATH}/lib")
    install(DIRECTORY ${GLOG_PATH}/lib/
      DESTINATION lib
      FILES_MATCHING PATTERN "libglog.so*"
    )
endif()

if(EXISTS "${GFLAGS_PATH}/lib")
    install(DIRECTORY ${GFLAGS_PATH}/lib/
      DESTINATION lib
      FILES_MATCHING PATTERN "libgflags.so*"
    )
endif()

ament_package()