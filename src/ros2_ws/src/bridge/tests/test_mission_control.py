"""Tests for mission control state machine."""
import sys
import os
from unittest.mock import MagicMock

# Add common package to path before any imports
_common_parent = os.path.join(os.path.dirname(__file__), '..', '..', 'common', 'aqua_common')
sys.path.insert(0, os.path.abspath(_common_parent))

# Create a mock Node class that can be inherited (before importing mission_control)
class MockNode:
    """Mock rclpy Node for testing."""

    def __init__(self, node_name=None, **kwargs):
        self.node_name = node_name
        self._params = {}

    def get_logger(self):
        return MagicMock()

    def declare_parameter(self, name, default=None):
        self._params[name] = default

    def get_parameter(self, name):
        result = MagicMock()
        result.value = self._params.get(name)
        return result

    def create_publisher(self, msg_type, topic, queue_size):
        return MagicMock()


# Mock the rclpy modules
mock_rclpy = MagicMock()
mock_rclpy_node = MagicMock()
mock_rclpy_node.Node = MockNode
mock_rclpy.Node = MockNode

sys.modules['rclpy'] = mock_rclpy
sys.modules['rclpy.node'] = mock_rclpy_node

# Import real aqua_common types (available via conftest.py sys.path)
from aqua_common.types import VesselMode, Pose2D, GeoPoint
from aqua_common.math import haversine_distance, bearing_to

# Mock aqua_msgs.msg
mock_aqua_msgs = MagicMock()
mock_aqua_msgs.msg.Telemetry = MagicMock
mock_aqua_msgs.msg.VesselStatus = MagicMock
mock_aqua_msgs.msg.MissionGoal = MagicMock
sys.modules['aqua_msgs'] = mock_aqua_msgs
sys.modules['aqua_msgs.msg'] = mock_aqua_msgs.msg

# Now import the module under test
from bridge.mission_control import MissionControl


def make_mc():
    """Factory to create a MissionControl instance."""
    return MissionControl()


def test_initial_mode_is_hold():
    mc = make_mc()
    assert mc.current_mode == VesselMode.HOLD


def test_valid_mode_transition_auto():
    mc = make_mc()
    mc.set_mode(VesselMode.AUTO)
    assert mc.current_mode == VesselMode.AUTO


def test_valid_mode_transition_manual():
    mc = make_mc()
    mc.set_mode(VesselMode.AUTO)
    mc.set_mode(VesselMode.MANUAL)
    assert mc.current_mode == VesselMode.MANUAL


def test_valid_mode_transition_rtl():
    mc = make_mc()
    mc.set_mode(VesselMode.MANUAL)
    mc.set_mode(VesselMode.AUTO)
    mc.set_mode(VesselMode.RTL)
    assert mc.current_mode == VesselMode.RTL


def test_low_battery_triggers_rtl():
    mc = make_mc()
    mc.set_mode(VesselMode.AUTO)
    mc.battery_percent = 15.0
    mc.check_battery_state()
    assert mc.current_mode == VesselMode.RTL


def test_critical_battery_triggers_hold():
    mc = make_mc()
    mc.battery_percent = 5.0
    mc.check_battery_state()
    assert mc.current_mode == VesselMode.HOLD


def test_hold_returns_zero_velocity():
    mc = make_mc()
    mc.current_mode = VesselMode.HOLD
    vel = mc.get_target_velocity()
    assert vel == (0.0, 0.0, 0.0)


def test_set_and_check_launch_position():
    mc = make_mc()
    mc.set_launch_position(39.9, 116.4)
    assert mc.launch_position.latitude == 39.9
    assert mc.launch_position.longitude == 116.4
