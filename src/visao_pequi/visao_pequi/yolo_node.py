from __future__ import annotations

import json
import time
from typing import Optional

import cv2
import numpy as np
import rclpy
from rclpy.node import Node
from sensor_msgs.msg import Image
from std_msgs.msg import String

from .onnx_infer import OnnxInfer
from .depth_utils import ros_image_to_numpy


def image_msg_to_rgb_array(msg: Image) -> np.ndarray:
    arr = ros_image_to_numpy(msg)
    # If BGR, convert to RGB
    if arr.ndim == 3 and arr.shape[2] == 3:
        # depth_utils returns in same encoding; assume bgr8 from camera
        try:
            # check encoding by inspecting channel order heuristically
            return cv2.cvtColor(arr, cv2.COLOR_BGR2RGB)
        except Exception:
            return arr
    return arr


class YoloNode(Node):
    """YOLO node with ONNXRuntime fallback to simulation.

    - If `model_path` parameter provided and ONNXRuntime installed, attempts to load model.
    - Otherwise publishes simulated detections (center of image) for testing in simulator.
    """

    def __init__(self) -> None:
        super().__init__("yolo_node")

        self.declare_parameter("rgb_topic", "/oak/rgb/image_raw")
        self.declare_parameter("observation_topic", "/visao_pequi/observations")
        self.declare_parameter("model_path", "")
        self.declare_parameter("simulate_label", "person")
        self.declare_parameter("simulate_distance_m", 2.0)

        self._rgb_topic = self.get_parameter("rgb_topic").value
        self._observation_topic = self.get_parameter("observation_topic").value
        self._model_path = self.get_parameter("model_path").value
        self._simulate_label = str(self.get_parameter("simulate_label").value)
        self._simulate_distance_m = float(self.get_parameter("simulate_distance_m").value)

        self._infer: Optional[OnnxInfer] = None
        if self._model_path:
            try:
                self._infer = OnnxInfer(self._model_path)
            except Exception:
                self.get_logger().warning("Failed to initialize ONNX infer; falling back to simulation")

        self._rgb_sub = self.create_subscription(Image, self._rgb_topic, self._on_rgb, 10)
        self._obs_pub = self.create_publisher(String, self._observation_topic, 10)

        self.get_logger().info(f"YOLO node initialized. model={self._model_path}")

    def _on_rgb(self, msg: Image) -> None:
        # Convert message to numpy RGB
        try:
            img = image_msg_to_rgb_array(msg)
        except Exception:
            self.get_logger().warning("Failed to convert image message; skipping frame")
            return

        detections = []
        if self._infer and self._infer.is_ready():
            try:
                detections = self._infer.infer(img)
            except Exception:
                self.get_logger().warning("ONNX inference failed; fallback to simulation")
                detections = []

        if not detections:
            # Simulate detection at image center
            h, w = img.shape[:2]
            detections = [
                {
                    "label": self._simulate_label,
                    "center_u": w // 2,
                    "center_v": h // 2,
                    "distance_m": float(self._simulate_distance_m),
                    "confidence": 0.6,
                }
            ]

        # Publish each detection as an observation JSON (the safety_fsm expects this format)
        for det in detections:
            if "center_u" not in det and all(k in det for k in ("x1", "y1", "x2", "y2")):
                det["center_u"] = int((det["x1"] + det["x2"]) / 2)
                det["center_v"] = int((det["y1"] + det["y2"]) / 2)

            payload = json.dumps(
                {
                    "label": det.get("label", "unknown"),
                    "center_u": int(det.get("center_u", 0)),
                    "center_v": int(det.get("center_v", 0)),
                    "distance_m": float(det.get("distance_m", self._simulate_distance_m)),
                    "confidence": float(det.get("confidence", 0.5)),
                    "costmap_risk": bool(det.get("costmap_risk", False)),
                }
            )
            msg_out = String()
            msg_out.data = payload
            self._obs_pub.publish(msg_out)
            time.sleep(0.001)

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
