from app.models import RoboticArm, Vector3
from app.services.kinematics_service import KinematicsService
from app.services.projection_service import ProjectionService


class SimulationService:
    def __init__(
        self,
        robotic_arm: RoboticArm,
        default_scale: float = 28.0
    ):
        self.robotic_arm = robotic_arm
        self.kinematics_service = KinematicsService(robotic_arm)
        self.default_scale = default_scale

    def _build_joint_point(
        self,
        projection_service: ProjectionService,
        key: str,
        label: str,
        point: Vector3,
        color: str,
        radius: int = 4
    ) -> dict:
        return {
            "key": key,
            "label": label,
            "position": projection_service.project_point(point),
            "world": point.to_dict(),
            "radius": radius,
            "color": color
        }

    def build_scene(
        self,
        state: dict[str, float],
        canvas_width: int,
        canvas_height: int,
        scale: float | None = None
    ) -> dict:
        active_scale = self.default_scale if scale is None else scale

        projection_service = ProjectionService(
            canvas_width=canvas_width,
            canvas_height=canvas_height,
            scale=active_scale
        )

        clamped_state = self.robotic_arm.clamp_state(state)
        positions = self.kinematics_service.calculate_joint_positions(clamped_state)
        segments = self.robotic_arm.segments

        arm_lines = [
            projection_service.create_line(
                start=positions["base_origin"],
                end=positions["shoulder_joint"],
                color=segments[0].color,
                width=5
            ),
            projection_service.create_line(
                start=positions["shoulder_joint"],
                end=positions["elbow_joint"],
                color=segments[1].color,
                width=5
            ),
            projection_service.create_line(
                start=positions["elbow_joint"],
                end=positions["wrist_joint"],
                color=segments[2].color,
                width=5
            ),
            projection_service.create_line(
                start=positions["wrist_joint"],
                end=positions["tool_tip"],
                color=segments[3].color,
                width=4
            )
        ]

        joint_points = [
            self._build_joint_point(
                projection_service=projection_service,
                key="base_origin",
                label="B",
                point=positions["base_origin"],
                color="#00F7A5",
                radius=6
            ),
            self._build_joint_point(
                projection_service=projection_service,
                key="shoulder_joint",
                label="H",
                point=positions["shoulder_joint"],
                color="#00D9FF",
                radius=6
            ),
            self._build_joint_point(
                projection_service=projection_service,
                key="elbow_joint",
                label="C",
                point=positions["elbow_joint"],
                color="#FF8A3D",
                radius=6
            ),
            self._build_joint_point(
                projection_service=projection_service,
                key="wrist_joint",
                label="M",
                point=positions["wrist_joint"],
                color="#B388FF",
                radius=6
            ),
            self._build_joint_point(
                projection_service=projection_service,
                key="tool_tip",
                label="T",
                point=positions["tool_tip"],
                color="#FFFFFF",
                radius=5
            )
        ]

        scene = {
            "grid_lines": projection_service.create_grid_lines(),
            "floor_outline": projection_service.create_floor_outline(),
            "axes": projection_service.create_axes(),
            "base_shape": projection_service.create_base_shape(),
            "arm_lines": arm_lines,
            "joint_points": joint_points
        }

        return {
            "state": clamped_state,
            "scene": scene,
            "end_effector": positions["tool_tip"].to_dict(),
            "viewer": {
                "width": canvas_width,
                "height": canvas_height,
                "scale": active_scale
            }
        }