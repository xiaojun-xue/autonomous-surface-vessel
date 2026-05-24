"""
GPS driver parsing NMEA sentences over UART/serial.

Supports GGA (position) and VTG (velocity) sentences.
Publishes NavSatFix and TwistWithCovarianceStamped messages.
"""
import rclpy
from rclpy.node import Node
from sensor_msgs.msg import NavSatFix, NavSatStatus
from geometry_msgs.msg import TwistWithCovarianceStamped
import re


class NMEAParser:
    """Parse NMEA 0183 sentences."""

    @staticmethod
    def parse_gga(sentence: str) -> dict | None:
        """
        Parse $GPGGA sentence.

        Returns dict with: latitude, longitude, altitude, num_sats, hdop, fix_quality
        """
        parts = sentence.split(',')
        if len(parts) < 15 or parts[0] not in ('$GPGGA', '$GNGGA'):
            return None

        try:
            fix_quality = int(parts[6])
            if fix_quality == 0:
                return None  # No fix

            lat_raw = parts[2]
            lat_dir = parts[3]
            lon_raw = parts[4]
            lon_dir = parts[5]

            latitude = NMEAParser._convert_coord(lat_raw, lat_dir)
            longitude = NMEAParser._convert_coord(lon_raw, lon_dir)
            altitude = float(parts[9]) if parts[9] else 0.0
            num_sats = int(parts[7]) if parts[7] else 0
            hdop = float(parts[8]) if parts[8] else 99.9

            return {
                'latitude': latitude,
                'longitude': longitude,
                'altitude': altitude,
                'num_sats': num_sats,
                'hdop': hdop,
                'fix_quality': fix_quality,
            }
        except (ValueError, IndexError):
            return None

    @staticmethod
    def parse_vtg(sentence: str) -> dict | None:
        """Parse $GPVTG for speed over ground (knots)."""
        parts = sentence.split(',')
        if len(parts) < 9 or parts[0] not in ('$GPVTG', '$GNVTG'):
            return None

        try:
            speed_knots = float(parts[5]) if parts[5] else 0.0
            speed_ms = speed_knots * 0.514444  # knots to m/s
            course_deg = float(parts[1]) if parts[1] else 0.0

            return {
                'speed_over_ground': speed_ms,
                'course': course_deg,
            }
        except (ValueError, IndexError):
            return None

    @staticmethod
    def _convert_coord(raw: str, direction: str) -> float:
        """Convert NMEA coordinate (DDMM.MMMM / DDDMM.MMMM) to decimal degrees."""
        if not raw:
            return 0.0
        # Latitude: DDMM.MMMM (2-digit degrees), Longitude: DDDMM.MMMM (3-digit degrees)
        # Use direction to determine format since leading zeros make length ambiguous
        if direction in ('N', 'S'):
            deg = int(raw[:2])
            minutes = float(raw[2:])
        else:
            deg = int(raw[:3])
            minutes = float(raw[3:])

        decimal = deg + minutes / 60.0
        if direction in ('S', 'W'):
            decimal = -decimal
        return decimal


class GPSDriverNode(Node):
    """ROS2 node wrapping GPS driver."""

    def __init__(self):
        super().__init__('gps_driver')
        self.pub_fix = self.create_publisher(NavSatFix, '/gps/fix', 10)
        self.pub_vel = self.create_publisher(TwistWithCovarianceStamped, '/gps/vel', 10)
        self.parser = NMEAParser()

        self.declare_parameter('port', '/dev/ttyAMA1')
        self.declare_parameter('baudrate', 9600)

    def process_sentence(self, sentence: str):
        """Process a single NMEA sentence (called by serial read loop)."""
        sentence = sentence.strip()
        if sentence.startswith('$') and ('GGA' in sentence or 'GN' in sentence):
            data = self.parser.parse_gga(sentence)
            if data:
                self._publish_fix(data)
        elif 'VTG' in sentence:
            data = self.parser.parse_vtg(sentence)
            if data:
                self._publish_vel(data)

    def _publish_fix(self, data: dict):
        msg = NavSatFix()
        msg.header.stamp = self.get_clock().now().to_msg()
        msg.header.frame_id = 'gps'
        msg.latitude = data['latitude']
        msg.longitude = data['longitude']
        msg.altitude = data['altitude']

        status = NavSatStatus()
        status.status = 0 if data['fix_quality'] >= 1 else -1
        status.service = 1  # GPS
        msg.status = status
        msg.position_covariance_type = NavSatFix.COVARIANCE_TYPE_APPROXIMATED
        msg.position_covariance = [data['hdop']**2, 0, 0,
                                    0, data['hdop']**2, 0,
                                    0, 0, data['hdop']**2]

        self.pub_fix.publish(msg)

    def _publish_vel(self, data: dict):
        msg = TwistWithCovarianceStamped()
        msg.header.stamp = self.get_clock().now().to_msg()
        msg.header.frame_id = 'gps'
        msg.twist.twist.linear.x = data['speed_over_ground']
        self.pub_vel.publish(msg)
