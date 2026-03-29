import rclpy
from rclpy.node import Node
from sensor_msgs.msg import Imu
import time
from .bno08x import BNO08X, BNO_REPORT_ACCELEROMETER, BNO_REPORT_GYROSCOPE, BNO_REPORT_ROTATION_VECTOR

class BNO085Node(Node):
    def __init__(self):
        super().__init__('bno085_node')
        
        # I2C Bus 7 is used on Jetson Orin Nano
        self.bus_num = 7
        self.address = 0x4a 
        
        try:
            # Initialize the custom BNO08X driver
            self.bno = BNO08X(bus_id=self.bus_num, address=self.address)
            
            # Enable standard IMU reports
            self.bno.enable_feature(BNO_REPORT_ACCELEROMETER)
            self.bno.enable_feature(BNO_REPORT_GYROSCOPE)
            self.bno.enable_feature(BNO_REPORT_ROTATION_VECTOR)
            
            self.get_logger().info(f"BNO085 initialized successfully on I2C bus {self.bus_num}")
            self.initialized = True
        except Exception as e:
            self.get_logger().error(f"Failed to initialize BNO085 hardware: {str(e)}")
            self.initialized = False

        # Publisher for IMU data
        self.imu_pub = self.create_publisher(Imu, 'imu/data', 10)
        
        # Timer for 50Hz (0.02 seconds interval)
        self.timer = self.create_timer(0.02, self.timer_callback)

    def timer_callback(self):
        if not self.initialized:
            return

        try:
            msg = Imu()
            msg.header.stamp = self.get_clock().now().to_msg()
            msg.header.frame_id = "imu_link"

            # 1. Orientation (Quaternion from Rotation Vector)
            quat = self.bno.quaternion # Expecting [i, j, k, real]
            msg.orientation.x = float(quat[0])
            msg.orientation.y = float(quat[1])
            msg.orientation.z = float(quat[2])
            msg.orientation.w = float(quat[3])

            # 2. Angular Velocity (Gyroscope)
            gyro = self.bno.gyro # Expecting [x, y, z]
            msg.angular_velocity.x = float(gyro[0])
            msg.angular_velocity.y = float(gyro[1])
            msg.angular_velocity.z = float(gyro[2])

            # 3. Linear Acceleration (Accelerometer)
            accel = self.bno.acceleration # Expecting [x, y, z]
            msg.linear_acceleration.x = float(accel[0])
            msg.linear_acceleration.y = float(accel[1])
            msg.linear_acceleration.z = float(accel[2])

            # Standard Covariance Matrices (Adjust based on sensor datasheet)
            msg.orientation_covariance = [0.01] * 9
            msg.angular_velocity_covariance = [0.01] * 9
            msg.linear_acceleration_covariance = [0.01] * 9

            self.imu_pub.publish(msg)
            
        except Exception as e:
            self.get_logger().warn(f"Error reading BNO085 data: {str(e)}")

def main(args=None):
    rclpy.init(args=args)
    node = BNO085Node()
    try:
        rclpy.spin(node)
    except KeyboardInterrupt:
        pass
    finally:
        node.destroy_node()
        rclpy.shutdown()

if __name__ == '__main__':
    main()