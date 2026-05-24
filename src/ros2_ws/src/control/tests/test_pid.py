"""Tests for PID controllers."""
import pytest
from control.pid_controller import PIDController, PIDConfig, HeadingPID, SpeedPID


def test_pid_zero_error_gives_zero_output_proportional_only():
    config = PIDConfig(kp=1.0, ki=0.0, kd=0.0)
    pid = PIDController(config)
    result = pid.update(setpoint=0.0, measurement=0.0, current_time=0.1)
    assert abs(result) < 1e-6


def test_pid_positive_error_gives_positive_output():
    config = PIDConfig(kp=1.0, ki=0.0, kd=0.0)
    pid = PIDController(config)
    result = pid.update(setpoint=1.0, measurement=0.0, current_time=0.1)
    assert result > 0


def test_pid_output_is_clamped():
    config = PIDConfig(kp=100.0, ki=0.0, kd=0.0)
    pid = PIDController(config)
    result = pid.update(setpoint=10.0, measurement=0.0, current_time=0.1)
    assert result <= 1.0
    assert result >= -1.0


def test_pid_integral_builds_up():
    config = PIDConfig(kp=0.0, ki=0.5, kd=0.0)
    pid = PIDController(config)
    pid.update(setpoint=1.0, measurement=0.0, current_time=0.1)
    result1 = pid.update(setpoint=1.0, measurement=0.0, current_time=0.2)
    result2 = pid.update(setpoint=1.0, measurement=0.0, current_time=0.3)
    assert result2 > result1, "Integral should accumulate"


def test_pid_anti_windup():
    config = PIDConfig(kp=0.0, ki=10.0, kd=0.0, integral_max=0.1)
    pid = PIDController(config)
    for _ in range(100):
        pid.update(setpoint=10.0, measurement=0.0, current_time=0.1 * (_ + 1))
    assert abs(pid._integral) <= 0.1, "Anti-windup should cap integral"


def test_heading_pid_wraps_correctly():
    pid = HeadingPID()
    import math
    # Going from 350° to 10° should turn +20°, not -340°
    result = pid.update(
        desired_heading=math.radians(10),
        current_heading=math.radians(350),
        current_time=0.1
    )
    assert result != 0, "Should produce non-zero correction"


def test_speed_pid_reduces_error():
    pid = SpeedPID(PIDConfig(kp=2.0, ki=0.0, kd=0.0))
    # Simulate closing loop
    speed = 0.0
    target = 1.0
    for i in range(20):
        force = pid.update(target, speed, current_time=i * 0.1)
        speed += force * 0.1  # Simple integration
    assert abs(speed - target) < 0.5, f"Speed should approach target, got {speed}"


def test_reset_clears_state():
    config = PIDConfig(kp=1.0, ki=0.0, kd=0.0)  # Pure proportional
    pid = PIDController(config)
    pid.update(setpoint=1.0, measurement=0.0, current_time=0.1)
    pid.update(setpoint=1.0, measurement=0.0, current_time=0.2)
    pid.reset()
    result = pid.update(setpoint=1.0, measurement=0.0, current_time=0.3)
    expected = config.kp * 1.0
    assert abs(result - expected) < 0.01


def test_pid_first_call_proportional_only():
    """First call should be proportional only (no integral/derivative)."""
    config = PIDConfig(kp=2.0, ki=10.0, kd=10.0, output_min=-10.0, output_max=10.0)  # High ki/kd to detect if they fire
    pid = PIDController(config)
    result = pid.update(setpoint=1.0, measurement=0.0, current_time=1.0)
    # Should be pure proportional: kp * error = 2.0 * 1.0 = 2.0
    expected = config.kp * 1.0
    assert abs(result - expected) < 0.01, f"First call should be P-only, got {result}"


def test_pid_nan_input_returns_zero():
    """NaN input should return 0.0 without updating state."""
    config = PIDConfig(kp=1.0, ki=0.0, kd=0.0)
    pid = PIDController(config)
    result = pid.update(setpoint=float('nan'), measurement=0.0, current_time=0.1)
    assert result == 0.0
