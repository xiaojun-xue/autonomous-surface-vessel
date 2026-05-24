"""Tests for local planner."""
from control.local_planner import LocalPlanner
from control.global_planner import GridMap


def make_test_grid():
    """Create a 20x20 test grid."""
    return GridMap(
        data=[[0]*20 for _ in range(20)],
        resolution=0.5, origin_x=-5.0, origin_y=-5.0,
        width=20, height=20
    )


def test_follow_straight_path():
    grid = make_test_grid()
    planner = LocalPlanner()
    planner.set_global_path([(5, 5), (6, 5), (7, 5), (8, 5), (9, 5)])
    cmd = planner.get_next_cmd_vel((5, 5), grid)
    assert cmd is not None
    vx, vy, omega = cmd
    assert vx > 0, "Should move forward"


def test_avoid_new_obstacle():
    grid = make_test_grid()
    # Add obstacle in path
    grid.data[5][7] = 1
    planner = LocalPlanner()
    planner.set_global_path([(5, 5), (5, 6), (5, 7), (5, 8)])
    cmd = planner.get_next_cmd_vel((5, 5), grid)
    assert cmd is not None
    # Should replan around obstacle


def test_goal_reached():
    grid = make_test_grid()
    planner = LocalPlanner()
    planner.set_global_path([(5, 5)])
    cmd = planner.get_next_cmd_vel((5, 5), grid)
    assert cmd == (0.0, 0.0, 0.0), "Should stop at goal"


def test_no_path_returns_zero_velocity():
    """When completely surrounded, should return zero velocity."""
    grid = make_test_grid()
    # Surround position
    for dx in [-1, 0, 1]:
        for dy in [-1, 0, 1]:
            if dx == 0 and dy == 0:
                continue
            grid.data[10 + dy][10 + dx] = 1
    planner = LocalPlanner()
    planner.set_global_path([(10, 10), (15, 15)])
    cmd = planner.get_next_cmd_vel((10, 10), grid)
    assert cmd == (0.0, 0.0, 0.0), "Should stop when trapped"
