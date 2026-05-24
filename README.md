# AQUA-X1 Autonomous Surface Vessel

Autonomous navigation water vessel with solar-assisted power, tri-thruster omnidirectional propulsion, and multi-sensor obstacle avoidance.

## Architecture

- **Main Controller**: HiSilicon Hi3403V100 (10.4 TOPS NPU, 8-core A55)
- **Co-Processor**: STM32F103C8T6 (motor control, sensor acquisition)
- **OS**: Linux 5.10 + ROS2 Humble
- **Propulsion**: 3x 5006 450KV brushless motors, triangular layout

## Quick Start

### Prerequisites
- ROS2 Humble installed on Hi3403V100
- Python 3.10+, NumPy
- Colcon build tool

### Build
```bash
cd src/ros2_ws
source /opt/ros/humble/setup.bash
colcon build --symlink-install
```

### Deploy (real hardware)
```bash
source install/setup.bash
ros2 launch aqua_vessel.launch.py
```

### Run simulation
```bash
source install/setup.bash
ros2 launch simulation.launch.py
```

### Run tests
```bash
# Unit tests (pure Python, no ROS required)
cd src/ros2_ws/src/common/aqua_common && python -m pytest tests/ -v
cd src/ros2_ws/src/control && python -m pytest tests/ -v
cd src/ros2_ws/src/perception && python -m pytest tests/ -v
cd src/ros2_ws/src/drivers && python -m pytest tests/ -v
cd src/ros2_ws/src/bridge && python -m pytest tests/ -v
```

## Repository Structure
- `src/ros2_ws/` -- ROS2 workspace (all nodes)
  - `src/aqua_msgs/` -- Custom message definitions
  - `src/common/aqua_common/` -- Shared utilities
  - `src/control/` -- Kinematics, PID, path planning
  - `src/drivers/` -- GPS, IMU, ToF, ultrasonic drivers
  - `src/perception/` -- EKF, YOLO, stereo depth, occupancy grid
  - `src/bridge/` -- Motor bridge, mission control
- `src/stm32_firmware/` -- STM32F103 motor controller firmware
- `docs/` -- Design specs and implementation plans
- `models/` -- 3D printable hull designs (separate plan)

## Ground Station

The ground station web app provides real-time vessel monitoring and control via MQTT.

### Local Development
```bash
cd src/ground_station
pip install -r requirements.txt
uvicorn server.main:app --reload --port 8000
```
Then open http://localhost:8000 in your browser.

### Docker Deployment
```bash
cd src/ground_station
docker compose up -d
```
This starts an MQTT broker (Mosquitto) and the ground station server on port 8000.

### Configuration (Environment Variables)
| Variable | Default | Description |
|----------|---------|-------------|
| MQTT_BROKER | broker.emqx.io | MQTT broker hostname |
| MQTT_PORT | 1883 | MQTT broker port |
| VESSEL_ID | aqua-x1-001 | Vessel identifier |
| MQTT_USERNAME | (empty) | MQTT username (optional) |
| MQTT_PASSWORD | (empty) | MQTT password (optional) |

## Documentation
- [Design Spec](docs/superpowers/specs/2026-05-23-autonomous-surface-vessel-design.md)
