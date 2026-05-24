"""
Local planner for dynamic obstacle avoidance.

Follows the global path but replans locally when obstacles appear.
Uses simplified D* Lite concept: when new obstacles block the current path,
re-run A* from current position to goal avoiding new obstacles.
"""
from typing import List, Tuple, Optional
from control.global_planner import astar, GridMap


class LocalPlanner:
    """
    Follows a global path while avoiding dynamic obstacles.

    When the path ahead is blocked, triggers a local re-plan from
    the current position to the next reachable global waypoint.
    """

    def __init__(self, replan_threshold_cells: int = 3):
        self.replan_threshold = replan_threshold_cells
        self._current_path: Optional[List[Tuple[int, int]]] = None
        self._waypoint_index = 0

    def set_global_path(self, path: List[Tuple[int, int]]):
        """Set the global path to follow."""
        self._current_path = path
        self._waypoint_index = 0

    def get_next_cmd_vel(self, current_pos: Tuple[int, int],
                         grid: GridMap) -> Optional[Tuple[float, float, float]]:
        """
        Get next velocity command.

        Args:
            current_pos: (gx, gy) current grid position
            grid: Current occupancy grid (may include new obstacles)

        Returns:
            (vx, vy, omega) velocity command in m/s, or None if stopped
        """
        if self._current_path is None or len(self._current_path) == 0:
            return None

        # Find nearest unvisited waypoint
        target = self._find_next_waypoint(current_pos, grid)
        if target is None:
            # Goal reached
            return (0.0, 0.0, 0.0)

        # Check if path to target is clear
        if self._is_path_clear(current_pos, target, grid):
            return self._compute_velocity(current_pos, target)
        else:
            # Obstacle detected, need to replan
            return self._replan(current_pos, target, grid)

    def _find_next_waypoint(self, current_pos: Tuple[int, int],
                            grid: GridMap) -> Optional[Tuple[int, int]]:
        """Find the furthest visible waypoint on global path."""
        if self._current_path is None:
            return None

        # Search backwards from end of path to find furthest visible waypoint
        for i in range(len(self._current_path) - 1, -1, -1):
            wp = self._current_path[i]
            if self._is_path_clear(current_pos, wp, grid):
                self._waypoint_index = i
                return wp

        # Can't see any waypoint, try nearby cells
        for offset in [(1,0), (-1,0), (0,1), (0,-1)]:
            gx = current_pos[0] + offset[0]
            gy = current_pos[1] + offset[1]
            if grid.is_free(gx, gy):
                return (gx, gy)

        return None

    def _is_path_clear(self, start: Tuple[int, int],
                       end: Tuple[int, int],
                       grid: GridMap) -> bool:
        """Bresenham line check for obstacles."""
        x0, y0 = start
        x1, y1 = end
        dx = abs(x1 - x0)
        dy = abs(y1 - y0)
        sx = 1 if x0 < x1 else -1
        sy = 1 if y0 < y1 else -1
        err = dx - dy

        steps = max(dx, dy) + 1
        for _ in range(steps):
            if not grid.is_free(x0, y0):
                return False
            if x0 == x1 and y0 == y1:
                break
            e2 = 2 * err
            if e2 > -dy:
                err -= dy
                x0 += sx
            if e2 < dx:
                err += dx
                y0 += sy

        return True

    def _compute_velocity(self, current: Tuple[int, int],
                          target: Tuple[int, int]) -> Tuple[float, float, float]:
        """Compute velocity toward target."""
        dx = target[0] - current[0]
        dy = target[1] - current[1]
        dist = max((dx**2 + dy**2) ** 0.5, 0.01)

        max_speed = 1.0  # m/s
        vx = (dx / dist) * max_speed
        vy = (dy / dist) * max_speed
        omega = 0.0  # Heading PID will handle orientation

        return (vx, vy, omega)

    def _replan(self, current: Tuple[int, int],
                goal: Tuple[int, int],
                grid: GridMap) -> Optional[Tuple[float, float, float]]:
        """Replan from current position to goal."""
        new_path = astar(grid, current, goal)
        if new_path and len(new_path) > 1:
            self._current_path = new_path
            self._waypoint_index = 0
            next_wp = new_path[min(2, len(new_path)-1)]
            return self._compute_velocity(current, next_wp)
        else:
            # Cannot find path, stop
            return (0.0, 0.0, 0.0)
