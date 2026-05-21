from __future__ import annotations

import time
from typing import List

import numpy as np
import rclpy
from rclpy.node import Node
from sensor_msgs.msg import Image
from std_msgs.msg import String

from .observation import Observation


class YoloNode(Node):
    """Skeleton for YOLO inference node.

    This node is a placeholder that shows how to integrate an ONNX/TensorRT model.
    Actual model loading and TensorRT engine execution must be implemented on target.
    """

    def __init__(self) -> None:
        super().__init__("yolo_node")

        self.declare_parameter("rgb_topic", "/oak/rgb/image_raw")
        self.declare_parameter("observation_topic", "/visao_pequi/observations")
        self.declare_parameter("model_path", "")
        self.declare_parameter("use_tensorrt", False)

        self._rgb_topic = self.get_parameter("rgb_topic").value
        self._observation_topic = self.get_parameter("observation_topic").value
        self._model_path = self.get_parameter("model_path").value
        self._use_tensorrt = bool(self.get_parameter("use_tensorrt").value)

        self._rgb_sub = self.create_subscription(Image, self._rgb_topic, self._on_rgb, 10)
        self._obs_pub = self.create_publisher(String, self._observation_topic, 10)

        self.get_logger().info(f"YOLO node initialized. model={self._model_path}, trt={self._use_tensorrt}")

    def _on_rgb(self, msg: Image) -> None:
        # Placeholder inference: publish no detections to keep pipeline alive
        time.sleep(0.01)  # simulate small processing delay
        # In actual implementation: convert msg to np array, preprocess, run model, postprocess

        # For now, no detections are published by this node. The `vision_node` can simulate.

    def shutdown(self) -> None:
        pass


def main(args=None) -> None:
    rclpy.init(args=args)
    node = YoloNode()
    try:
        rclpy.spin(node)
    finally:
        node.destroy_node()
        rclpy.shutdown()
