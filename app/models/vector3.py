from dataclasses import dataclass


@dataclass
class Vector3:
    x: float
    y: float
    z: float

    def add(self, other: "Vector3") -> "Vector3":
        return Vector3(
            x=self.x + other.x,
            y=self.y + other.y,
            z=self.z + other.z
        )

    def subtract(self, other: "Vector3") -> "Vector3":
        return Vector3(
            x=self.x - other.x,
            y=self.y - other.y,
            z=self.z - other.z
        )

    def scale(self, factor: float) -> "Vector3":
        return Vector3(
            x=self.x * factor,
            y=self.y * factor,
            z=self.z * factor
        )

    def to_dict(self) -> dict:
        return {
            "x": self.x,
            "y": self.y,
            "z": self.z
        }