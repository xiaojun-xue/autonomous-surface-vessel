"""Tests for math utilities."""
from aqua_common.math import normalize_angle, angle_diff, haversine_distance, bearing_to
import math


def test_normalize_angle_zero():
    assert normalize_angle(0.0) == 0.0


def test_normalize_angle_pi():
    result = normalize_angle(math.pi)
    assert abs(result - math.pi) < 1e-9


def test_normalize_angle_above_pi():
    result = normalize_angle(4.0)
    expected = 4.0 - 2 * math.pi
    assert abs(result - expected) < 1e-9


def test_normalize_angle_negative():
    result = normalize_angle(-4.0)
    expected = -4.0 + 2 * math.pi
    assert abs(result - expected) < 1e-9


def test_angle_diff_same_direction():
    result = angle_diff(0.0, 0.0)
    assert abs(result) < 1e-9


def test_angle_diff_quarter_turn():
    result = angle_diff(math.pi / 2, 0.0)
    assert abs(result - math.pi / 2) < 1e-9


def test_angle_diff_shortest_path():
    # Should go the short way (clockwise)
    result = angle_diff(-math.pi + 0.1, math.pi - 0.1)
    assert abs(result - 0.2) < 1e-9


def test_haversine_same_point():
    dist = haversine_distance(40.0, 116.0, 40.0, 116.0)
    assert dist < 1.0


def test_haversine_known_distance():
    # Beijing to Shanghai approximately 1068 km
    dist = haversine_distance(39.9, 116.4, 31.2, 121.5)
    assert 1000000 < dist < 1150000  # Allow ~5% tolerance


def test_bearing_north():
    bearing = bearing_to(0.0, 0.0, 1.0, 0.0)
    assert abs(bearing - 0.0) < 0.01


def test_bearing_east():
    bearing = bearing_to(0.0, 0.0, 0.0, 1.0)
    assert abs(bearing - math.pi / 2) < 0.01


def test_bearing_south():
    bearing = bearing_to(1.0, 0.0, 0.0, 0.0)
    assert abs(bearing - math.pi) < 0.01


def test_bearing_west():
    bearing = bearing_to(0.0, 0.0, 0.0, -1.0)
    assert abs(bearing - (-math.pi / 2)) < 0.01


def test_bearing_same_point_returns_nan():
    bearing = bearing_to(40.0, 116.0, 40.0, 116.0)
    assert math.isnan(bearing), "Same point should return NaN"
