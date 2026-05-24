"""
Stereo depth estimation using Semi-Global Matching (SGM).

Subscribes to /camera/left and /camera/right, publishes /depth/image.
On Hi3403V100: uses IVE hardware accelerator for SGM.
"""
import rclpy
from rclpy.node import Node
from sensor_msgs.msg import Image
from sensor_msgs.msg import PointCloud2


class StereoDepthNode(Node):
    """ROS2 node for stereo depth computation."""

    def __init__(self):
        super().__init__('stereo_depth')
        self.sub_left = self.create_subscription(Image, '/camera/left', self.left_callback, 10)
        self.sub_right = self.create_subscription(Image, '/camera/right', self.right_callback, 10)
        self.pub_depth = self.create_publisher(Image, '/depth/image', 10)
        self.pub_points = self.create_publisher(PointCloud2, '/depth/points', 10)

        self.latest_left = None
        self.latest_right = None

        self.declare_parameter('baseline_m', 0.12)
        self.declare_parameter('focal_length_px', 640.0)

    def left_callback(self, msg: Image):
        self.latest_left = msg
        self.try_compute_depth()

    def right_callback(self, msg: Image):
        self.latest_right = msg
        self.try_compute_depth()

    def try_compute_depth(self):
        """Compute disparity if both images are available."""
        if self.latest_left is None or self.latest_right is None:
            return
        # TODO: SGM computation via IVE hardware or OpenCV
        pass
