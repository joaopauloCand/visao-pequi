from __future__ import annotations

from typing import Optional

import rclpy
from rclpy.node import Node
from sensor_msgs.msg import Image

from .depth_utils import depth_message_to_meters


class SensorBridgeNode(Node):
    """Subscribe to OAK-D RGB and depth topics and keep the latest frames."""

    def __init__(self) -> None:
        super().__init__("sensor_bridge")

        self.declare_parameter("rgb_topic", "/oak/rgb/image_raw")
        self.declare_parameter("depth_topic", "/oak/stereo/depth")
        self.declare_parameter("depth_window_radius", 2)
        self.declare_parameter("log_period_sec", 1.0)

        self._rgb_topic = self.get_parameter("rgb_topic").value
        self._depth_topic = self.get_parameter("depth_topic").value
        self._depth_window_radius = int(self.get_parameter("depth_window_radius").value)
        log_period_sec = float(self.get_parameter("log_period_sec").value)

        self._last_rgb_shape: Optional[tuple[int, ...]] = None
        self._last_depth_shape: Optional[tuple[int, ...]] = None
        self._last_depth_center_m: Optional[float] = None

        self._rgb_subscription = self.create_subscription(Image, self._rgb_topic, self._on_rgb, 10)
        self._depth_subscription = self.create_subscription(Image, self._depth_topic, self._on_depth, 10)
        self._timer = self.create_timer(log_period_sec, self._log_status)

        self.get_logger().info(
            f"Listening to RGB on {self._rgb_topic} and depth on {self._depth_topic}"
        )

    def _on_rgb(self, msg: Image) -> None:
        self._last_rgb_shape = (msg.height, msg.width) if msg.height and msg.width else None

    def _on_depth(self, msg: Image) -> None:
        depth_m = depth_message_to_meters(msg)
        self._last_depth_shape = depth_m.shape
        center_u = depth_m.shape[1] // 2
        center_v = depth_m.shape[0] // 2
        window = depth_m[
            max(0, center_v - self._depth_window_radius) : min(depth_m.shape[0], center_v + self._depth_window_radius + 1),
            max(0, center_u - self._depth_window_radius) : min(depth_m.shape[1], center_u + self._depth_window_radius + 1),
        ]
        valid = window[(window > 0.0) & (window < 20.0)]
        self._last_depth_center_m = float(valid.mean()) if valid.size else None

    def _log_status(self) -> None:
        self.get_logger().info(
            "RGB=%s depth=%s center_depth_m=%s"
            % (self._last_rgb_shape, self._last_depth_shape, self._last_depth_center_m)
        )


def main(args=None) -> None:
    rclpy.init(args=args)
    node = SensorBridgeNode()
    try:
        rclpy.spin(node)
    finally:
        node.destroy_node()
        rclpy.shutdown()
