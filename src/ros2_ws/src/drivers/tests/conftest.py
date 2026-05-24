"""Mock ROS2 modules for testing pure Python driver logic."""
import sys
from unittest.mock import MagicMock

# Mock rclpy and all ROS2 message types
ros2_modules = ['rclpy', 'rclpy.node', 'sensor_msgs', 'sensor_msgs.msg',
                'geometry_msgs', 'geometry_msgs.msg', 'std_msgs', 'std_msgs.msg']

for mod in ros2_modules:
    if mod not in sys.modules:
        sys.modules[mod] = MagicMock()
