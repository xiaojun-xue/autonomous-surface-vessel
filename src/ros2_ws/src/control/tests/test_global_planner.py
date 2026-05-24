"""Tests for A* global planner."""
from control.global_planner import astar, GridMap, heuristic
import math


def make_empty_grid(width, height):
    """Create an empty (all-free) grid."""
    return GridMap(
        data=[[0]*width for _ in range(height)],
        resolution=1.0, origin_x=0.0, origin_y=0.0,
        width=width, height=height
    )


def test_astar_straight_line():
    grid = make_empty_grid(10, 10)
    path = astar(grid, (0, 0), (5, 0))
    assert path is not None
    assert path[0] == (0, 0)
    assert path[-1] == (5, 0)


def test_astar_diagonal():
    grid = make_empty_grid(10, 10)
    path = astar(grid, (0, 0), (5, 5))
    assert path is not None
    assert len(path) <= 8  # Diagonal should be short


def test_astar_unreachable():
    grid = make_empty_grid(5, 5)
    # Block entire middle column
    for y in range(5):
        grid.data[y][2] = 1
    path = astar(grid, (0, 0), (4, 0))
    assert path is None


def test_astar_go_around_obstacle():
    grid = make_empty_grid(10, 10)
    # Small wall in center
    grid.data[5][5] = 1
    grid.data[5][4] = 1
    grid.data[5][6] = 1
    path = astar(grid, (0, 5), (9, 5))
    assert path is not None, "Should find path around obstacle"


def test_astar_start_blocked():
    grid = make_empty_grid(5, 5)
    grid.data[0][0] = 1
    path = astar(grid, (0, 0), (4, 4))
    assert path is None


def test_astar_goal_blocked():
    grid = make_empty_grid(5, 5)
    grid.data[4][4] = 1
    path = astar(grid, (0, 0), (4, 4))
    assert path is None


def test_heuristic_admissible():
    """Heuristic should never overestimate."""
    # Straight line
    assert heuristic(0, 0, 3, 0) == 3.0
    # Diagonal
    h = heuristic(0, 0, 3, 3)
    assert abs(h - 3 * math.sqrt(2)) < 1e-9
    # Mixed
    h = heuristic(0, 0, 3, 2)
    expected = 3 + (math.sqrt(2) - 1) * 2
    assert abs(h - expected) < 1e-9


def test_empty_path_single_cell():
    """Start == goal should return single-cell path."""
    grid = make_empty_grid(5, 5)
    path = astar(grid, (2, 2), (2, 2))
    assert path is not None
    assert len(path) == 1
    assert path[0] == (2, 2)
