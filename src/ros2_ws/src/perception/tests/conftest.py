"""Mock ROS2 modules and set up import paths for perception tests."""
import sys
import os
from unittest.mock import MagicMock

# Perception src: .../perception/src
_this_dir = os.path.dirname(os.path.abspath(__file__))
_perception_src = os.path.join(_this_dir, '..', 'src')
sys.path.insert(0, os.path.abspath(_perception_src))

# aqua_common: .../common/aqua_common (where `import aqua_common` resolves)
_common_pkg = os.path.join(_this_dir, '..', '..', 'common', 'aqua_common')
sys.path.insert(0, os.path.abspath(_common_pkg))

# Mock ROS2 modules
ros2_modules = ['rclpy', 'rclpy.node', 'sensor_msgs', 'sensor_msgs.msg',
                'geometry_msgs', 'geometry_msgs.msg', 'std_msgs', 'std_msgs.msg',
                'nav_msgs', 'nav_msgs.msg', 'aqua_msgs', 'aqua_msgs.msg']

for mod in ros2_modules:
    if mod not in sys.modules:
        sys.modules[mod] = MagicMock()
