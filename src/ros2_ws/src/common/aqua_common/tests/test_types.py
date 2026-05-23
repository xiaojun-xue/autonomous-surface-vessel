"""Tests for shared type definitions."""
from aqua_common.types import (
    VesselMode, Pose2D, Velocity2D, Force2D,
    ThrusterCommand, Detection, GeoPoint
)
import math


def test_vessel_mode_values():
    assert VesselMode.MANUAL == 0
    assert VesselMode.AUTO == 1
    assert VesselMode.RTL == 2
    assert VesselMode.HOLD == 3


def test_pose2d_heading_normalization_positive():
    p = Pose2D(x=0.0, y=0.0, heading=0.5)
    assert abs(p.heading - 0.5) < 1e-9


def test_pose2d_heading_normalization_negative():
    p = Pose2D(x=0.0, y=0.0, heading=-0.5)
    assert abs(p.heading - (2 * math.pi - 0.5)) < 1e-9


def test_pose2d_heading_normalization_above_2pi():
    p = Pose2D(x=0.0, y=0.0, heading=7.0)
    expected = 7.0 % (2 * math.pi)
    assert abs(p.heading - expected) < 1e-9


def test_velocity2d_creation():
    v = Velocity2D(vx=1.0, vy=0.5, omega=0.1)
    assert v.vx == 1.0
    assert v.vy == 0.5
    assert v.omega == 0.1


def test_force2d_creation():
    f = Force2D(fx=0.5, fy=-0.3, mz=0.1)
    assert f.fx == 0.5
    assert f.fy == -0.3
    assert f.mz == 0.1


def test_thruster_command_creation():
    t = ThrusterCommand(thruster_id=1, thrust_ratio=0.75)
    assert t.thruster_id == 1
    assert t.thrust_ratio == 0.75


def test_detection_defaults():
    d = Detection(class_name="boat", confidence=0.9,
                  bbox_x=10, bbox_y=20, bbox_w=50, bbox_h=30)
    assert d.distance == 0.0


def test_detection_with_distance():
    d = Detection(class_name="buoy", confidence=0.85,
                  bbox_x=100, bbox_y=50, bbox_w=20, bbox_h=25,
                  distance=5.5)
    assert d.distance == 5.5


def test_geopoint_defaults():
    g = GeoPoint(latitude=39.9, longitude=116.4)
    assert g.altitude == 0.0


def test_geopoint_with_altitude():
    g = GeoPoint(latitude=39.9, longitude=116.4, altitude=50.0)
    assert g.altitude == 50.0
