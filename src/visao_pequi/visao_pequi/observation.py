from __future__ import annotations

from dataclasses import dataclass


@dataclass(slots=True)
class Observation:
    label: str
    center_u: int
    center_v: int
    distance_m: float
    confidence: float = 1.0
    costmap_risk: bool = False
