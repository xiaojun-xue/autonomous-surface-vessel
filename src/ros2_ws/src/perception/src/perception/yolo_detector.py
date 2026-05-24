"""
YOLOv8n object detector running on HiSilicon NPU.

Subscribes to /camera/left, publishes /detections.
In production, uses HiSilicon NNIE/NPUE SDK for INT8 inference.
This module provides the ROS2 wrapper and API.
"""
import rclpy
from rclpy.node import Node
from sensor_msgs.msg import Image
from aqua_msgs.msg import Detection as DetectionMsg


class YoloDetectorNode(Node):
    """
    ROS2 wrapper for YOLOv8n detector.

    On Hi3403V100: uses NPU for inference via HiSVP (HiSilicon Vision Platform).
    For development: runs ultralytics YOLOv8n on CPU.
    """

    def __init__(self):
        super().__init__('yolo_detector')
        self.sub = self.create_subscription(Image, '/camera/left', self.image_callback, 10)
        self.pub = self.create_publisher(DetectionMsg, '/detections', 10)

        self.model = None  # Loaded on demand
        self.declare_parameter('model_path', '/opt/aqua/models/yolov8n_aqua.onnx')
        self.declare_parameter('confidence_threshold', 0.5)
        self.declare_parameter('use_npu', True)

        # Class names trained for aquatic environment
        self.class_names = ['boat', 'buoy', 'person', 'dock', 'obstacle', 'debris']

    def load_model(self):
        """Load YOLO model (NPU or CPU)."""
        pass

    def image_callback(self, msg: Image):
        """Process incoming image and publish detections."""
        pass

    def run_inference(self, image_data) -> list:
        """Run detection on image data. Returns list of Detection objects."""
        return []
