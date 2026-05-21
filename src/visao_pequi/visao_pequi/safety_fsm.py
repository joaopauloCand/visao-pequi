from __future__ import annotations

import json
from enum import Enum

import rclpy
from geometry_msgs.msg import Twist
from rclpy.node import Node
from std_msgs.msg import Bool, String

from .observation import Observation


class SafetyState(str, Enum):
    NORMAL = "normal"
    PERSON_STOP = "person_stop"
    OBSTACLE_STOP = "obstacle_stop"


class SafetyFsmNode(Node):
    """Minimal safety FSM driven by JSON observations."""

    def __init__(self) -> None:
        super().__init__("safety_fsm")

        self.declare_parameter("observation_topic", "/visao_pequi/observations")
        self.declare_parameter("cmd_vel_topic", "/cmd_vel")
        self.declare_parameter("siren_topic", "/iot_siren")
        self.declare_parameter("person_stop_distance_m", 1.5)
        self.declare_parameter("obstacle_stop_distance_m", 1.0)

        self._observation_topic = self.get_parameter("observation_topic").value
        self._person_stop_distance_m = float(self.get_parameter("person_stop_distance_m").value)
        self._obstacle_stop_distance_m = float(self.get_parameter("obstacle_stop_distance_m").value)

        self._cmd_vel_pub = self.create_publisher(Twist, self.get_parameter("cmd_vel_topic").value, 10)
        self._siren_pub = self.create_publisher(Bool, self.get_parameter("siren_topic").value, 10)
        self._observation_sub = self.create_subscription(String, self._observation_topic, self._on_observation, 10)

        self._state = SafetyState.NORMAL
        self.get_logger().info(f"Listening to observations on {self._observation_topic}")

    def _on_observation(self, msg: String) -> None:
        observation = self._parse_observation(msg.data)
        if observation is None:
            return

        new_state = self._evaluate_state(observation)
        if new_state != self._state:
            self.get_logger().info(f"FSM transition: {self._state} -> {new_state}")
            self._state = new_state

        self._publish_actions(new_state)

    def _parse_observation(self, payload: str) -> Observation | None:
        try:
            data = json.loads(payload)
            return Observation(
                label=str(data["label"]),
                center_u=int(data["center_u"]),
                center_v=int(data["center_v"]),
                distance_m=float(data["distance_m"]),
                confidence=float(data.get("confidence", 1.0)),
                costmap_risk=bool(data.get("costmap_risk", False)),
            )
        except (KeyError, TypeError, ValueError, json.JSONDecodeError) as exc:
            self.get_logger().warning(f"Ignoring malformed observation: {exc}")
            return None

    def _evaluate_state(self, observation: Observation) -> SafetyState:
        label = observation.label.lower()
        if label == "person" and observation.distance_m <= self._person_stop_distance_m:
            return SafetyState.PERSON_STOP

        if label in {"box", "caixa", "pallet"} and observation.costmap_risk:
            if observation.distance_m <= self._obstacle_stop_distance_m:
                return SafetyState.OBSTACLE_STOP

        return SafetyState.NORMAL

    def _publish_actions(self, state: SafetyState) -> None:
        twist = Twist()
        siren = Bool()

        if state in {SafetyState.PERSON_STOP, SafetyState.OBSTACLE_STOP}:
            twist.linear.x = 0.0
            twist.angular.z = 0.0
            siren.data = True
        else:
            siren.data = False

        self._cmd_vel_pub.publish(twist)
        self._siren_pub.publish(siren)


def main(args=None) -> None:
    rclpy.init(args=args)
    node = SafetyFsmNode()
    try:
        rclpy.spin(node)
    finally:
        node.destroy_node()
        rclpy.shutdown()
