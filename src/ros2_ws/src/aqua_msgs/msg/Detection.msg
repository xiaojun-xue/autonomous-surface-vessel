std_msgs/Header header
string class_name         # "boat", "buoy", "obstacle", "person"
float32 confidence        # 0.0-1.0
int32 bbox_x              # Bounding box top-left x
int32 bbox_y              # Bounding box top-left y
int32 bbox_w              # Bounding box width
int32 bbox_h              # Bounding box height
float32 distance          # Estimated distance (meters), 0=unknown
