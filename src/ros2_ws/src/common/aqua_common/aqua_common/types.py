"""Shared type definitions for the vessel control system."""
from dataclasses import dataclass
from enum import IntEnum
import math


class VesselMode(IntEnum):
    """Operating modes for the vessel."""
    MANUAL = 0
    AUTO = 1
    RTL = 2    # Return-to-Launch
    HOLD = 3


@dataclass
class Pose2D:
    """2D pose with position and heading."""
    x: float  # meters (local coordinate)
    y: float  # meters (local coordinate)
    heading: float  # radians, 0=north, CW positive

    def __post_init__(self):
        self.heading = self.heading % (2 * math.pi)


@dataclass
class Velocity2D:
    """2D velocity in body frame."""
    vx: float  # forward m/s
    vy: float  # lateral m/s
    omega: float  # yaw rate rad/s


@dataclass
class Force2D:
    """2D force/torque command in body frame."""
    fx: float  # forward force (-1.0 to 1.0 normalized)
    fy: float  # lateral force (-1.0 to 1.0 normalized)
    mz: float  # yaw moment (-1.0 to 1.0 normalized)


@dataclass
class ThrusterCommand:
    """Command for a single thruster."""
    thruster_id: int  # 1, 2, or 3
    thrust_ratio: float  # -1.0 to 1.0


@dataclass
class Detection:
    """Object detection result."""
    class_name: str
    confidence: float
    bbox_x: int
    bbox_y: int
    bbox_w: int
    bbox_h: int
    distance: float = 0.0  # meters, 0=unknown


@dataclass
class GeoPoint:
    """Geographic coordinate."""
    latitude: float
    longitude: float
    altitude: float = 0.0
