"""Tests for kinematics solver."""
from control.kinematics_solver import solve_thrust_allocation, ThrusterOutput, motion_modes


def test_forward_motion():
    """Forward thrust should activate T1 primarily with supporting T2+T3."""
    result = solve_thrust_allocation(fx=1.0, fy=0.0, mz=0.0)
    assert result.t1 > 0, f"T1 should push forward, got {result.t1}"
    assert -1.0 <= result.t1 <= 1.0
    assert -1.0 <= result.t2 <= 1.0
    assert -1.0 <= result.t3 <= 1.0


def test_strafe_left():
    """Strafe left should favor T3."""
    result = solve_thrust_allocation(fx=0.0, fy=-1.0, mz=0.0)
    assert result.t3 > result.t2, "T3 should work harder for left strafe"


def test_rotate_clockwise():
    """Clockwise rotation should create opposing thrust pair."""
    result = solve_thrust_allocation(fx=0.0, fy=0.0, mz=-0.2)
    # Should have differential between T2 and T3 (opposite signs for pure yaw)
    assert result.t2 * result.t3 < 0, "Rotation requires opposing thrust directions"
    assert abs(result.t2 - result.t3) > 0.001, "Rotation requires differential"


def test_all_zero():
    """Zero input should give zero output."""
    result = solve_thrust_allocation(fx=0.0, fy=0.0, mz=0.0)
    assert abs(result.t1) < 0.01
    assert abs(result.t2) < 0.01
    assert abs(result.t3) < 0.01


def test_saturation():
    """Output must be clamped to [-1.0, 1.0]."""
    result = solve_thrust_allocation(fx=5.0, fy=5.0, mz=5.0)
    assert result.t1 <= 1.0
    assert result.t2 <= 1.0
    assert result.t3 <= 1.0
    assert result.t1 >= -1.0
    assert result.t2 >= -1.0
    assert result.t3 >= -1.0


def test_motion_modes_exist():
    """All predefined motion modes should have valid values."""
    modes = motion_modes()
    for name, (t1, t2, t3) in modes.items():
        assert -1.0 <= t1 <= 1.0, f"Mode {name}: T1={t1} out of range"
        assert -1.0 <= t2 <= 1.0, f"Mode {name}: T2={t2} out of range"
        assert -1.0 <= t3 <= 1.0, f"Mode {name}: T3={t3} out of range"


def test_symmetry_strafe():
    """Left and right strafe should be symmetric."""
    left = solve_thrust_allocation(fx=0.0, fy=-1.0, mz=0.0)
    right = solve_thrust_allocation(fx=0.0, fy=1.0, mz=0.0)
    assert abs(left.t1 - right.t1) < 0.01
    assert abs(left.t2 - right.t3) < 0.01
    assert abs(left.t3 - right.t2) < 0.01
