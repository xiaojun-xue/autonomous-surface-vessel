"""Tests for IMU driver."""
from drivers.imu_driver import ICM20948Driver
import math


def test_accel_conversion():
    driver = ICM20948Driver()
    # 16384 = 1g at 16g range
    result = driver.read_accel([16384, 0, 0])
    assert abs(result[0] - 9.81) < 0.01
    assert abs(result[1]) < 0.01
    assert abs(result[2]) < 0.01


def test_accel_with_offset():
    driver = ICM20948Driver()
    driver.accel_offset = [100, 0, 0]
    result = driver.read_accel([16484, 0, 0])
    assert abs(result[0] - 9.81) < 0.01, "Offset should be compensated"


def test_gyro_conversion():
    driver = ICM20948Driver()
    # 131 = 1 dps at 250dps range
    result = driver.read_gyro([131, 0, 0])
    assert abs(result[0] - math.radians(1.0)) < 0.01


def test_mag_conversion():
    driver = ICM20948Driver()
    result = driver.read_mag([100, 0, 0])
    assert abs(result[0] - 15.0) < 0.1  # 100 * 0.15 uT


def test_heading_computation():
    driver = ICM20948Driver()
    # North: mag_y = 0, mag_x > 0
    heading = driver.compute_heading(100.0, 0.0)
    assert abs(heading - math.pi) < 0.01 or abs(heading) < 0.01

    # East: mag_x = 0, mag_y > 0
    heading = driver.compute_heading(0.0, 100.0)
    # atan2(-100, 0) + pi = -pi/2 + pi = pi/2
    assert abs(heading - math.pi/2) < 0.01


def test_accel_zero_is_zero():
    driver = ICM20948Driver()
    result = driver.read_accel([0, 0, 0])
    assert abs(result[0]) < 0.01
    assert abs(result[1]) < 0.01
    assert abs(result[2]) < 0.01
