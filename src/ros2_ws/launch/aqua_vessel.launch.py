"""Launch all AQUA-X1 nodes for real hardware deployment."""
from launch import LaunchDescription
from launch_ros.actions import Node


def generate_launch_description():
    return LaunchDescription([
        # Drivers
        Node(
            package='aqua_drivers',
            executable='gps_driver',
            name='gps_driver',
            parameters=[{'port': '/dev/ttyAMA1', 'baudrate': 9600}],
        ),
        Node(
            package='aqua_drivers',
            executable='imu_driver',
            name='imu_driver',
        ),
        Node(
            package='aqua_drivers',
            executable='sensor_driver',
            name='sensor_driver',
        ),

        # Perception
        Node(
            package='aqua_perception',
            executable='ekf_localization',
            name='ekf_localization',
        ),
        Node(
            package='aqua_perception',
            executable='yolo_detector',
            name='yolo_detector',
            parameters=[{'use_npu': True}],
        ),
        Node(
            package='aqua_perception',
            executable='stereo_depth',
            name='stereo_depth',
        ),
        Node(
            package='aqua_perception',
            executable='occupancy_grid',
            name='occupancy_grid',
        ),

        # Control
        Node(
            package='aqua_control',
            executable='pid_controller',
            name='pid_controller',
        ),
        Node(
            package='aqua_control',
            executable='kinematics_solver',
            name='kinematics_solver',
        ),

        # Bridge
        Node(
            package='aqua_bridge',
            executable='motor_bridge',
            name='motor_bridge',
            parameters=[{'uart_port': '/dev/ttyAMA2', 'uart_baudrate': 115200}],
        ),
        Node(
            package='aqua_bridge',
            executable='mission_control',
            name='mission_control',
        ),
    ])
