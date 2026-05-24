"""
Motor bridge: converts ROS MotorCmdArray to UART protocol for STM32.

Subscribes to /motor/cmds, sends binary packets to STM32F103 over UART.
Protocol: [SYNC(2)] [SEQ(2)] [EMG(1)] [T1(1)] [T2(1)] [T3(1)] [CRC(1)]
Each thrust ratio is scaled to int8: -128 to 127.
"""
import struct
import rclpy
from rclpy.node import Node
from aqua_msgs.msg import MotorCmdArray


SYNC_BYTE = 0xAA
PROTOCOL_VERSION = 1
HEARTBEAT_TIMEOUT_S = 3.0


class MotorBridge(Node):
    """Bridges ROS motor commands to UART protocol for STM32."""

    def __init__(self):
        super().__init__('motor_bridge')
        self.sub = self.create_subscription(
            MotorCmdArray, '/motor/cmds', self.motor_callback, 10)

        self.declare_parameter('uart_port', '/dev/ttyAMA2')
        self.declare_parameter('uart_baudrate', 115200)

        self.serial_port = None  # TODO: open on startup
        self.sequence = 0

    def motor_callback(self, msg: MotorCmdArray):
        """Send motor command packet to STM32."""
        packet = self.build_packet(msg)
        self.send_packet(packet)
        self.sequence += 1

    def build_packet(self, msg: MotorCmdArray) -> bytes:
        """Build binary protocol packet."""
        # Sync bytes
        sync = bytes([SYNC_BYTE, SYNC_BYTE])

        # Sequence number (big-endian uint16)
        seq = struct.pack('>H', self.sequence)

        # Emergency stop flag
        emg = bytes([1 if msg.emergency_stop else 0])

        # Thrust values scaled to int8 [-128, 127]
        t1 = int(msg.commands[0].thrust_ratio * 127) if len(msg.commands) > 0 else 0
        t2 = int(msg.commands[1].thrust_ratio * 127) if len(msg.commands) > 1 else 0
        t3 = int(msg.commands[2].thrust_ratio * 127) if len(msg.commands) > 2 else 0

        # Clamp to int8 range and convert to unsigned bytes
        def to_byte(val):
            return max(-128, min(127, val)) & 0xFF

        thrusts = bytes([to_byte(t1), to_byte(t2), to_byte(t3)])

        # CRC (simple XOR checksum)
        payload = sync + seq + emg + thrusts
        crc = 0
        for b in payload:
            crc ^= b
        crc_byte = bytes([crc])

        return payload + crc_byte

    def send_packet(self, packet: bytes):
        """Write packet to UART."""
        # TODO: self.serial_port.write(packet)
        self.get_logger().debug(f'Sent packet: {packet.hex()}')


def main(args=None):
    rclpy.init(args=args)
    node = MotorBridge()
    try:
        rclpy.spin(node)
    except KeyboardInterrupt:
        pass
    finally:
        node.destroy_node()
        rclpy.shutdown()
