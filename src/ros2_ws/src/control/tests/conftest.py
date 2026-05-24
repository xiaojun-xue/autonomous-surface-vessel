"""Test configuration for control package."""
import sys
import os

# Add control source directory to path
_control_src = os.path.join(os.path.dirname(__file__), '..', 'src')
sys.path.insert(0, os.path.abspath(_control_src))

# Add common package parent directory for aqua_common imports
# Path: src/ros2_ws/src/common/aqua_common/  (contains the aqua_common package dir)
_common_parent = os.path.join(os.path.dirname(__file__), '..', '..', 'common', 'aqua_common')
sys.path.insert(0, os.path.abspath(_common_parent))
