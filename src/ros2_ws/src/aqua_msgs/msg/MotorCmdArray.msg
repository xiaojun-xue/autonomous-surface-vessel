# Array of thruster commands
std_msgs/Header header
MotorCmd[] commands       # Up to 3 thrusters
bool emergency_stop       # If true, stop all motors immediately
uint32 sequence_number    # Heartbeat counter
