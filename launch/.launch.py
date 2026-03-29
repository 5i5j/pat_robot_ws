from setuptools import find_packages, setup
import os
from glob import glob

package_name = 'sensor_hardware_drivers'

setup(
    name=package_name,
    version='0.0.0',
    packages=find_packages(exclude=['test']),
    data_files=[
        ('share/ament_index/resource_index/packages',
            ['resource/' + package_name]),
        ('share/' + package_name, ['package.xml']),
        # 推荐增加这一行：确保以后 launch 文件夹里的文件能被找到
        (os.path.join('share', package_name, 'launch'), glob(os.path.join('launch', '*launch.[pxy][yma]*'))),
    ],
    install_requires=['setuptools', 'rclpy', 'geometry_msgs'],
    zip_safe=True,
    maintainer='tim',
    maintainer_email='tim@todo.todo',
    description='BNO085 IMU driver and probe pose publisher for PAT automation',
    license='Apache-2.0',
    extras_require={
        'test': [
            'pytest',
        ],
    },
    entry_points={
        'console_scripts': [
            # 运行命令: ros2 run sensor_hardware_drivers probe_publisher
            'probe_publisher = sensor_hardware_drivers.probe_pose_publisher:main',
        ],
    },
)