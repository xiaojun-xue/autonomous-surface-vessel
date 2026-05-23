std_msgs/Header header
float64 latitude          # GPS latitude (degrees)
float64 longitude         # GPS longitude (degrees)
float32 altitude          # GPS altitude (meters)
float32 speed_over_ground # Speed in m/s
float32 heading           # Heading in degrees (0-360, N=0)
float32 battery_voltage   # Battery voltage (V)
float32 battery_current   # Battery current (A, positive=discharge)
float32 battery_percent   # Battery remaining (0-100%)
float32 solar_voltage     # Solar panel voltage (V)
float32[3] motor_rpm      # RPM for T1, T2, T3
float32 temperature       # Internal temperature (Celsius)
bool water_detected       # True if water leak detected
int8 signal_strength      # 4G signal strength (0-100%)
int8 mode                 # 0=MANUAL, 1=AUTO, 2=RTL, 3=HOLD
