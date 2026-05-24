"""
Extended Kalman Filter for GPS + IMU sensor fusion.

State: [x, y, heading, vx, vy, omega] (x,y in local meters, heading in radians)
Input: GPS position + IMU angular rates + linear acceleration
Output: Fused position, velocity, and heading estimate.
"""
import numpy as np
import math
from aqua_common.math import normalize_angle


class EKFLocalization:
    """
    6-state EKF: x, y, theta, vx, vy, omega.
    Prediction from IMU, correction from GPS.
    """

    def __init__(self, dt: float = 0.01):
        self.dt = dt

        # State vector: [x, y, theta, vx, vy, omega]
        self.x = np.zeros(6)

        # Process noise covariance (tunable)
        self.Q = np.diag([0.01, 0.01, 0.001, 0.1, 0.1, 0.01])

        # State covariance
        self.P = np.eye(6) * 1.0

        # GPS measurement noise (meters^2)
        self.R_gps = np.diag([0.1, 0.1])  # Filtered GPS, sub-meter accuracy

        # Jacobian of state transition
        self.F = np.eye(6)

    def predict(self, accel_x: float, accel_y: float, gyro_z: float, dt: float = None):
        """
        Predict state forward using IMU data.

        Args:
            accel_x: Forward acceleration (m/s^2)
            accel_y: Lateral acceleration (m/s^2)
            gyro_z: Yaw rate (rad/s)
            dt: Time step (uses self.dt if None)
        """
        if dt is None:
            dt = self.dt

        theta = self.x[2]

        # State transition
        self.x[0] += self.x[3] * dt + 0.5 * accel_x * dt**2
        self.x[1] += self.x[4] * dt + 0.5 * accel_y * dt**2
        self.x[2] = normalize_angle(self.x[2] + gyro_z * dt)
        self.x[3] += accel_x * dt
        self.x[4] += accel_y * dt
        self.x[5] = gyro_z

        # Update Jacobian
        self.F = np.eye(6)
        self.F[0, 2] = -self.x[3] * dt * math.sin(theta)
        self.F[0, 3] = dt
        self.F[1, 2] = self.x[4] * dt * math.cos(theta)
        self.F[1, 4] = dt
        self.F[2, 5] = dt
        self.F[3, 2] = accel_x * dt * math.cos(theta)
        self.F[4, 2] = accel_y * dt * (-math.sin(theta))

        # Update covariance
        self.P = self.F @ self.P @ self.F.T + self.Q * dt

    def correct_gps(self, gps_lat: float, gps_lon: float, ref_lat: float, ref_lon: float):
        """
        Correct state using GPS position.

        Converts GPS to local x,y using reference point, then updates filter.
        Uses simple conversion: 1 degree lat ~= 111320m, 1 degree lon ~= 111320*cos(lat)m
        """
        # Convert GPS to local meters
        lat_rad = math.radians(ref_lat)
        dx = (gps_lon - ref_lon) * 111320 * math.cos(lat_rad)
        dy = (gps_lat - ref_lat) * 111320

        z = np.array([dx, dy])

        # Measurement matrix H (we observe x and y directly)
        H = np.array([[1, 0, 0, 0, 0, 0],
                      [0, 1, 0, 0, 0, 0]])

        # Innovation
        y_innov = z - H @ self.x

        # Innovation covariance
        S = H @ self.P @ H.T + self.R_gps

        # Kalman gain
        K = self.P @ H.T @ np.linalg.inv(S)

        # Update state
        self.x = self.x + K @ y_innov
        self.x[2] = normalize_angle(self.x[2])

        # Update covariance
        self.P = (np.eye(6) - K @ H) @ self.P

    def get_pose(self) -> dict:
        """Return current estimated pose."""
        return {
            'x': self.x[0],
            'y': self.x[1],
            'heading': self.x[2],
            'vx': self.x[3],
            'vy': self.x[4],
            'omega': self.x[5],
        }

    def get_position_uncertainty(self) -> float:
        """Return position uncertainty (meters, 1-sigma)."""
        return math.sqrt(max(self.P[0, 0], self.P[1, 1]))
