import math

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

    def _create_shadow_lines(
        self,
        projection_service: ProjectionService,
        positions: dict[str, Vector3]
    ) -> list[dict]:
        shadow_offset = Vector3(0.0, 0.0, -0.06)

        pairs = [
            ("base_origin", "shoulder_joint"),
            ("shoulder_joint", "elbow_joint"),
            ("elbow_joint", "wrist_joint"),
            ("wrist_joint", "tool_tip")
        ]

        shadow_lines = []

        for start_key, end_key in pairs:
            shadow_lines.append(
                projection_service.create_line(
                    start=positions[start_key].add(shadow_offset),
                    end=positions[end_key].add(shadow_offset),
                    color="rgba(0, 0, 0, 0.35)",
                    width=8
                )
            )

        return shadow_lines

    def _create_joint_rings(
        self,
        projection_service: ProjectionService,
        positions: dict[str, Vector3]
    ) -> list[dict]:
        return [
            projection_service.create_joint_ring(
                center=positions["shoulder_joint"],
                radius=0.22,
                color="#00D9FF",
                width=2
            ),
            projection_service.create_joint_ring(
                center=positions["elbow_joint"],
                radius=0.20,
                color="#FF8A3D",
                width=2
            ),
            projection_service.create_joint_ring(
                center=positions["wrist_joint"],
                radius=0.16,
                color="#B388FF",
                width=2
            )
        ]

    def _create_tool_lines(
        self,
        projection_service: ProjectionService,
        wrist_joint: Vector3,
        tool_tip: Vector3
    ) -> list[dict]:
        direction = tool_tip.subtract(wrist_joint).normalize()

        if direction.length() == 0:
            direction = Vector3(1.0, 0.0, 0.0)

        lateral = Vector3(-direction.y, direction.x, 0.0).normalize()

        if lateral.length() == 0:
            lateral = Vector3(0.0, 1.0, 0.0)

        claw_base_center = tool_tip.subtract(direction.scale(0.24))
        left_base = claw_base_center.add(lateral.scale(0.12))
        right_base = claw_base_center.subtract(lateral.scale(0.12))

        lift = Vector3(0.0, 0.0, 0.08)
        left_tip = tool_tip.add(lateral.scale(0.18)).add(lift)
        right_tip = tool_tip.subtract(lateral.scale(0.18)).add(lift)

        return [
            projection_service.create_line(
                start=wrist_joint,
                end=claw_base_center,
                color="#D8DDE7",
                width=3
            ),
            projection_service.create_line(
                start=left_base,
                end=left_tip,
                color="#FFFFFF",
                width=2.5
            ),
            projection_service.create_line(
                start=right_base,
                end=right_tip,
                color="#FFFFFF",
                width=2.5
            ),
            projection_service.create_line(
                start=left_base,
                end=right_base,
                color="#C8D3E0",
                width=2
            )
        ]

    def _create_base_motion_marker(
        self,
        projection_service: ProjectionService,
        base_angle_deg: float
    ) -> list[dict]:
        angle_rad = math.radians(base_angle_deg)

        direction = Vector3(
            x=math.cos(angle_rad),
            y=math.sin(angle_rad),
            z=0.0
        ).normalize()

        lateral = Vector3(
            x=-direction.y,
            y=direction.x,
            z=0.0
        ).normalize()

        marker_z = 0.03

        tail_left = Vector3(-0.42, 0.0, marker_z).add(lateral.scale(0.18))
        tail_right = Vector3(-0.42, 0.0, marker_z).subtract(lateral.scale(0.18))

        shaft_start = Vector3(0.0, 0.0, marker_z)
        shaft_end = shaft_start.add(direction.scale(0.95))

        arrow_tip = shaft_end.add(direction.scale(0.14))
        arrow_left = shaft_end.subtract(direction.scale(0.05)).add(lateral.scale(0.16))
        arrow_right = shaft_end.subtract(direction.scale(0.05)).subtract(lateral.scale(0.16))

        accent_left = Vector3(-0.10, 0.0, marker_z).add(lateral.scale(0.08))
        accent_right = Vector3(-0.10, 0.0, marker_z).subtract(lateral.scale(0.08))

        marker_lines = [
            projection_service.create_line(
                start=tail_left,
                end=tail_right,
                color="#FFE66D",
                width=3
            ),
            projection_service.create_line(
                start=shaft_start,
                end=shaft_end,
                color="#FFE66D",
                width=4
            ),
            projection_service.create_line(
                start=arrow_left,
                end=arrow_tip,
                color="#FFE66D",
                width=3
            ),
            projection_service.create_line(
                start=arrow_right,
                end=arrow_tip,
                color="#FFE66D",
                width=3
            ),
            projection_service.create_line(
                start=accent_left,
                end=accent_right,
                color="rgba(255, 230, 109, 0.65)",
                width=2
            )
        ]

        return marker_lines

    def _build_diagnostics(
        self,
        state: dict[str, float],
        positions: dict[str, Vector3],
        canvas_width: int,
        canvas_height: int,
        scale: float,
        scene_yaw_deg: float,
        scene_pitch_deg: float
    ) -> dict:
        return {
            "angles": {
                "base": round(state["base"], 2),
                "shoulder": round(state["shoulder"], 2),
                "elbow": round(state["elbow"], 2),
                "wrist": round(state["wrist"], 2)
            },
            "scene_rotation": {
                "yaw": round(scene_yaw_deg, 2),
                "pitch": round(scene_pitch_deg, 2)
            },
            "joints_world": {
                "base_origin": positions["base_origin"].to_dict(),
                "shoulder_joint": positions["shoulder_joint"].to_dict(),
                "elbow_joint": positions["elbow_joint"].to_dict(),
                "wrist_joint": positions["wrist_joint"].to_dict(),
                "tool_tip": positions["tool_tip"].to_dict()
            },
            "viewer": {
                "width": canvas_width,
                "height": canvas_height,
                "scale": scale
            },
            "segments": [
                segment.to_dict()
                for segment in self.robotic_arm.segments
            ]
        }

    def build_scene(
        self,
        state: dict[str, float],
        canvas_width: int,
        canvas_height: int,
        scale: float | None = None,
        scene_yaw_deg: float = 0.0,
        scene_pitch_deg: float = 0.0
    ) -> dict:
        active_scale = self.default_scale if scale is None else scale

        projection_service = ProjectionService(
            canvas_width=canvas_width,
            canvas_height=canvas_height,
            scale=active_scale,
            scene_yaw_deg=scene_yaw_deg,
            scene_pitch_deg=scene_pitch_deg
        )

        clamped_state = self.robotic_arm.clamp_state(state)
        positions = self.kinematics_service.calculate_joint_positions(clamped_state)
        segments = self.robotic_arm.segments

        shadow_lines = self._create_shadow_lines(
            projection_service=projection_service,
            positions=positions
        )

        arm_lines = [
            projection_service.create_line(
                start=positions["base_origin"],
                end=positions["shoulder_joint"],
                color=segments[0].color,
                width=6
            ),
            projection_service.create_line(
                start=positions["shoulder_joint"],
                end=positions["elbow_joint"],
                color=segments[1].color,
                width=6
            ),
            projection_service.create_line(
                start=positions["elbow_joint"],
                end=positions["wrist_joint"],
                color=segments[2].color,
                width=6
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
            "pedestal": projection_service.create_pedestal(),
            "base_shape": projection_service.create_base_shape(),
            "base_marker_lines": self._create_base_motion_marker(
                projection_service=projection_service,
                base_angle_deg=clamped_state["base"]
            ),
            "shadow_lines": shadow_lines,
            "arm_lines": arm_lines,
            "joint_rings": self._create_joint_rings(
                projection_service=projection_service,
                positions=positions
            ),
            "tool_lines": self._create_tool_lines(
                projection_service=projection_service,
                wrist_joint=positions["wrist_joint"],
                tool_tip=positions["tool_tip"]
            ),
            "joint_points": joint_points
        }

        diagnostics = self._build_diagnostics(
            state=clamped_state,
            positions=positions,
            canvas_width=canvas_width,
            canvas_height=canvas_height,
            scale=active_scale,
            scene_yaw_deg=scene_yaw_deg,
            scene_pitch_deg=scene_pitch_deg
        )

        return {
            "state": clamped_state,
            "scene": scene,
            "end_effector": positions["tool_tip"].to_dict(),
            "viewer": {
                "width": canvas_width,
                "height": canvas_height,
                "scale": active_scale,
                "scene_yaw": scene_yaw_deg,
                "scene_pitch": scene_pitch_deg
            },
            "diagnostics": diagnostics
        }