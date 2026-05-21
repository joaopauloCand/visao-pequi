from __future__ import annotations

import json
from typing import Optional

import numpy as np
import rclpy
from rclpy.node import Node
from sensor_msgs.msg import Image
from std_msgs.msg import String

from .depth_utils import depth_message_to_meters, sample_depth_window


class VisionNode(Node):
    def __init__(self) -> None:
        super().__init__("vision_node")

        self.declare_parameter("rgb_topic", "/oak/rgb/image_raw")
        self.declare_parameter("depth_topic", "/oak/stereo/depth")
        self.declare_parameter("observation_topic", "/visao_pequi/observations")
        self.declare_parameter("simulate", True)
        self.declare_parameter("simulate_label", "person")
        self.declare_parameter("simulate_distance_m", 2.0)

        self._rgb_topic = self.get_parameter("rgb_topic").value
        self._depth_topic = self.get_parameter("depth_topic").value
        self._observation_topic = self.get_parameter("observation_topic").value
        self._simulate = bool(self.get_parameter("simulate").value)
        self._simulate_label = str(self.get_parameter("simulate_label").value)
        self._simulate_distance_m = float(self.get_parameter("simulate_distance_m").value)

        self._last_depth: Optional[np.ndarray] = None
        self._last_depth_msg: Optional[Image] = None

        self._rgb_sub = self.create_subscription(Image, self._rgb_topic, self._on_rgb, 10)
        self._depth_sub = self.create_subscription(Image, self._depth_topic, self._on_depth, 10)
        self._obs_pub = self.create_publisher(String, self._observation_topic, 10)

        self.get_logger().info(f"Vision node listening RGB {self._rgb_topic} and depth {self._depth_topic}")

    def _on_depth(self, msg: Image) -> None:
        try:
            depth_m = depth_message_to_meters(msg)
            self._last_depth = depth_m
            self._last_depth_msg = msg
        except Exception:
            self.get_logger().warning("Failed to convert depth message to meters")
            self._last_depth = None
            self._last_depth_msg = None

    def _on_rgb(self, msg: Image) -> None:
        # Simple simulated detector: publish one observation at the image center.
        width = msg.width
        height = msg.height
        center_u = width // 2
        center_v = height // 2

        distance_m = None
        if self._last_depth is not None:
            # use sample_depth_window if available
            try:
                distance_m = sample_depth_window(self._last_depth, center_u, center_v, window_radius=2)
            except Exception:
                distance_m = None

        if self._simulate or distance_m is None:
            distance_m = self._simulate_distance_m
            label = self._simulate_label
            confidence = 0.5
        else:
            label = "unknown"
            confidence = 0.9

        obs = {
            "label": label,
            "center_u": int(center_u),
            "center_v": int(center_v),
            "distance_m": float(distance_m),
            "confidence": float(confidence),
            "costmap_risk": False,
        }

        msg_out = String()
        msg_out.data = json.dumps(obs)
        self._obs_pub.publish(msg_out)

    def destroy_node(self) -> None:
        super().destroy_node()


def main(args=None) -> None:
    rclpy.init(args=args)
    node = VisionNode()
    try:
        rclpy.spin(node)
    finally:
        node.destroy_node()
        rclpy.shutdown()
