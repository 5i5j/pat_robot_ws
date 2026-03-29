"""
File: imu_node.py
Description: ROS 2 Node for BNO085 IMU on Jetson Orin Nano.
"""
import rclpy
from rclpy.node import Node
from sensor_msgs.msg import Imu
from datetime import datetime

# 导入你之前的模块 (Importing your verified modules)
from .bno08x import initialize_bno
from .logger import DataLogger

class Bno085Node(Node):
    def __init__(self):
        super().__init__('bno085_publisher_node')
        
        # 1. Initialize Hardware & Logger
        self.sensor = initialize_bno()
        self.logger = DataLogger() # Optional: keep logging to Parquet
        
        if self.sensor is None:
            self.get_logger().error("Hardware Initialization Failed! Shutting down.")
            return

        # 2. Setup Publisher
        # Topic: /imu/data, QoS: 10 (Reliable)
        self.publisher_ = self.create_publisher(Imu, '/imu/data', 10)
        
        # 3. Setup Timer (50Hz = 0.02s)
        self.timer = self.create_timer(0.02, self.timer_callback)
        self.get_logger().info("BNO085 ROS 2 Node has started at 50Hz.")

    def timer_callback(self):
        try:
            quat = self.sensor.quaternion  # Read (i, j, k, real)
            
            # 4. Construct ROS 2 IMU Message
            msg = Imu()
            msg.header.stamp = self.get_clock().now().to_msg()
            msg.header.frame_id = 'bno085_link'
            
            # Map BNO085 Quat to ROS 2 Imu Quat
            msg.orientation.x = quat[0]
            msg.orientation.y = quat[1]
            msg.orientation.z = quat[2]
            msg.orientation.w = quat[3]
            
            # Publish to ROS 2 ecosystem
            self.publisher_.publish(msg)
            
            # Optional: Local Parquet Logging
            self.logger.log_imu_data("Brave_Arm_01", datetime.now().isoformat(), quat)
            
        except Exception as e:
            self.get_logger().warn(f"Read failure: {e}")

def main(args=None):
    rclpy.init(args=args)
    node = Bno085Node()
    try:
        rclpy.spin(node)
    except KeyboardInterrupt:
        # Save remaining data to Parquet before exiting
        node.logger.save_to_parquet()
        node.get_logger().info("Shutting down and saving logs...")
    finally:
        node.destroy_node()
        rclpy.shutdown()

if __name__ == '__main__':
    main()