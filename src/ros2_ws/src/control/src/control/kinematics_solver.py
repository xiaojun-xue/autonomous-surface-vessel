"""
Kinematics solver for three-thruster omnidirectional vessel.

Converts desired body-frame forces into individual thruster commands
using the thrust allocation matrix for a triangular thruster layout.

Thruster configuration:
  T1 (front, centered) — thrust axis aligned with boat longitudinal
  T2 (rear-left) — mounted at +30° from centerline
  T3 (rear-right) — mounted at -30° from centerline
"""
import numpy as np
from dataclasses import dataclass
import math


# Physical parameters
THRUSTER_ANGLE_DEG = 30.0
THRUSTER_ANGLE_RAD = math.radians(THRUSTER_ANGLE_DEG)
COS_THETA = math.cos(THRUSTER_ANGLE_RAD)  # ~0.866
SIN_THETA = math.sin(THRUSTER_ANGLE_RAD)  # ~0.5

# Thruster positions relative to center of mass (meters)
T1_X = 0.20   # T1 is 20cm forward of CoM
T2_X = -0.15  # T2 is 15cm aft of CoM
T3_X = -0.15  # T3 is 15cm aft of CoM
T2_Y = -0.10  # T2 is 10cm left of centerline
T3_Y = 0.10   # T3 is 10cm right of centerline


@dataclass
class ThrusterOutput:
    """Resolved thruster commands."""
    t1: float  # -1.0 to 1.0
    t2: float  # -1.0 to 1.0
    t3: float  # -1.0 to 1.0


def solve_thrust_allocation(fx: float, fy: float, mz: float) -> ThrusterOutput:
    """
    Convert desired body-frame forces into thruster commands.

    Args:
        fx: Forward force (-1.0 to 1.0 normalized)
        fy: Lateral force (-1.0 to 1.0 normalized)
        mz: Yaw moment (-1.0 to 1.0 normalized)

    Returns:
        ThrusterOutput with resolved commands for T1, T2, T3

    The thrust allocation equation:
        [Fx]   [  1    cosθ    cosθ  ] [T1]
        [Fy] = [  0    sinθ   -sinθ  ] [T2]
        [Mz]   [  0    m2      m3    ] [T3]

    where m2, m3 are z-components of (r x dir) for each thruster.
    We solve using the pseudo-inverse of the allocation matrix.
    """
    # T1 thrust axis is along x-axis (forward): dir = (1, 0)
    # T2 thrust axis points forward-left at +30°: dir = (cos30, sin30)
    # T3 thrust axis points forward-right at -30°: dir = (cos30, -sin30)

    # Yaw moment coefficients: Mz = r x dir = pos_x * dir_y - pos_y * dir_x
    # T1 at (T1_X, 0), dir=(1,0) -> Mz = T1_X*0 - 0*1 = 0
    # T2 at (T2_X, T2_Y), dir=(cos, sin) -> Mz = T2_X*sin - T2_Y*cos
    # T3 at (T3_X, T3_Y), dir=(cos,-sin) -> Mz = T3_X*(-sin) - T3_Y*cos
    m2 = T2_X * SIN_THETA - T2_Y * COS_THETA
    m3 = T3_X * (-SIN_THETA) - T3_Y * COS_THETA

    A = np.array([
        [1.0,  COS_THETA,  COS_THETA],  # Fx components
        [0.0,  SIN_THETA, -SIN_THETA],  # Fy components
        [0.0,  m2,          m3       ],  # Mz components (r x dir)
    ])

    # Solve using pseudo-inverse (with saturation handling)
    F = np.array([fx, fy, mz])
    T = np.linalg.lstsq(A, F, rcond=None)[0]

    # Saturate to [-1.0, 1.0] range
    t1 = np.clip(T[0], -1.0, 1.0)
    t2 = np.clip(T[1], -1.0, 1.0)
    t3 = np.clip(T[2], -1.0, 1.0)

    return ThrusterOutput(t1=float(t1), t2=float(t2), t3=float(t3))


def motion_modes():
    """
    Pre-computed thrust ratios for common motion patterns.

    Returns dict of mode_name -> (t1, t2, t3)
    """
    return {
        'forward':      (1.0, 0.5, 0.5),
        'reverse':      (-1.0, -0.5, -0.5),
        'strafe_left':  (0.0, 0.0, 1.0),
        'strafe_right': (0.0, 1.0, 0.0),
        'rotate_left':  (0.5, 0.0, -0.5),
        'rotate_right': (-0.5, 0.5, 0.0),
        'stop':         (0.0, 0.0, 0.0),
    }
