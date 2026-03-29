from setuptools import find_packages, setup

package_name = 'sensor_hardware_drivers'

setup(
    name=package_name,
    version='0.0.1',
    packages=find_packages(exclude=['test']),
    data_files=[
        ('share/ament_index/resource_index/packages',
            ['resource/' + package_name]),
        ('share/' + package_name, ['package.xml']),
    ],
    install_requires=['setuptools', 'rclpy', 'geometry_msgs', 'sensor_msgs'],
    zip_safe=True,
    maintainer='tim',
    maintainer_email='tim@todo.todo',
    description='BNO085 IMU driver and probe pose publisher',
    license='Apache-2.0',
    entry_points={
        'console_scripts': [
            'bno085_node = sensor_hardware_drivers.bno085_node:main',
            'probe_publisher = sensor_hardware_drivers.probe_pose_publisher:main',
        ],
    },
)
