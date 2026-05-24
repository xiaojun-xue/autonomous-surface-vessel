std_msgs/Header header
uint8 MODE_MANUAL=0
uint8 MODE_AUTO=1
uint8 MODE_RTL=2
uint8 MODE_HOLD=3
uint8 mode              # Target mode, one of MODE_*
string source           # Command source identifier (e.g., ground_station)
uint32 command_id       # Monotonically increasing command ID for dedup
