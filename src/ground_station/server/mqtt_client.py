"""Core MQTT client for vessel communication."""
import json
import threading
import paho.mqtt.client as mqtt
from paho.mqtt.client import Client, MQTTMessage

from .websocket_manager import WebSocketManager


class MqttBridgeClient:
    """MQTT client that bridges vessel data to WebSocket clients."""

    def __init__(self, broker: str, port: int, vessel_id: str,
                 username: str = "", password: str = "",
                 ws_manager: WebSocketManager = None):
        self.broker = broker
        self.port = port
        self.vessel_id = vessel_id
        self.ws_manager = ws_manager or WebSocketManager()

        self.client = mqtt.Client(
            mqtt.CallbackAPIVersion.VERSION2,
            client_id=f"gs-{vessel_id}"
        )
        if username:
            self.client.username_pw_set(username, password)

        self.client.on_connect = self._on_connect
        self.client.on_message = self._on_message
        self.client.on_disconnect = self._on_disconnect

        # Command topic base
        self._cmd_base = f"aqua/vessel/{vessel_id}/commands"

        self._running = False

    def connect(self):
        """Connect to MQTT broker and start background loop."""
        self.client.connect(self.broker, self.port, keepalive=60)
        self.client.loop_start()
        self._running = True

    def disconnect(self):
        """Disconnect from MQTT broker."""
        self._running = False
        self.client.loop_stop()
        self.client.disconnect()

    @property
    def websocket_manager(self) -> WebSocketManager:
        return self.ws_manager

    def _on_connect(self, client, userdata, flags, rc, properties=None):
        if rc == 0:
            topics = [
                f"aqua/vessel/{self.vessel_id}/telemetry",
                f"aqua/vessel/{self.vessel_id}/status",
                f"aqua/vessel/{self.vessel_id}/detections",
            ]
            for topic in topics:
                client.subscribe(topic, qos=1)
            self.ws_manager.broadcast({"type": "mqtt_connected"})
        else:
            self.ws_manager.broadcast({"type": "mqtt_error", "code": rc})

    def _on_disconnect(self, client, userdata, flags, rc, properties=None):
        self.ws_manager.broadcast({"type": "mqtt_disconnected", "code": rc})

    def _on_message(self, client, userdata, msg: MQTTMessage):
        try:
            data = json.loads(msg.payload.decode('utf-8'))
        except (json.JSONDecodeError, UnicodeDecodeError):
            return

        topic = msg.topic
        if 'telemetry' in topic:
            data['type'] = 'telemetry'
        elif 'status' in topic:
            data['type'] = 'status'
        elif 'detections' in topic:
            data['type'] = 'detection'

        self.ws_manager.broadcast(data)

    def publish_command(self, cmd_type: str, payload: dict):
        """Publish command to vessel via MQTT."""
        topic = f"{self._cmd_base}/{cmd_type}"
        self.client.publish(topic, json.dumps(payload), qos=1)
