"""
PID controllers for vessel heading and speed control.

Provides two PID loops:
- Heading PID: Takes desired heading (radians), outputs yaw moment (-1 to 1)
- Speed PID: Takes desired speed (m/s), outputs forward force (-1 to 1)
"""
import math
import time
from dataclasses import dataclass, field
from aqua_common.math import angle_diff, normalize_angle


@dataclass
class PIDConfig:
    """PID controller tuning parameters."""
    kp: float = 1.0       # Proportional gain
    ki: float = 0.0       # Integral gain
    kd: float = 0.0       # Derivative gain
    output_min: float = -1.0
    output_max: float = 1.0
    integral_max: float = 0.5  # Anti-windup limit


@dataclass
class PIDController:
    """Generic PID controller with anti-windup."""
    config: PIDConfig
    _integral: float = field(default=0.0, repr=False)
    _prev_error: float = field(default=0.0, repr=False)
    _prev_time: float = field(default=None, repr=False)

    def reset(self):
        """Reset controller state."""
        self._integral = 0.0
        self._prev_error = 0.0
        self._prev_time = None

    def update(self, setpoint: float, measurement: float, current_time: float = None) -> float:
        """
        Compute one PID iteration.

        Args:
            setpoint: Desired value
            measurement: Current measured value
            current_time: Wall clock time (uses time.time() if None)

        Returns:
            Control output in [output_min, output_max]
        """
        if current_time is None:
            current_time = time.time()

        dt = current_time - self._prev_time if self._prev_time is not None else 0.0
        if dt <= 0:
            dt = 0.01  # Minimum timestep

        error = setpoint - measurement

        # NaN/Inf protection
        if not math.isfinite(error):
            return 0.0

        # Integral with anti-windup (skip on first call)
        if self._prev_time is not None:
            self._integral += error * dt
            self._integral = max(-self.config.integral_max,
                                min(self.config.integral_max, self._integral))

        # Derivative
        derivative = (error - self._prev_error) / dt if dt > 0 and self._prev_time is not None else 0.0

        # PID output
        output = (self.config.kp * error +
                  self.config.ki * self._integral +
                  self.config.kd * derivative)

        # Clamp output
        output = max(self.config.output_min, min(self.config.output_max, output))

        self._prev_error = error
        self._prev_time = current_time

        return output


class HeadingPID:
    """PID controller specialized for vessel heading."""

    def __init__(self, config: PIDConfig = None):
        cfg = config or PIDConfig(kp=2.0, ki=0.1, kd=0.5)
        self.pid = PIDController(cfg)

    def update(self, desired_heading: float, current_heading: float,
               current_time: float = None) -> float:
        """
        Compute heading correction.

        Args:
            desired_heading: Target heading (radians, 0=north)
            current_heading: Current heading (radians, 0=north)

        Returns:
            Yaw moment (-1.0 to 1.0)
        """
        error = angle_diff(desired_heading, current_heading)
        return self.pid.update(error, 0.0, current_time)


class SpeedPID:
    """PID controller for vessel forward/lateral speed."""

    def __init__(self, config: PIDConfig = None):
        cfg = config or PIDConfig(kp=1.5, ki=0.2, kd=0.3)
        self.pid = PIDController(cfg)

    def update(self, desired_speed: float, current_speed: float,
               current_time: float = None) -> float:
        """
        Compute speed correction.

        Returns:
            Forward force (-1.0 to 1.0)
        """
        return self.pid.update(desired_speed, current_speed, current_time)
