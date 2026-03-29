#!/bin/bash
# File: run_docker.sh

# 1. Force XHCI controller to stay awake
# Prevent USB controller from sleeping to maintain camera connection
echo "Waking up XHCI controllers..."
for i in $(ls /sys/bus/pci/drivers/tegra-xusb/*.usb/usb_device/*/device/power/control 2>/dev/null); do
    echo on | sudo tee $i > /dev/null
done

# 2. Set USBFS memory limit on the host
# Increase USBFS memory to 2048MB for high-bandwidth raw image streams
echo "Setting USBFS memory limit to 2048MB..."
sudo sh -c 'echo 2048 > /sys/module/usbcore/parameters/usbfs_memory_mb'

# 3. Increase Kernel Network Buffers for high-bandwidth ROS 2 streams
# Optimizing Network Buffers to prevent packet loss (优化内核网络缓冲区)
echo "Optimizing Network Buffers for Camera Data..."
sudo sysctl -w net.core.rmem_max=16777216
sudo sysctl -w net.core.wmem_max=16777216

# 4. Apply standard Jetson performance settings
# Set to MAXN mode and lock clocks (应用 Jetson 性能配置)
echo "Applying performance profiles..."
sudo nvpmodel -m 0
sudo jetson_clocks

# 5. FIX: Ensure FastDDS config exists on host before mounting
# This prevents the "File Not Found" warning in the container
SCRIPT_DIR="$( cd "$( dirname "${BASH_SOURCE[0]}" )" &> /dev/null && pwd )"
PROJECT_ROOT="$(dirname "$SCRIPT_DIR")"
DDS_DIR="$PROJECT_ROOT/docker"
DDS_FILE="$DDS_DIR/fastdds_config.xml"

if [ ! -f "$DDS_FILE" ]; then
    echo "Creating missing FastDDS config at $DDS_FILE..."
    mkdir -p "$DDS_DIR"
    cat <<EOF > "$DDS_FILE"
<?xml version="1.0" encoding="UTF-8" ?>
<profiles xmlns="http://www.eprosima.com/XMLSchemas/fastrtps_profiles">
    <transport_descriptors>
        <transport_descriptor>
            <transport_id>udp_transport</transport_id>
            <type>UDPv4</type>
        </transport_descriptor>
    </transport_descriptors>
    <participant profile_name="default_participant_profile" is_default_profile="true">
        <rtps>
            <useBuiltinTransports>true</useBuiltinTransports>
            <userTransports>
                <transport_id>udp_transport</transport_id>
            </userTransports>
        </rtps>
    </participant>
</profiles>
EOF
fi

# 6. Prepare directory and script permissions
chmod +x "$SCRIPT_DIR/setup_camera.sh"

# 7. Restart Container via Docker Compose
cd "$PROJECT_ROOT/docker"
export DISPLAY=${DISPLAY:-:0}

echo "Restarting Docker containers..."
docker compose down
docker compose up -d

# 8. Fix SHM Permissions (CRITICAL for Discovery between root container and user host)
echo "Fixing SHM permissions for Domain 22..."
sudo chmod 777 /dev/shm/
sudo chmod 666 /dev/shm/fastrtps* 2>/dev/null || true

# 8. Post-launch diagnostic
echo "------------------------------------------------"
echo "Container started. Waiting 5s for camera status..."
sleep 5
docker logs pat_robot_container
echo "------------------------------------------------"
echo "CRITICAL: Run the following command in your CURRENT terminal:"
echo "export ROS_DOMAIN_ID=22 && export RMW_IMPLEMENTATION=rmw_fastrtps_cpp && export FASTRTPS_DEFAULT_PROFILES_FILE=$DDS_FILE && ros2 node list"