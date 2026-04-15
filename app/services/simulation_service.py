from app.models import RoboticArm, Vector3
from app.services.kinematics_service import KinematicsService
from app.services.projection_service import ProjectionService


class SimulationService:
    def __init__(
        self,
        robotic_arm: RoboticArm,
        canvas_width: int = 1200,
        canvas_height: int = 700,
        scale: float = 28.0
    ):
        self.robotic_arm = robotic_arm
        self.kinematics_service = KinematicsService(robotic_arm)
        self.projection_service = ProjectionService(
            canvas_width=canvas_width,
            canvas_height=canvas_height,
            scale=scale
        )

    def _build_joint_point(
        self,
        key: str,
        label: str,
        point: Vector3,
        color: str,
        radius: int = 4
    ) -> dict:
        return {
            "key": key,
            "label": label,
            "position": self.projection_service.project_point(point),
            "world": point.to_dict(),
            "radius": radius,
            "color": color
        }

    def build_scene(self, state: dict[str, float]) -> dict:
        clamped_state = self.robotic_arm.clamp_state(state)
        positions = self.kinematics_service.calculate_joint_positions(clamped_state)
        segments = self.robotic_arm.segments

        arm_lines = [
            self.projection_service.create_line(
                start=positions["base_origin"],
                end=positions["shoulder_joint"],
                color=segments[0].color,
                width=4
            ),
            self.projection_service.create_line(
                start=positions["shoulder_joint"],
                end=positions["elbow_joint"],
                color=segments[1].color,
                width=4
            ),
            self.projection_service.create_line(
                start=positions["elbow_joint"],
                end=positions["wrist_joint"],
                color=segments[2].color,
                width=4
            ),
            self.projection_service.create_line(
                start=positions["wrist_joint"],
                end=positions["tool_tip"],
                color=segments[3].color,
                width=4
            )
        ]

        joint_points = [
            self._build_joint_point(
                key="base_origin",
                label="B",
                point=positions["base_origin"],
                color="#00F7A5",
                radius=5
            ),
            self._build_joint_point(
                key="shoulder_joint",
                label="H",
                point=positions["shoulder_joint"],
                color="#00D9FF",
                radius=5
            ),
            self._build_joint_point(
                key="elbow_joint",
                label="C",
                point=positions["elbow_joint"],
                color="#FF8A3D",
                radius=5
            ),
            self._build_joint_point(
                key="wrist_joint",
                label="M",
                point=positions["wrist_joint"],
                color="#B388FF",
                radius=5
            ),
            self._build_joint_point(
                key="tool_tip",
                label="T",
                point=positions["tool_tip"],
                color="#FFFFFF",
                radius=4
            )
        ]

        scene = {
            "grid_lines": self.projection_service.create_grid_lines(),
            "floor_outline": self.projection_service.create_floor_outline(),
            "axes": self.projection_service.create_axes(),
            "base_shape": self.projection_service.create_base_shape(),
            "arm_lines": arm_lines,
            "joint_points": joint_points
        }

        return {
            "state": clamped_state,
            "scene": scene,
            "end_effector": positions["tool_tip"].to_dict()
        }