"""
ROS2-to-MQTT bridge node for AQUA-X1.

Runs on the vessel's Hi3403V100. Bridges ROS2 topics to MQTT (vessel to ground station)
and MQTT commands back to ROS2 topics (ground station to vessel).

MQTT Topics:
  Published (vessel -> ground station):
    aqua/vessel/{vessel_id}/telemetry
    aqua/vessel/{vessel_id}/status
    aqua/vessel/{vessel_id}/detections

  Subscribed (ground station -> vessel):
    aqua/vessel/{vessel_id}/commands/mode
    aqua/vessel/{vessel_id}/commands/motor
    aqua/vessel/{vessel_id}/commands/mission
    aqua/vessel/{vessel_id}/commands/emergency
"""
import json
import threading
import time

import rclpy
from rclpy.node import Node
from rclpy.qos import QoSProfile, QoSReliabilityPolicy, QoSHistoryPolicy

import paho.mqtt.client as mqtt

from aqua_msgs.msg import (
    Telemetry, VesselStatus, Detection,
    MotorCmdArray, MotorCmd, MissionGoal, ModeCommand
)


class CommNode(Node):
    """ROS2-to-MQTT bridge node."""

    def __init__(self):
        super().__init__('comm_node')

        # Parameters
        self.declare_parameter('mqtt_broker', 'broker.emqx.io')
        self.declare_parameter('mqtt_port', 1883)
        self.declare_parameter('vessel_id', 'aqua-x1-001')
        self.declare_parameter('mqtt_username', '')
        self.declare_parameter('mqtt_password', '')

        self.broker = self.get_parameter('mqtt_broker').value
        self.port = self.get_parameter('mqtt_port').value
        self.vessel_id = self.get_parameter('vessel_id').value
        self.mqtt_username = self.get_parameter('mqtt_username').value
        self.mqtt_password = self.get_parameter('mqtt_password').value

        # MQTT client
        self.mqtt_client = mqtt.Client(
            mqtt.CallbackAPIVersion.VERSION2,
            client_id=f'aqua-vessel-{self.vessel_id}'
        )
        if self.mqtt_username:
            self.mqtt_client.username_pw_set(self.mqtt_username, self.mqtt_password)
        self.mqtt_client.on_connect = self._on_mqtt_connect
        self.mqtt_client.on_disconnect = self._on_mqtt_disconnect
        self.mqtt_client.on_message = self._on_mqtt_message

        # QoS profiles
        self.best_effort_qos = QoSProfile(
            reliability=QoSReliabilityPolicy.BEST_EFFORT,
            history=QoSHistoryPolicy.KEEP_LAST,
            depth=10
        )
        self.reliable_qos = QoSProfile(
            reliability=QoSReliabilityPolicy.RELIABLE,
            history=QoSHistoryPolicy.KEEP_LAST,
            depth=10
        )

        # --- ROS2 to MQTT subscriptions ---
        self.sub_telemetry = self.create_subscription(
            Telemetry, '/telemetry', self._on_telemetry, 10)
        self.sub_status = self.create_subscription(
            VesselStatus, '/status', self._on_status, 10)
        self.sub_detections = self.create_subscription(
            Detection, '/detections', self._on_detections, 10)

        # --- MQTT to ROS2 publishers ---
        self.pub_mode = self.create_publisher(
            ModeCommand, '/mode/command', self.reliable_qos)
        self.pub_motor = self.create_publisher(
            MotorCmdArray, '/motor/cmds', self.reliable_qos)
        self.pub_mission = self.create_publisher(
            MissionGoal, '/mission/goal', self.reliable_qos)

        # MQTT topics
        self._mqtt_topics = {
            'mode': f'aqua/vessel/{self.vessel_id}/commands/mode',
            'motor': f'aqua/vessel/{self.vessel_id}/commands/motor',
            'mission': f'aqua/vessel/{self.vessel_id}/commands/mission',
            'emergency': f'aqua/vessel/{self.vessel_id}/commands/emergency',
        }
        self._publish_topics = {
            'telemetry': f'aqua/vessel/{self.vessel_id}/telemetry',
            'status': f'aqua/vessel/{self.vessel_id}/status',
            'detections': f'aqua/vessel/{self.vessel_id}/detections',
        }

        self.get_logger().info(f'CommNode initialized. Vessel ID: {self.vessel_id}')

    def start_mqtt(self):
        """Connect to MQTT broker and start background loop."""
        self.get_logger().info(f'Connecting to MQTT broker at {self.broker}:{self.port}')
        try:
            self.mqtt_client.connect(self.broker, self.port, keepalive=60)
            self.mqtt_client.loop_start()
        except Exception as e:
            self.get_logger().error(f'MQTT connection failed: {e}')

    def stop_mqtt(self):
        """Disconnect from MQTT broker."""
        self.mqtt_client.loop_stop()
        self.mqtt_client.disconnect()

    # --- MQTT callbacks ---

    def _on_mqtt_connect(self, client, userdata, flags, rc, properties=None):
        if rc == 0:
            self.get_logger().info('Connected to MQTT broker')
            # Subscribe to command topics
            for key, topic in self._mqtt_topics.items():
                client.subscribe(topic, qos=1)
                self.get_logger().info(f'Subscribed to {topic}')
        else:
            self.get_logger().error(f'MQTT connection failed with code {rc}')

    def _on_mqtt_disconnect(self, client, userdata, flags, rc, properties=None):
        self.get_logger().warn(f'Disconnected from MQTT broker (code={rc})')

    def _on_mqtt_message(self, client, userdata, msg):
        try:
            payload = json.loads(msg.payload.decode('utf-8'))
        except (json.JSONDecodeError, UnicodeDecodeError) as e:
            self.get_logger().error(f'Invalid MQTT message: {e}')
            return

        topic = msg.topic

        if topic == self._mqtt_topics['mode']:
            self._handle_mode_command(payload)
        elif topic == self._mqtt_topics['motor']:
            self._handle_motor_command(payload)
        elif topic == self._mqtt_topics['mission']:
            self._handle_mission_command(payload)
        elif topic == self._mqtt_topics['emergency']:
            self._handle_emergency_command(payload)

    # --- MQTT command handlers ---

    def _handle_mode_command(self, payload: dict):
        """Publish ModeCommand to ROS2 /mode/command."""
        msg = ModeCommand()
        msg.header.stamp = self.get_clock().now().to_msg()
        msg.mode = int(payload.get('mode', 0))
        msg.source = payload.get('source', 'ground_station')
        msg.command_id = int(payload.get('command_id', 0))

        mode_names = ['MANUAL', 'AUTO', 'RTL', 'HOLD']
        mode_name = mode_names[msg.mode] if msg.mode < 4 else f'UNKNOWN({msg.mode})'
        self.get_logger().info(f'Mode command received: {mode_name} (source={msg.source})')
        self.pub_mode.publish(msg)

    def _handle_motor_command(self, payload: dict):
        """Publish MotorCmdArray to ROS2 /motor/cmds."""
        msg = MotorCmdArray()
        msg.header.stamp = self.get_clock().now().to_msg()
        msg.emergency_stop = bool(payload.get('emergency_stop', False))
        msg.sequence_number = int(payload.get('sequence_number', 0))

        commands = payload.get('commands', [])
        for cmd_data in commands:
            cmd = MotorCmd()
            cmd.thruster_id = int(cmd_data.get('thruster_id', 0))
            cmd.thrust_ratio = float(cmd_data.get('thrust_ratio', 0.0))
            msg.commands.append(cmd)

        self.pub_motor.publish(msg)

    def _handle_mission_command(self, payload: dict):
        """Publish MissionGoal to ROS2 /mission/goal."""
        msg = MissionGoal()
        msg.header.stamp = self.get_clock().now().to_msg()
        msg.target_latitude = float(payload.get('target_latitude', 0.0))
        msg.target_longitude = float(payload.get('target_longitude', 0.0))
        msg.approach_radius_m = float(payload.get('approach_radius_m', 3.0))
        msg.cruise_speed_ms = float(payload.get('cruise_speed_ms', 1.0))
        msg.target_waypoint_index = int(payload.get('target_waypoint_index', 0))

        self.pub_mission.publish(msg)
        self.get_logger().info(
            f'Mission command: ({msg.target_latitude}, {msg.target_longitude})')

    def _handle_emergency_command(self, payload: dict):
        """Send emergency stop to /motor/cmds and HOLD mode to /mode/command."""
        # Emergency motor stop
        motor_msg = MotorCmdArray()
        motor_msg.header.stamp = self.get_clock().now().to_msg()
        motor_msg.emergency_stop = True
        self.pub_motor.publish(motor_msg)

        # Switch to HOLD mode
        mode_msg = ModeCommand()
        mode_msg.header.stamp = self.get_clock().now().to_msg()
        mode_msg.mode = ModeCommand.MODE_HOLD
        mode_msg.source = 'emergency_mqtt'
        mode_msg.command_id = 0
        self.pub_mode.publish(mode_msg)

        self.get_logger().warn('EMERGENCY STOP received via MQTT')

    # --- ROS2 to MQTT publishers ---

    def _on_telemetry(self, msg: Telemetry):
        """Forward telemetry to MQTT."""
        data = {
            'timestamp': msg.header.stamp.sec + msg.header.stamp.nanosec * 1e-9,
            'latitude': msg.latitude,
            'longitude': msg.longitude,
            'altitude': msg.altitude,
            'speed_over_ground': msg.speed_over_ground,
            'heading': msg.heading,
            'battery_voltage': msg.battery_voltage,
            'battery_current': msg.battery_current,
            'battery_percent': msg.battery_percent,
            'solar_voltage': msg.solar_voltage,
            'motor_rpm': list(msg.motor_rpm),
            'temperature': msg.temperature,
            'water_detected': msg.water_detected,
            'signal_strength': msg.signal_strength,
            'mode': msg.mode,
        }
        self._mqtt_publish(self._publish_topics['telemetry'], data)

    def _on_status(self, msg: VesselStatus):
        """Forward status to MQTT."""
        data = {
            'timestamp': msg.header.stamp.sec + msg.header.stamp.nanosec * 1e-9,
            'system_healthy': msg.system_healthy,
            'water_leak_front': msg.water_leak_front,
            'water_leak_rear': msg.water_leak_rear,
            'internal_temp': msg.internal_temp,
            'cpu_temp': msg.cpu_temp,
            'board_voltage': msg.board_voltage,
            'error_message': msg.error_message,
        }
        self._mqtt_publish(self._publish_topics['status'], data)

    def _on_detections(self, msg: Detection):
        """Forward detections to MQTT."""
        data = {
            'timestamp': msg.header.stamp.sec + msg.header.stamp.nanosec * 1e-9,
            'class_name': msg.class_name,
            'confidence': msg.confidence,
            'bbox_x': msg.bbox_x,
            'bbox_y': msg.bbox_y,
            'bbox_w': msg.bbox_w,
            'bbox_h': msg.bbox_h,
            'distance': msg.distance,
        }
        self._mqtt_publish(self._publish_topics['detections'], data)

    def _mqtt_publish(self, topic: str, data: dict):
        """Publish data to MQTT topic."""
        try:
            payload = json.dumps(data)
            self.mqtt_client.publish(topic, payload, qos=1)
        except Exception as e:
            self.get_logger().error(f'MQTT publish failed on {topic}: {e}')


def main(args=None):
    rclpy.init(args=args)
    node = CommNode()

    try:
        node.start_mqtt()
        rclpy.spin(node)
    except KeyboardInterrupt:
        pass
    finally:
        node.stop_mqtt()
        node.destroy_node()
        rclpy.shutdown()


if __name__ == '__main__':
    main()
