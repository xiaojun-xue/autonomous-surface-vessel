"""
Combined sensor driver for VL53L1X ToF sensors and JSN-SR04T ultrasonic sensors.

Publishes Range messages and LaserScan for obstacle detection.
In production, reads from I2C/GPIO via STM32 co-processor over UART.
In simulation, accepts synthetic data.
"""
import rclpy
from rclpy.node import Node
from sensor_msgs.msg import Range, LaserScan
from std_msgs.msg import Float32


class SensorDriverNode(Node):
    """ROS2 node combining ToF and ultrasonic readings."""

    def __init__(self):
        super().__init__('sensor_driver')

        # Publishers for individual ranges
        self.tof_pubs = [
            self.create_publisher(Range, f'/tof/front', 10),
            self.create_publisher(Range, f'/tof/left', 10),
            self.create_publisher(Range, f'/tof/right', 10),
        ]

        self.ultrasonic_pubs = [
            self.create_publisher(Range, f'/ultrasonic/front', 10),
            self.create_publisher(Range, f'/ultrasonic/back', 10),
            self.create_publisher(Range, f'/ultrasonic/left', 10),
            self.create_publisher(Range, f'/ultrasonic/right', 10),
        ]

        # Combined laser scan for occupancy grid
        self.laser_pub = self.create_publisher(LaserScan, '/scan', 10)

        self.declare_parameter('tof_max_range', 4.0)
        self.declare_parameter('ultrasonic_max_range', 5.0)

    def publish_tof_reading(self, index: int, distance: float):
        """Publish a single ToF reading."""
        msg = Range()
        msg.header.stamp = self.get_clock().now().to_msg()
        msg.header.frame_id = f'tof_{index}'
        msg.radiation_type = Range.INFRARED
        msg.field_of_view = 0.04  # ~2.5 degrees
        msg.min_range = 0.04
        msg.max_range = self.get_parameter('tof_max_range').value
        msg.range = distance if 0.04 <= distance <= msg.max_range else float('inf')

        self.tof_pubs[index].publish(msg)

    def publish_ultrasonic_reading(self, index: int, distance: float):
        """Publish a single ultrasonic reading."""
        msg = Range()
        msg.header.stamp = self.get_clock().now().to_msg()
        msg.header.frame_id = f'ultrasonic_{index}'
        msg.radiation_type = Range.ULTRASOUND
        msg.field_of_view = 0.52  # ~30 degrees
        msg.min_range = 0.3
        msg.max_range = self.get_parameter('ultrasonic_max_range').value
        msg.range = distance if 0.3 <= distance <= msg.max_range else float('inf')

        self.ultrasonic_pubs[index].publish(msg)

    def publish_combined_scan(self, angles: list, ranges: list):
        """Publish all readings as a single LaserScan."""
        msg = LaserScan()
        msg.header.stamp = self.get_clock().now().to_msg()
        msg.header.frame_id = 'base_link'
        msg.angle_min = min(angles) if angles else -3.14
        msg.angle_max = max(angles) if angles else 3.14
        msg.angle_increment = 0.2  # ~11 degrees between sensors
        msg.time_increment = 0.0
        msg.scan_time = 0.1
        msg.range_min = 0.04
        msg.range_max = 5.0
        msg.ranges = ranges

        self.laser_pub.publish(msg)
