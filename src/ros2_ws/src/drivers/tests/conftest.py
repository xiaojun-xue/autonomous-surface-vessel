"""Mock ROS2 modules for testing pure Python driver logic."""
import sys
import os
from unittest.mock import MagicMock

# Add src directory to path for 'drivers' package import
src_dir = os.path.join(os.path.dirname(__file__), '..', 'src')
if src_dir not in sys.path:
    sys.path.insert(0, os.path.abspath(src_dir))

# Mock rclpy and all ROS2 message types
ros2_modules = ['rclpy', 'rclpy.node', 'sensor_msgs', 'sensor_msgs.msg',
                'geometry_msgs', 'geometry_msgs.msg', 'std_msgs', 'std_msgs.msg']

for mod in ros2_modules:
    if mod not in sys.modules:
        sys.modules[mod] = MagicMock()
