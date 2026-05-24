"""
Occupancy grid builder fusing vision, ToF, and ultrasonic data.

Publishes /map/obstacles as a 2D grid around the vessel.
"""
import numpy as np
import rclpy
from rclpy.node import Node
from sensor_msgs.msg import Range, LaserScan


class OccupancyGridNode(Node):
    """Builds local obstacle map from multiple sensor sources."""

    def __init__(self):
        super().__init__('occupancy_grid')

        # Grid parameters
        self.grid_size = 20  # cells (10m radius at 1m/cell resolution)
        self.resolution = 1.0  # meters per cell
        self.grid = np.zeros((self.grid_size, self.grid_size), dtype=np.float32)

        # Subscriptions
        self.create_subscription(LaserScan, '/scan', self.scan_callback, 10)

        self.declare_parameter('grid_size', 20)
        self.declare_parameter('resolution', 1.0)

    def scan_callback(self, msg: LaserScan):
        """Update grid from laser scan data."""
        for i, r in enumerate(msg.ranges):
            if r == float('inf') or r > msg.range_max:
                continue
            angle = msg.angle_min + i * msg.angle_increment
            self._update_ray(angle, r, occupied=False)
            if r < msg.range_max:
                self._mark_occupied(angle, r)

    def _update_ray(self, angle: float, distance: float, occupied: bool = False):
        """Mark cells along a ray."""
        steps = int(distance / self.resolution)
        for s in range(max(1, steps)):
            d = s * self.resolution
            gx = int(self.grid_size / 2 + d * np.sin(angle) / self.resolution)
            gy = int(self.grid_size / 2 + d * np.cos(angle) / self.resolution)
            if 0 <= gx < self.grid_size and 0 <= gy < self.grid_size:
                if occupied:
                    self.grid[gy][gx] = min(1.0, self.grid[gy][gx] + 0.1)
                else:
                    self.grid[gy][gx] = max(0.0, self.grid[gy][gx] - 0.05)

    def _mark_occupied(self, angle: float, distance: float):
        """Mark a specific cell as occupied."""
        gx = int(self.grid_size / 2 + distance * np.sin(angle) / self.resolution)
        gy = int(self.grid_size / 2 + distance * np.cos(angle) / self.resolution)
        if 0 <= gx < self.grid_size and 0 <= gy < self.grid_size:
            self.grid[gy][gx] = min(1.0, self.grid[gy][gx] + 0.3)

    def get_grid(self) -> np.ndarray:
        """Return current occupancy grid."""
        return self.grid.copy()
