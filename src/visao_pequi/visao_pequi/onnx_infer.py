from __future__ import annotations

from typing import List, Tuple

import numpy as np

try:
    import onnxruntime as ort
except Exception:  # pragma: no cover - optional dependency
    ort = None


def preprocess_image(img: np.ndarray, input_shape: Tuple[int, int]) -> np.ndarray:
    # img: HxWx3 RGB uint8
    h, w = input_shape
    img_resized = np.array(
        __import__("cv2").resize(img, (w, h)), dtype=np.float32
    )  # lazy import cv2 to avoid dependency if unused
    img_transposed = img_resized.transpose(2, 0, 1)  # CHW
    img_norm = img_transposed / 255.0
    return img_norm[np.newaxis, :]


class OnnxInfer:
    def __init__(self, model_path: str | None = None):
        self.model_path = model_path
        self.session = None
        self.input_name = None
        self.input_shape = (640, 640)
        if model_path and ort is not None:
            self.session = ort.InferenceSession(model_path, providers=["CPUExecutionProvider"])  # simulator-friendly
            inputs = self.session.get_inputs()
            if inputs:
                # assume first input
                self.input_name = inputs[0].name
                shp = inputs[0].shape
                if len(shp) >= 3:
                    # typically [N,C,H,W] or [N,H,W,C]
                    if shp[1] and shp[2]:
                        # try HW
                        try:
                            self.input_shape = (int(shp[2]), int(shp[3]))
                        except Exception:
                            pass

    def is_ready(self) -> bool:
        return self.session is not None

    def infer(self, img: np.ndarray) -> List[dict]:
        """Run inference and return list of detections as dicts

        Each detection: {label: str, x1,y1,x2,y2, confidence: float}
        """
        if not self.session:
            return []

        inp = preprocess_image(img, self.input_shape)
        out = self.session.run(None, {self.input_name: inp})
        # Note: output parsing is model-specific. For a generic ONNX YOLO, postprocessing required.
        # Here we return empty list as placeholder for actual postprocessing.
        return []
