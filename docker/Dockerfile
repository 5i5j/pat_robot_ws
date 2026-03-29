# Use the official ROS 2 Humble base image
FROM ros:humble-ros-base

# Prevent interactive prompts during installation
ENV DEBIAN_FRONTEND=noninteractive

# 1. Install System-level hardware communication and Vision dependencies
RUN apt-get update && apt-get install -y \
    python3-pip \
    i2c-tools \
    libgpiod-dev \
    python3-smbus \
    libusb-1.0-0-dev \
    usbutils \
    udev \
    libgoogle-glog-dev \
    libgflags-dev \
    libopencv-dev \
    libboost-all-dev \
    ros-humble-image-transport \
    ros-humble-cv-bridge \
    ros-humble-sensor-msgs \
    ros-humble-diagnostic-updater \
    ros-humble-angles \
    ros-humble-tf2-ros \
    ros-humble-tf2-geometry-msgs \
    libserial-dev \
    build-essential \
    cmake \
    && rm -rf /var/lib/apt/lists/*

# 2. Install Python libraries for BNO085 and other sensors
RUN pip3 install --upgrade pip && \
    pip3 install \
    Adafruit-Blinka \
    adafruit-circuitpython-bno08x \
    adafruit-extended-bus \
    smbus2 \
    Jetson.GPIO \
    numpy \
    setuptools==58.2.0

# 3. Force Blinka to recognize Jetson Orin Nano hardware
ENV BLINKA_FORCECHIP=JETSON_ORIN_NANO
ENV BLINKA_FORCEBOARD=JETSON_ORIN_NANO

# 4. Set up ROS 2 workspace
WORKDIR /ros2_ws

# 5. Automatically source ROS environment in bash and system-wide
RUN echo "source /opt/ros/humble/setup.bash" >> /etc/bash.bashrc && \
    echo "if [ -f /ros2_ws/install/setup.bash ]; then source /ros2_ws/install/setup.bash; fi" >> /etc/bash.bashrc

# Set PATH to include ROS bin directories
ENV PATH="/opt/ros/humble/bin:$PATH"
ENV PYTHONPATH="/opt/ros/humble/lib/python3.10/site-packages:$PYTHONPATH"

# Default to bash interactive mode
CMD ["bash"]