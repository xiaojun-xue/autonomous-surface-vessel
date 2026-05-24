"""Tests for motor bridge packet building."""
from unittest.mock import MagicMock
import struct
import sys

# Create a mock Node class that can be inherited (before importing motor_bridge)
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

    def create_subscription(self, msg_type, topic, callback, queue_size):
        return MagicMock()


# Mock the rclpy modules before importing motor_bridge
mock_rclpy = MagicMock()
mock_rclpy_node = MagicMock()
mock_rclpy_node.Node = MockNode
mock_rclpy.Node = MockNode

sys.modules['rclpy'] = mock_rclpy
sys.modules['rclpy.node'] = mock_rclpy_node

# Mock aqua_msgs.msg with local dataclasses
class MotorCmd:
    """Mock MotorCmd matching ROS2 message structure."""
    def __init__(self, thruster_id=0, thrust_ratio=0.0):
        self.thruster_id = thruster_id
        self.thrust_ratio = thrust_ratio


class MotorCmdArray:
    """Mock MotorCmdArray matching ROS2 message structure."""
    def __init__(self):
        self.commands = []
        self.emergency_stop = False


mock_aqua_msgs = MagicMock()
mock_aqua_msgs.msg.MotorCmd = MotorCmd
mock_aqua_msgs.msg.MotorCmdArray = MotorCmdArray
sys.modules['aqua_msgs'] = mock_aqua_msgs
sys.modules['aqua_msgs.msg'] = mock_aqua_msgs.msg

# Now import the module under test
from bridge.motor_bridge import MotorBridge, SYNC_BYTE


def make_bridge():
    """Factory to create a MotorBridge with reset state."""
    bridge = MotorBridge()
    bridge.sequence = 0
    return bridge


def test_packet_sync_bytes():
    bridge = make_bridge()
    msg = MotorCmdArray()
    msg.commands = [
        MotorCmd(thruster_id=1, thrust_ratio=0.5),
        MotorCmd(thruster_id=2, thrust_ratio=0.3),
        MotorCmd(thruster_id=3, thrust_ratio=0.1),
    ]
    packet = bridge.build_packet(msg)
    assert packet[0] == SYNC_BYTE
    assert packet[1] == SYNC_BYTE


def test_packet_emergency_flag():
    bridge = make_bridge()
    msg = MotorCmdArray()
    msg.emergency_stop = True
    packet = bridge.build_packet(msg)
    assert packet[4] == 1, "Emergency stop byte should be 1"


def test_packet_normal_flag():
    bridge = make_bridge()
    msg = MotorCmdArray()
    msg.emergency_stop = False
    packet = bridge.build_packet(msg)
    assert packet[4] == 0, "Normal operation byte should be 0"


def test_packet_thrust_scaling():
    """Full forward (1.0) should scale to 127."""
    bridge = make_bridge()
    msg = MotorCmdArray()
    msg.commands = [
        MotorCmd(thruster_id=1, thrust_ratio=1.0),
        MotorCmd(thruster_id=2, thrust_ratio=0.0),
        MotorCmd(thruster_id=3, thrust_ratio=-1.0),
    ]
    packet = bridge.build_packet(msg)
    assert packet[5] == 127, "Full forward should be 127"
    assert packet[6] == 0, "Neutral should be 0"
    assert packet[7] == 129, "Full reverse (-1.0 * 127 = -127, unsigned = 129)"


def test_packet_crc_present():
    bridge = make_bridge()
    msg = MotorCmdArray()
    msg.commands = [MotorCmd(thruster_id=1, thrust_ratio=0.5)]
    packet = bridge.build_packet(msg)
    crc_byte = packet[-1]
    # Verify CRC is computed correctly
    expected_crc = 0
    for b in packet[:-1]:
        expected_crc ^= b
    assert crc_byte == expected_crc, "CRC should match XOR of all preceding bytes"


def test_packet_sequence_increments():
    bridge = make_bridge()
    msg = MotorCmdArray()
    msg.commands = [MotorCmd(thruster_id=1, thrust_ratio=0.0)]
    p1 = bridge.build_packet(msg)
    bridge.sequence += 1
    p2 = bridge.build_packet(msg)
    # Sequence is bytes 2-3 (big-endian)
    s1 = struct.unpack('>H', p1[2:4])[0]
    s2 = struct.unpack('>H', p2[2:4])[0]
    assert s2 > s1, "Sequence number should increment"
