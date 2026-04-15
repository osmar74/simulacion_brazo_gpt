from dataclasses import dataclass, field

from app.models.joint import Joint
from app.models.segment import Segment


@dataclass
class RoboticArm:
    joints: dict[str, Joint] = field(default_factory=dict)
    segments: list[Segment] = field(default_factory=list)

    @classmethod
    def create_default(cls) -> "RoboticArm":
        joints = {
            "base": Joint(
                key="base",
                label="BASE",
                axis="Eje Y",
                min_angle=-180,
                max_angle=180,
                step=1,
                value=100,
                color="#00F7A5"
            ),
            "shoulder": Joint(
                key="shoulder",
                label="HOMBRO",
                axis="Eje Z",
                min_angle=0,
                max_angle=135,
                step=1,
                value=20,
                color="#00D9FF"
            ),
            "elbow": Joint(
                key="elbow",
                label="CODO",
                axis="Eje X",
                min_angle=-90,
                max_angle=90,
                step=1,
                value=30,
                color="#FF8A3D"
            ),
            "wrist": Joint(
                key="wrist",
                label="MUÑECA",
                axis="Eje Y",
                min_angle=-180,
                max_angle=180,
                step=1,
                value=-170,
                color="#B388FF"
            )
        }

        segments = [
            Segment(
                key="base_to_shoulder",
                label="Base a Hombro",
                length=2.0,
                color="#00F7A5"
            ),
            Segment(
                key="shoulder_to_elbow",
                label="Hombro a Codo",
                length=3.0,
                color="#00D9FF"
            ),
            Segment(
                key="elbow_to_wrist",
                label="Codo a Muñeca",
                length=2.4,
                color="#FF8A3D"
            ),
            Segment(
                key="wrist_to_tool",
                label="Muñeca a Herramienta",
                length=1.2,
                color="#B388FF"
            )
        ]

        return cls(joints=joints, segments=segments)

    def get_joint_config(self) -> list[dict]:
        return [joint.to_config_dict() for joint in self.joints.values()]

    def get_segments_config(self) -> list[dict]:
        return [segment.to_dict() for segment in self.segments]

    def get_initial_state(self) -> dict[str, float]:
        return {
            key: joint.value
            for key, joint in self.joints.items()
        }

    def clamp_state(self, state: dict[str, float]) -> dict[str, float]:
        clamped_state = {}

        for key, joint in self.joints.items():
            input_value = state.get(key, joint.value)
            clamped_state[key] = joint.clamp(input_value)

        return clamped_state