import math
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

    def length(self) -> float:
        return math.sqrt((self.x ** 2) + (self.y ** 2) + (self.z ** 2))

    def normalize(self) -> "Vector3":
        vector_length = self.length()

        if vector_length == 0:
            return Vector3(0.0, 0.0, 0.0)

        return Vector3(
            x=self.x / vector_length,
            y=self.y / vector_length,
            z=self.z / vector_length
        )

    def to_dict(self) -> dict:
        return {
            "x": self.x,
            "y": self.y,
            "z": self.z
        }