"""Tests for EKF localization."""
from perception.ekf_localization import EKFLocalization
import math


def test_ekf_initial_state_is_zero():
    ekf = EKFLocalization()
    pose = ekf.get_pose()
    assert pose['x'] == 0.0
    assert pose['y'] == 0.0
    assert pose['heading'] == 0.0


def test_ekf_predict_moves_state():
    ekf = EKFLocalization(dt=1.0)
    ekf.predict(accel_x=1.0, accel_y=0.0, gyro_z=0.0)
    pose = ekf.get_pose()
    assert pose['x'] > 0, "Should move forward with positive acceleration"
    assert pose['vx'] > 0, "Velocity should increase"


def test_ekf_predict_rotation():
    ekf = EKFLocalization(dt=1.0)
    ekf.predict(accel_x=0.0, accel_y=0.0, gyro_z=math.pi/2)
    pose = ekf.get_pose()
    assert abs(pose['heading'] - math.pi/2) < 0.01


def test_ekf_gps_correction():
    ekf = EKFLocalization()
    # Start at origin
    # Apply GPS reading 10m east, 10m north
    ekf.correct_gps(gps_lat=10/111320, gps_lon=10/(111320*math.cos(0)),
                    ref_lat=0.0, ref_lon=0.0)
    pose = ekf.get_pose()
    assert abs(pose['x'] - 10) < 2.0, "Should converge toward GPS position"
    assert abs(pose['y'] - 10) < 2.0


def test_ekf_multiple_gps_updates_converge():
    ekf = EKFLocalization()
    # Start at wrong initial state (simulated drift)
    ekf.x[0] = -50.0
    ekf.x[1] = -50.0

    # Apply consistent GPS corrections
    for _ in range(10):
        ekf.predict(0.0, 0.0, 0.0)
        ekf.correct_gps(0.0, 0.0, 0.0, 0.0)

    pose = ekf.get_pose()
    assert abs(pose['x']) < 20.0, "Should drift back toward GPS reading"
    assert abs(pose['y']) < 20.0


def test_ekf_heading_normalization():
    ekf = EKFLocalization(dt=10.0)
    # Rotate many times to test wrap-around
    ekf.predict(0.0, 0.0, 1.0)  # 1 rad/s for 10 seconds
    pose = ekf.get_pose()
    assert -math.pi <= pose['heading'] <= math.pi


def test_ekf_uncertainty_grows_with_prediction():
    ekf = EKFLocalization()
    initial_unc = ekf.get_position_uncertainty()
    ekf.predict(0.0, 0.0, 0.0, dt=1.0)
    later_unc = ekf.get_position_uncertainty()
    assert later_unc > initial_unc, "Uncertainty should grow during prediction"


def test_ekf_uncertainty_shrinks_with_gps():
    ekf = EKFLocalization()
    # First build up uncertainty
    for _ in range(5):
        ekf.predict(0.0, 0.0, 0.0, dt=1.0)
    before_unc = ekf.get_position_uncertainty()

    # Then correct with GPS
    ekf.correct_gps(0.0, 0.0, 0.0, 0.0)
    after_unc = ekf.get_position_uncertainty()
    assert after_unc < before_unc, "Uncertainty should shrink after GPS correction"
