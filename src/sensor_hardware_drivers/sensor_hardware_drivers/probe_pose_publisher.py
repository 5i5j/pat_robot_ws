import rclpy
from rclpy.node import Node
from geometry_msgs.msg import Quaternion
# 导入你刚才确认过的底层驱动逻辑
from .bno08x import initialize_bno 

class ProbePosePublisher(Node):
    def __init__(self):
        super().__init__('probe_pose_publisher')
        
        # 1. 创建发布者：话题名为 /sensor/probe_pose，队列深度 10
        self.publisher_ = self.create_publisher(Quaternion, '/sensor/probe_pose', 10)
        
        # 2. 初始化硬件（来自 bno08x.py）
        self.get_logger().info('Initializing BNO085 hardware on Bus 7...')
        self.sensor = initialize_bno()
        
        if self.sensor:
            # 3. 创建定时器：50Hz (1/50 = 0.02s)
            self.timer = self.create_timer(0.02, self.timer_callback)
            self.get_logger().info('BNO085 Initialized. Publishing at 50Hz.')
        else:
            self.get_logger().error('Critical Hardware Error: Could not connect to BNO085!')

    def timer_callback(self):
        try:
            # 获取四元数 (i, j, k, real) -> 根据 Adafruit 库通常返回 4 个值的元组
            quat = self.sensor.quaternion 
            
            if quat is not None:
                msg = Quaternion()
                # 根据 BNO08x 库定义，通常顺序为 (x, y, z, w) 或类似，需与实际匹配
                msg.x = float(quat[0])
                msg.y = float(quat[1])
                msg.z = float(quat[2])
                msg.w = float(quat[3])
                
                self.publisher_.publish(msg)
            else:
                self.get_logger().warn('Sensor returned None for quaternion.')
                
        except Exception as e:
            self.get_logger().error(f'Runtime Error during sensor read: {str(e)}')

def main(args=None):
    rclpy.init(args=args)
    node = ProbePosePublisher()
    try:
        rclpy.spin(node)
    except KeyboardInterrupt:
        node.get_logger().info('Node stopped by user.')
    finally:
        node.destroy_node()
        rclpy.shutdown()

if __name__ == '__main__':
    main()