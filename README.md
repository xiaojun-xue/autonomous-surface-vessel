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

## Documentation
- [Design Spec](docs/superpowers/specs/2026-05-23-autonomous-surface-vessel-design.md)
