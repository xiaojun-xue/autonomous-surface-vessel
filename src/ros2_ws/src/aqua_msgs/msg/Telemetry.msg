std_msgs/Header header
float64 latitude          # GPS latitude (degrees)
float64 longitude         # GPS longitude (degrees)
float32 altitude          # GPS altitude (meters)
float32 speed_over_ground # Speed in m/s
float32 heading           # Heading in degrees (0-360, N=0)
float32 battery_voltage   # Battery voltage (V)
float32 battery_current   # Battery current (A, positive=discharge)
uint8 battery_percent     # Battery remaining (0-100%)
float32 solar_voltage     # Solar panel voltage (V)
float32[3] motor_rpm      # RPM for T1, T2, T3
float32 temperature       # Internal temperature (Celsius)
bool water_detected       # True if water leak detected
uint8 signal_strength     # 4G signal strength (0-100%)
uint8 MODE_MANUAL=0
uint8 MODE_AUTO=1
uint8 MODE_RTL=2
uint8 MODE_HOLD=3
uint8 mode                # One of MODE_*
