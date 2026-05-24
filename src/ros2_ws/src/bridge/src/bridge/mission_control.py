"""
Mission control: top-level state machine for vessel behavior.

Modes: MANUAL, AUTO, RTL (Return-to-Launch), HOLD
Manages transitions based on operator commands, battery level, and emergencies.
"""
import rclpy
from rclpy.node import Node
from aqua_common.types import VesselMode, Pose2D, GeoPoint
from aqua_msgs.msg import Telemetry, VesselStatus, MissionGoal, ModeCommand


class MissionControl(Node):
    """Top-level mission state machine."""

    def __init__(self):
        super().__init__('mission_control')

        self.current_mode = VesselMode.HOLD
        self.launch_position = GeoPoint(latitude=0.0, longitude=0.0)
        self.current_position = Pose2D(x=0.0, y=0.0, heading=0.0)
        self.battery_percent = 100.0
        self.waypoints = []
        self.active_waypoint_index = 0

        # Publishers
        self.telemetry_pub = self.create_publisher(Telemetry, '/telemetry', 10)
        self.status_pub = self.create_publisher(VesselStatus, '/status', 10)

        # Subscriptions
        self.mode_sub = self.create_subscription(
            ModeCommand, '/mode/command', self._on_mode_command, 10)

        # Parameters
        self.declare_parameter('rtl_battery_threshold', 20.0)
        self.declare_parameter('hold_battery_threshold', 10.0)
        self.declare_parameter('approach_radius_m', 3.0)

    def set_mode(self, mode: VesselMode):
        """Transition to a new mode with validation."""
        allowed_transitions = {
            VesselMode.MANUAL: [VesselMode.AUTO, VesselMode.HOLD],
            VesselMode.AUTO: [VesselMode.MANUAL, VesselMode.HOLD, VesselMode.RTL],
            VesselMode.RTL: [VesselMode.MANUAL, VesselMode.HOLD],
            VesselMode.HOLD: [VesselMode.MANUAL, VesselMode.AUTO, VesselMode.RTL],
        }

        if mode in allowed_transitions.get(self.current_mode, []):
            old_mode = self.current_mode
            self.current_mode = mode
            self.get_logger().info(f'Mode transition: {old_mode.name} -> {mode.name}')
        else:
            self.get_logger().warn(f'Invalid mode transition: {self.current_mode.name} -> {mode.name}')

    def check_battery_state(self):
        """Auto-trigger RTL or HOLD based on battery level."""
        rtl_thresh = self.get_parameter('rtl_battery_threshold').value
        hold_thresh = self.get_parameter('hold_battery_threshold').value

        if self.battery_percent <= hold_thresh and self.current_mode != VesselMode.HOLD:
            self.set_mode(VesselMode.HOLD)
            self.get_logger().warn(f'BATTERY CRITICAL: Switching to HOLD ({self.battery_percent:.0f}%)')
        elif self.battery_percent <= rtl_thresh and self.current_mode == VesselMode.AUTO:
            self.set_mode(VesselMode.RTL)
            self.get_logger().warn(f'BATTERY LOW: Initiating RTL ({self.battery_percent:.0f}%)')

    def set_launch_position(self, lat: float, lon: float):
        """Record launch position for RTL."""
        self.launch_position = GeoPoint(latitude=lat, longitude=lon)

    def set_waypoints(self, waypoints: list):
        """Set the mission waypoints."""
        self.waypoints = waypoints
        self.active_waypoint_index = 0

    def get_target_velocity(self) -> tuple:
        """Get desired velocity based on current mode."""
        if self.current_mode == VesselMode.MANUAL:
            return (0.0, 0.0, 0.0)  # Override takes control

        elif self.current_mode == VesselMode.AUTO:
            if self.active_waypoint_index >= len(self.waypoints):
                return (0.0, 0.0, 0.0)  # Mission complete
            # Navigate to active waypoint
            wp = self.waypoints[self.active_waypoint_index]
            return self._navigate_to(wp)

        elif self.current_mode == VesselMode.RTL:
            # Navigate to launch position
            rtl_wp = GeoPoint(
                latitude=self.launch_position.latitude,
                longitude=self.launch_position.longitude
            )
            vel = self._navigate_to(rtl_wp)
            if vel == (0.0, 0.0, 0.0):
                # Reached launch point
                self.set_mode(VesselMode.HOLD)
            return vel

        elif self.current_mode == VesselMode.HOLD:
            return (0.0, 0.0, 0.0)  # Hold position

        return (0.0, 0.0, 0.0)

    def _navigate_to(self, target) -> tuple:
        """Compute velocity to reach a geographic target."""
        from aqua_common.math import haversine_distance, bearing_to
        import math

        # Calculate distance to target
        dist = haversine_distance(
            self.launch_position.latitude,
            self.launch_position.longitude,
            target.latitude,
            target.longitude
        )

        approach_radius = self.get_parameter('approach_radius_m').value
        if dist < approach_radius:
            return (0.0, 0.0, 0.0)  # Arrived

        # Calculate bearing
        bearing = bearing_to(
            self.launch_position.latitude,
            self.launch_position.longitude,
            target.latitude,
            target.longitude
        )

        # Simple P-controller for speed
        max_speed = 1.0
        speed_factor = min(1.0, dist / 20.0)  # Slow down near target
        speed = max_speed * speed_factor

        # Output: forward speed + heading error
        return (speed, 0.0, bearing)

    def _on_mode_command(self, msg: ModeCommand):
        """Handle mode command from ground station via comm_node.py."""
        mode_map = {
            ModeCommand.MODE_MANUAL: VesselMode.MANUAL,
            ModeCommand.MODE_AUTO: VesselMode.AUTO,
            ModeCommand.MODE_RTL: VesselMode.RTL,
            ModeCommand.MODE_HOLD: VesselMode.HOLD,
        }
        mode = mode_map.get(msg.mode)
        if mode is not None:
            self.get_logger().info(
                f'Mode command from {msg.source} (cmd_id={msg.command_id}): {mode.name}')
            self.set_mode(mode)
        else:
            self.get_logger().warn(f'Unknown mode value: {msg.mode}')

def main(args=None):
    rclpy.init(args=args)
    node = MissionControl()
    try:
        rclpy.spin(node)
    except KeyboardInterrupt:
        pass
    finally:
        node.destroy_node()
        rclpy.shutdown()

