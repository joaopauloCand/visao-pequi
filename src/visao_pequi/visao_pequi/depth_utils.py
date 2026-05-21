from __future__ import annotations

from typing import Optional

import numpy as np
from sensor_msgs.msg import Image


def ros_image_to_numpy(msg: Image) -> np.ndarray:
    """Convert a sensor_msgs/Image into a numpy array."""
    data = np.frombuffer(msg.data, dtype=_encoding_to_dtype(msg.encoding))

    if msg.encoding in {"mono8", "8UC1"}:
        return data.reshape((msg.height, msg.width))
    if msg.encoding in {"rgb8", "bgr8", "8UC3"}:
        return data.reshape((msg.height, msg.width, 3))
    if msg.encoding in {"16UC1", "mono16"}:
        return data.reshape((msg.height, msg.width))
    if msg.encoding in {"32FC1"}:
        return data.reshape((msg.height, msg.width))

    raise ValueError(f"Unsupported image encoding: {msg.encoding}")


def sample_depth_window(depth: np.ndarray, center_u: int, center_v: int, window_radius: int = 2) -> Optional[float]:
    """Return the median depth in meters around the target pixel."""
    if depth.ndim != 2:
        raise ValueError("Depth matrix must be 2D")

    height, width = depth.shape
    if not (0 <= center_u < width and 0 <= center_v < height):
        return None

    u_min = max(0, center_u - window_radius)
    u_max = min(width, center_u + window_radius + 1)
    v_min = max(0, center_v - window_radius)
    v_max = min(height, center_v + window_radius + 1)

    window = depth[v_min:v_max, u_min:u_max].astype(np.float32, copy=False)
    valid = window[np.isfinite(window) & (window > 0.0)]
    if valid.size == 0:
        return None

    return float(np.median(valid))


def depth_message_to_meters(msg: Image) -> np.ndarray:
    """Normalize common depth encodings to a float32 matrix in meters."""
    depth = ros_image_to_numpy(msg).astype(np.float32, copy=False)

    if msg.encoding == "16UC1":
        return depth / 1000.0
    if msg.encoding == "32FC1":
        return depth

    raise ValueError(f"Unsupported depth encoding: {msg.encoding}")


def _encoding_to_dtype(encoding: str):
    mapping = {
        "mono8": np.uint8,
        "8UC1": np.uint8,
        "rgb8": np.uint8,
        "bgr8": np.uint8,
        "8UC3": np.uint8,
        "16UC1": np.uint16,
        "mono16": np.uint16,
        "32FC1": np.float32,
    }
    if encoding not in mapping:
        raise ValueError(f"Unsupported image encoding: {encoding}")
    return mapping[encoding]
