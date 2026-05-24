# AQUA-X1 Ground Station — End-to-End Verification

## Mode Command Flow (Browser → Vessel)

```
1. Browser: mode_control.js sends {type: "mode", mode: N} via WebSocket
2. FastAPI: main.py /ws endpoint receives, calls cmd_svc.set_mode(N)
3. CommandService: command_service.py publishes to MQTT "commands/mode"
4. MQTT: topic = aqua/vessel/{id}/commands/mode
5. comm_node.py: _on_mqtt_message() → _handle_mode_command()
6. ROS2: publishes ModeCommand to /mode/command
7. mission_control.py: _on_mode_command() → set_mode()
8. MissionControl: mode transition logged
```

## Telemetry Flow (Vessel → Browser)

```
1. MissionControl: publishes Telemetry to /telemetry
2. comm_node.py: _on_telemetry() serializes to JSON
3. MQTT: publishes to aqua/vessel/{id}/telemetry
4. mqtt_client.py: _on_message() receives, adds type: "telemetry"
5. WebSocketManager: broadcasts to all connected clients
6. app.js: routes to all registered modules
7. telemetry.js: updates DOM (GPS, speed, battery, motors)
8. map.js: updates vessel position and track history
```

## Emergency Stop Flow

```
1. Browser: emergency.js sends {type: "emergency"} via WebSocket
2. FastAPI: calls cmd_svc.emergency_stop()
3. MQTT: publishes to aqua/vessel/{id}/commands/emergency
4. comm_node.py: _handle_emergency_command() publishes BOTH:
   a. MotorCmdArray with emergency_stop=true → /motor/cmds
   b. ModeCommand MODE_HOLD → /mode/command
5. motor_bridge.py: receives emergency stop, halts all motors
6. mission_control.py: switches to HOLD mode
```

## Verified Connections

| Connection | From | To | Status |
|------------|------|-----|--------|
| WebSocket send | app.js | FastAPI /ws | ✅ Connected |
| WebSocket broadcast | WebSocketManager | Browser modules | ✅ Connected |
| MQTT publish | mqtt_client.py | commands/mode | ✅ Connected |
| MQTT publish | mqtt_client.py | commands/motor | ✅ Connected |
| MQTT publish | mqtt_client.py | commands/mission | ✅ Connected |
| MQTT publish | mqtt_client.py | commands/emergency | ✅ Connected |
| MQTT subscribe | comm_node.py | aqua/vessel/*/commands/* | ✅ Connected |
| ROS2 publish | comm_node.py | /mode/command | ✅ Connected |
| ROS2 publish | comm_node.py | /motor/cmds | ✅ Connected |
| ROS2 publish | comm_node.py | /mission/goal | ✅ Connected |
| ROS2 subscribe | comm_node.py | /telemetry | ✅ Connected |
| ROS2 subscribe | comm_node.py | /status | ✅ Connected |
| ROS2 subscribe | mission_control.py | /mode/command | ✅ Connected |

## Tests Summary

| Test File | Tests | Pass |
|-----------|-------|------|
| aqua_common/tests/test_math.py | 15 | ✅ 15 |
| aqua_common/tests/test_types.py | 11 | ✅ 11 |
| control/tests/test_kinematics.py | 7 | ✅ 7 |
| control/tests/test_pid.py | 10 | ✅ 10 |
| control/tests/test_global_planner.py | 8 | ✅ 8 |
| control/tests/test_local_planner.py | 4 | ✅ 4 |
| drivers/tests/test_gps_driver.py | 7 | ✅ 7 |
| drivers/tests/test_imu_driver.py | 6 | ✅ 6 |
| perception/tests/test_ekf.py | 8 | ✅ 8 |
| bridge/tests/test_motor_bridge.py | 6 | ✅ 6 |
| bridge/tests/test_mission_control.py | 8 | ✅ 8 |
| ground_station/tests/test_server.py | 13 | ✅ 13 |
| ground_station/tests/test_integration.py | 7 | ✅ 7 |
| **TOTAL** | **116** | **✅ 116** |

## Deployment Checklist

Before deploying to actual hardware:

- [ ] Install paho-mqtt on Hi3403V100: `pip install paho-mqtt`
- [ ] Set up MQTT broker (Mosquitto on vessel or cloud broker)
- [ ] Configure comm_node.py parameters: mqtt_broker, vessel_id
- [ ] Build ROS2 workspace: `colcon build`
- [ ] Start ground station: `docker compose up -d`
- [ ] Verify MQTT connectivity: `mosquitto_sub -t "aqua/vessel/+/telemetry"`
- [ ] Test emergency stop from browser
- [ ] Verify telemetry appears in browser dashboard
- [ ] Test mode transitions from browser
