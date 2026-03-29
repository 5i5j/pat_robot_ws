#!/bin/bash
# File: setup_camera.sh

# 1. Environment and Memory
# Increase USBFS memory limit to handle high-bandwidth depth stream
if [ -f /sys/module/usbcore/parameters/usbfs_memory_mb ]; then
    echo 2048 > /sys/module/usbcore/parameters/usbfs_memory_mb
fi

# 2. Permissions
# Ensure I2C and USB devices are accessible
chmod -R 777 /dev/bus/usb/
chmod 666 /dev/i2c-7 2>/dev/null

# 3. Source ROS 2 and local workspace
source /opt/ros/humble/setup.bash

if [ -f /ros2_ws/install/setup.bash ]; then
    source /ros2_ws/install/setup.bash
    echo "Local workspace sourced successfully."
else
    echo "ERROR: /ros2_ws/install/setup.bash not found! Ensure colcon build was successful."
    exit 1
fi

# 4. ROS 2 Communication Optimization
# Set ROS_DOMAIN_ID to ensure consistency between host and container
export ROS_DOMAIN_ID=22
export RMW_IMPLEMENTATION=rmw_fastrtps_cpp

# DDS Configuration Guard: Ensure the config file path is valid
# This matches the volume mount in your docker-compose.yml
DDS_CONFIG_PATH="/ros2_ws/docker/fastdds_config.xml"

if [ -f "$DDS_CONFIG_PATH" ]; then
    export FASTRTPS_DEFAULT_PROFILES_FILE="$DDS_CONFIG_PATH"
    echo "FastDDS configuration loaded from $DDS_CONFIG_PATH"
else
    echo "Warning: FastDDS config not found at $DDS_CONFIG_PATH. Using default discovery."
    unset FASTRTPS_DEFAULT_PROFILES_FILE
fi

# 5. Launch BNO085 IMU Node in background
echo "Starting BNO085 IMU node..."
ros2 run sensor_hardware_drivers bno085_node &

# Wait for IMU hardware to stabilize before starting camera
sleep 2

# 6. Launch Aurora 930 Camera
echo "Starting Aurora 930 driver..."
if ros2 pkg prefix deptrum-ros-driver-aurora930 > /dev/null 2>&1; then
    ros2 launch deptrum-ros-driver-aurora930 aurora930_launch.py
else
    echo "ERROR: Package 'deptrum-ros-driver-aurora930' not found."
fi

# 7. Keep the container alive
tail -f /dev/null