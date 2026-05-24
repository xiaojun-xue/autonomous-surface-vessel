"""Launch AQUA-X1 nodes with simulated sensor data (no hardware required)."""
from launch import LaunchDescription
from launch_ros.actions import Node


def generate_launch_description():
    return LaunchDescription([
        # Same perception/control stack (works with simulated sensor data)
        Node(
            package='aqua_perception',
            executable='ekf_localization',
            name='ekf_localization',
        ),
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
        Node(
            package='aqua_bridge',
            executable='mission_control',
            name='mission_control',
        ),
    ])
