import math

from app.models import RoboticArm, Vector3


class KinematicsService:
    def __init__(self, robotic_arm: RoboticArm):
        self.robotic_arm = robotic_arm

    @staticmethod
    def deg_to_rad(angle_deg: float) -> float:
        return math.radians(angle_deg)

    def _build_link_vector(
        self,
        length: float,
        yaw_rad: float,
        pitch_rad: float
    ) -> Vector3:
        horizontal_length = length * math.cos(pitch_rad)

        return Vector3(
            x=horizontal_length * math.cos(yaw_rad),
            y=horizontal_length * math.sin(yaw_rad),
            z=length * math.sin(pitch_rad)
        )

    def calculate_joint_positions(self, state: dict[str, float]) -> dict[str, Vector3]:
        clamped_state = self.robotic_arm.clamp_state(state)
        segments = self.robotic_arm.segments

        base_height = segments[0].length
        upper_arm_length = segments[1].length
        forearm_length = segments[2].length
        tool_length = segments[3].length

        base_yaw = self.deg_to_rad(clamped_state["base"])
        shoulder_angle = self.deg_to_rad(clamped_state["shoulder"])
        elbow_angle = self.deg_to_rad(clamped_state["elbow"])
        wrist_angle = self.deg_to_rad(clamped_state["wrist"])

        base_origin = Vector3(0.0, 0.0, 0.0)
        shoulder_joint = Vector3(0.0, 0.0, base_height)

        elbow_joint = shoulder_joint.add(
            self._build_link_vector(
                length=upper_arm_length,
                yaw_rad=base_yaw,
                pitch_rad=shoulder_angle
            )
        )

        wrist_joint = elbow_joint.add(
            self._build_link_vector(
                length=forearm_length,
                yaw_rad=base_yaw,
                pitch_rad=shoulder_angle + elbow_angle
            )
        )

        tool_tip = wrist_joint.add(
            self._build_link_vector(
                length=tool_length,
                yaw_rad=base_yaw,
                pitch_rad=shoulder_angle + elbow_angle + wrist_angle
            )
        )

        return {
            "base_origin": base_origin,
            "shoulder_joint": shoulder_joint,
            "elbow_joint": elbow_joint,
            "wrist_joint": wrist_joint,
            "tool_tip": tool_tip
        }