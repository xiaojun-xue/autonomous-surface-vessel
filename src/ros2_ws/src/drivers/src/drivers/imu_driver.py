"""
IMU driver for ICM-20948 (9-axis: accel + gyro + magnetometer).

Reads SPI/I2C data, applies calibration, publishes sensor_msgs/Imu and MagneticField.
In production, reads from /dev/spidev; in simulation, accepts synthetic data.
"""
import math
import rclpy
from rclpy.node import Node
from sensor_msgs.msg import Imu, MagneticField


class ICM20948Driver:
    """Low-level driver interface for ICM-20948."""

    def __init__(self):
        # Calibration offsets (should be loaded from EEPROM/config)
        self.accel_offset = [0.0, 0.0, 0.0]  # mg
        self.gyro_offset = [0.0, 0.0, 0.0]   # dps
        self.mag_offset = [0.0, 0.0, 0.0]    # uT

        # Scale factors
        self.accel_scale = 1.0 / 16384.0  # 16g range -> g per LSB
        self.gyro_scale = 1.0 / 131.0     # 250dps range -> dps per LSB
        self.mag_scale = 0.15             # uT per LSB

    def read_accel(self, raw: list) -> tuple:
        """Convert raw accelerometer readings (3 ints) to m/s^2."""
        ax = (raw[0] - self.accel_offset[0]) * self.accel_scale * 9.81
        ay = (raw[1] - self.accel_offset[1]) * self.accel_scale * 9.81
        az = (raw[2] - self.accel_offset[2]) * self.accel_scale * 9.81
        return (ax, ay, az)

    def read_gyro(self, raw: list) -> tuple:
        """Convert raw gyro readings (3 ints) to rad/s."""
        gx = math.radians((raw[0] - self.gyro_offset[0]) * self.gyro_scale)
        gy = math.radians((raw[1] - self.gyro_offset[1]) * self.gyro_scale)
        gz = math.radians((raw[2] - self.gyro_offset[2]) * self.gyro_scale)
        return (gx, gy, gz)

    def read_mag(self, raw: list) -> tuple:
        """Convert raw magnetometer readings (3 ints) to uT."""
        mx = (raw[0] - self.mag_offset[0]) * self.mag_scale
        my = (raw[1] - self.mag_offset[1]) * self.mag_scale
        mz = (raw[2] - self.mag_offset[2]) * self.mag_scale
        return (mx, my, mz)

    def compute_heading(self, mag_x: float, mag_y: float) -> float:
        """Compute heading from magnetometer (radians, 0=north)."""
        return math.atan2(-mag_y, mag_x) + math.pi


class IMUDriverNode(Node):
    """ROS2 node wrapping IMU driver."""

    def __init__(self):
        super().__init__('imu_driver')
        self.pub_imu = self.create_publisher(Imu, '/imu/data', 10)
        self.pub_mag = self.create_publisher(MagneticField, '/imu/mag', 10)
        self.driver = ICM20948Driver()

    def publish_readings(self, accel_raw: list, gyro_raw: list, mag_raw: list):
        """Publish a complete IMU reading."""
        ax, ay, az = self.driver.read_accel(accel_raw)
        gx, gy, gz = self.driver.read_gyro(gyro_raw)
        mx, my, mz = self.driver.read_mag(mag_raw)

        # IMU message
        imu_msg = Imu()
        imu_msg.header.stamp = self.get_clock().now().to_msg()
        imu_msg.header.frame_id = 'imu_link'
        imu_msg.angular_velocity.x = gx
        imu_msg.angular_velocity.y = gy
        imu_msg.angular_velocity.z = gz
        imu_msg.linear_acceleration.x = ax
        imu_msg.linear_acceleration.y = ay
        imu_msg.linear_acceleration.z = az

        self.pub_imu.publish(imu_msg)

        # Magnetometer message
        mag_msg = MagneticField()
        mag_msg.header.stamp = self.get_clock().now().to_msg()
        mag_msg.header.frame_id = 'imu_link'
        mag_msg.magnetic_field.x = mx * 1e-6  # uT -> Tesla
        mag_msg.magnetic_field.y = my * 1e-6
        mag_msg.magnetic_field.z = mz * 1e-6

        self.pub_mag.publish(mag_msg)
