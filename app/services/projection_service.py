import math

from app.models import Vector3


class ProjectionService:
    def __init__(
        self,
        canvas_width: int,
        canvas_height: int,
        scale: float = 28.0,
        scene_yaw_deg: float = 0.0,
        scene_pitch_deg: float = 0.0
    ):
        self.canvas_width = canvas_width
        self.canvas_height = canvas_height
        self.scale = scale
        self.scene_yaw_deg = scene_yaw_deg
        self.scene_pitch_deg = scene_pitch_deg
        self.origin_x = canvas_width / 2
        self.origin_y = canvas_height / 2 + 40

    @staticmethod
    def _deg_to_rad(angle_deg: float) -> float:
        return math.radians(angle_deg)

    def _rotate_z(self, point: Vector3, angle_rad: float) -> Vector3:
        cos_a = math.cos(angle_rad)
        sin_a = math.sin(angle_rad)

        return Vector3(
            x=(point.x * cos_a) - (point.y * sin_a),
            y=(point.x * sin_a) + (point.y * cos_a),
            z=point.z
        )

    def _rotate_x(self, point: Vector3, angle_rad: float) -> Vector3:
        cos_a = math.cos(angle_rad)
        sin_a = math.sin(angle_rad)

        return Vector3(
            x=point.x,
            y=(point.y * cos_a) - (point.z * sin_a),
            z=(point.y * sin_a) + (point.z * cos_a)
        )

    def transform_point(self, point: Vector3) -> Vector3:
        transformed = point

        if self.scene_yaw_deg != 0:
            transformed = self._rotate_z(
                transformed,
                self._deg_to_rad(self.scene_yaw_deg)
            )

        if self.scene_pitch_deg != 0:
            transformed = self._rotate_x(
                transformed,
                self._deg_to_rad(self.scene_pitch_deg)
            )

        return transformed

    def project_point(self, point: Vector3) -> dict[str, float]:
        transformed = self.transform_point(point)

        screen_x = self.origin_x + (transformed.x - transformed.y) * self.scale
        screen_y = self.origin_y + (transformed.x + transformed.y) * self.scale * 0.5 - transformed.z * self.scale

        return {
            "x": round(screen_x, 2),
            "y": round(screen_y, 2)
        }

    def create_line(
        self,
        start: Vector3,
        end: Vector3,
        color: str,
        width: float = 1.0
    ) -> dict:
        return {
            "start": self.project_point(start),
            "end": self.project_point(end),
            "color": color,
            "width": width
        }

    def create_polyline_from_points(
        self,
        points: list[Vector3],
        color: str,
        width: float = 1.0,
        closed: bool = False
    ) -> dict:
        return {
            "points": [self.project_point(point) for point in points],
            "color": color,
            "width": width,
            "closed": closed
        }

    def create_grid_lines(
        self,
        grid_min: int = -10,
        grid_max: int = 10
    ) -> list[dict]:
        lines = []

        for x_value in range(grid_min, grid_max + 1):
            start = Vector3(float(x_value), float(grid_min), 0.0)
            end = Vector3(float(x_value), float(grid_max), 0.0)
            lines.append(
                self.create_line(
                    start=start,
                    end=end,
                    color="rgba(70, 110, 160, 0.22)",
                    width=1
                )
            )

        for y_value in range(grid_min, grid_max + 1):
            start = Vector3(float(grid_min), float(y_value), 0.0)
            end = Vector3(float(grid_max), float(y_value), 0.0)
            lines.append(
                self.create_line(
                    start=start,
                    end=end,
                    color="rgba(70, 110, 160, 0.22)",
                    width=1
                )
            )

        return lines

    def create_floor_outline(
        self,
        grid_min: int = -10,
        grid_max: int = 10
    ) -> dict:
        points = [
            Vector3(float(grid_min), float(grid_min), 0.0),
            Vector3(float(grid_max), float(grid_min), 0.0),
            Vector3(float(grid_max), float(grid_max), 0.0),
            Vector3(float(grid_min), float(grid_max), 0.0)
        ]

        return self.create_polyline_from_points(
            points=points,
            color="rgba(0, 217, 255, 0.18)",
            width=1.5,
            closed=True
        )

    def create_axes(self) -> list[dict]:
        axes_data = [
            (Vector3(0.0, 0.0, 0.0), Vector3(8.0, 0.0, 0.0), "#ff3b3b", "X"),
            (Vector3(0.0, 0.0, 0.0), Vector3(-8.0, 0.0, 0.0), "#ff3b3b", "-X"),
            (Vector3(0.0, 0.0, 0.0), Vector3(0.0, 8.0, 0.0), "#00f7a5", "Y"),
            (Vector3(0.0, 0.0, 0.0), Vector3(0.0, -8.0, 0.0), "#00f7a5", "-Y"),
            (Vector3(0.0, 0.0, 0.0), Vector3(0.0, 0.0, 7.0), "#36a3ff", "Z"),
            (Vector3(0.0, 0.0, 0.0), Vector3(0.0, 0.0, -4.0), "#36a3ff", "-Z")
        ]

        axes = []

        for start, end, color, text in axes_data:
            projected_end = self.project_point(end)

            axes.append(
                {
                    "start": self.project_point(start),
                    "end": projected_end,
                    "color": color,
                    "width": 2.5,
                    "label": {
                        "text": text,
                        "x": round(projected_end["x"] + 8, 2),
                        "y": round(projected_end["y"] + 6, 2),
                        "color": color
                    }
                }
            )

        return axes

    def create_base_shape(
        self,
        radius: float = 0.7,
        height: float = 0.5,
        samples: int = 32
    ) -> dict:
        ring_points = []

        for index in range(samples):
            angle = (2 * math.pi * index) / samples
            point = Vector3(
                x=radius * math.cos(angle),
                y=radius * math.sin(angle),
                z=0.0
            )
            ring_points.append(point)

        return {
            "ring": self.create_polyline_from_points(
                points=ring_points,
                color="#00f7a5",
                width=2,
                closed=True
            ),
            "center_line": self.create_line(
                start=Vector3(0.0, 0.0, 0.0),
                end=Vector3(0.0, 0.0, height),
                color="#00f7a5",
                width=2
            ),
            "center_point": {
                "position": self.project_point(Vector3(0.0, 0.0, 0.0)),
                "radius": 4,
                "color": "#00f7a5"
            }
        }

    def create_joint_ring(
        self,
        center: Vector3,
        radius: float,
        color: str,
        width: float = 2.0,
        samples: int = 20
    ) -> dict:
        ring_points = []

        for index in range(samples):
            angle = (2 * math.pi * index) / samples
            point = Vector3(
                x=center.x + radius * math.cos(angle),
                y=center.y + radius * math.sin(angle),
                z=center.z
            )
            ring_points.append(point)

        return self.create_polyline_from_points(
            points=ring_points,
            color=color,
            width=width,
            closed=True
        )

    def create_pedestal(
        self,
        width: float = 1.8,
        depth: float = 1.8,
        height: float = 0.35
    ) -> dict:
        top_points = [
            Vector3(-width / 2, -depth / 2, 0.0),
            Vector3(width / 2, -depth / 2, 0.0),
            Vector3(width / 2, depth / 2, 0.0),
            Vector3(-width / 2, depth / 2, 0.0)
        ]

        bottom_points = [
            Vector3(-width / 2, -depth / 2, -height),
            Vector3(width / 2, -depth / 2, -height),
            Vector3(width / 2, depth / 2, -height),
            Vector3(-width / 2, depth / 2, -height)
        ]

        edges = []

        for top_point, bottom_point in zip(top_points, bottom_points):
            edges.append(
                self.create_line(
                    start=bottom_point,
                    end=top_point,
                    color="rgba(0, 247, 165, 0.22)",
                    width=1.5
                )
            )

        return {
            "top": self.create_polyline_from_points(
                points=top_points,
                color="rgba(0, 247, 165, 0.26)",
                width=2,
                closed=True
            ),
            "bottom": self.create_polyline_from_points(
                points=bottom_points,
                color="rgba(0, 247, 165, 0.14)",
                width=1.5,
                closed=True
            ),
            "edges": edges
        }