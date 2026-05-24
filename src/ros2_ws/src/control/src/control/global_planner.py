"""
A* pathfinding on a 2D grid for global route planning.

The obstacle map is a binary grid where 1=obstacle, 0=free.
Planned path is a list of (x, y) waypoints in grid coordinates.
"""
import heapq
import math
from dataclasses import dataclass
from typing import List, Tuple, Optional


@dataclass
class GridMap:
    """2D occupancy grid."""
    data: list  # 2D array: data[y][x] = 0 or 1
    resolution: float  # meters per cell
    origin_x: float  # meters (bottom-left corner)
    origin_y: float  # meters
    width: int  # cells
    height: int  # cells

    def is_free(self, gx: int, gy: int) -> bool:
        """Check if grid cell is free."""
        if gx < 0 or gx >= self.width or gy < 0 or gy >= self.height:
            return False
        return self.data[gy][gx] == 0


def heuristic(gx1: int, gy1: int, gx2: int, gy2: int) -> float:
    """Octile distance heuristic (admissible for 8-connected grid)."""
    dx = abs(gx2 - gx1)
    dy = abs(gy2 - gy1)
    return max(dx, dy) + (math.sqrt(2) - 1) * min(dx, dy)


def astar(grid: GridMap, start: Tuple[int, int],
        goal: Tuple[int, int]) -> Optional[List[Tuple[int, int]]]:
    """
    A* pathfinding on occupancy grid.

    Args:
        grid: Occupancy grid
        start: (gx, gy) start cell
        goal: (gx, gy) goal cell

    Returns:
        List of (gx, gy) cells from start to goal, or None if unreachable
    """
    if not grid.is_free(*start) or not grid.is_free(*goal):
        return None

    # Priority queue: (f_score, counter, gx, gy)
    counter = 0
    open_set = [(heuristic(*start, *goal), counter, *start)]
    came_from = {}
    g_score = {start: 0.0}

    # 8-connected neighbors
    neighbors = [(-1,-1), (-1,0), (-1,1), (0,-1), (0,1), (1,-1), (1,0), (1,1)]
    neighbor_cost = [math.sqrt(2), 1, math.sqrt(2), 1, 1, math.sqrt(2), 1, math.sqrt(2)]

    while open_set:
        _, _, cx, cy = heapq.heappop(open_set)
        current = (cx, cy)

        if current == goal:
            # Reconstruct path
            path = [current]
            while current in came_from:
                current = came_from[current]
                path.append(current)
            path.reverse()
            return path

        for (dx, dy), cost in zip(neighbors, neighbor_cost):
            nx, ny = cx + dx, cy + dy
            neighbor = (nx, ny)

            if not grid.is_free(nx, ny):
                continue

            tentative_g = g_score[current] + cost

            if tentative_g < g_score.get(neighbor, float('inf')):
                came_from[neighbor] = current
                g_score[neighbor] = tentative_g
                f_score = tentative_g + heuristic(nx, ny, *goal)
                counter += 1
                heapq.heappush(open_set, (f_score, counter, nx, ny))

    return None  # No path found
