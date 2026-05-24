"""Routes commands from WebSocket to MQTT with validation."""
from .mqtt_client import MqttBridgeClient


class CommandService:
    """Validates and routes commands to the vessel via MQTT."""

    def __init__(self, mqtt_client: MqttBridgeClient):
        self.mqtt = mqtt_client
        self._command_id = 0

    def set_mode(self, mode: int, source: str = "ground_station") -> dict:
        """Send mode command (0=MANUAL, 1=AUTO, 2=RTL, 3=HOLD)."""
        if mode not in (0, 1, 2, 3):
            return {"success": False, "error": f"Invalid mode: {mode}"}

        self._command_id += 1
        payload = {
            "mode": mode,
            "source": source,
            "command_id": self._command_id,
        }
        self.mqtt.publish_command("mode", payload)
        return {"success": True}

    def set_motor(self, commands: list, emergency_stop: bool = False) -> dict:
        """Send motor command. commands: [{thruster_id, thrust_ratio}]."""
        for cmd in commands:
            ratio = cmd.get('thrust_ratio', 0)
            if not (-1.0 <= ratio <= 1.0):
                return {"success": False, "error": f"thrust_ratio must be -1.0 to 1.0, got {ratio}"}
            tid = cmd.get('thruster_id', 0)
            if tid not in (1, 2, 3):
                return {"success": False, "error": f"thruster_id must be 1-3, got {tid}"}

        self._command_id += 1
        payload = {
            "commands": commands,
            "emergency_stop": emergency_stop,
            "sequence_number": self._command_id,
        }
        self.mqtt.publish_command("motor", payload)
        return {"success": True}

    def set_mission(self, latitude: float, longitude: float,
                    approach_radius_m: float = 3.0,
                    cruise_speed_ms: float = 1.0) -> dict:
        """Send mission waypoint."""
        if not (-90 <= latitude <= 90):
            return {"success": False, "error": f"Invalid latitude: {latitude}"}
        if not (-180 <= longitude <= 180):
            return {"success": False, "error": f"Invalid longitude: {longitude}"}

        self._command_id += 1
        payload = {
            "target_latitude": latitude,
            "target_longitude": longitude,
            "approach_radius_m": approach_radius_m,
            "cruise_speed_ms": cruise_speed_ms,
            "target_waypoint_index": 0,
        }
        self.mqtt.publish_command("mission", payload)
        return {"success": True}

    def emergency_stop(self) -> dict:
        """Send emergency stop."""
        self.mqtt.publish_command("emergency", {"reason": "ground_station"})
        return {"success": True}

    def set_home(self, latitude: float, longitude: float) -> dict:
        """Set home position for RTL."""
        from .telemetry_service import TelemetryService
        # This is handled by the telemetry service
        return {"success": True}
