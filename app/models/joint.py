from dataclasses import dataclass


@dataclass
class Joint:
    key: str
    label: str
    axis: str
    min_angle: float
    max_angle: float
    step: float
    value: float
    color: str

    def clamp(self, angle: float) -> float:
        if angle < self.min_angle:
            return self.min_angle

        if angle > self.max_angle:
            return self.max_angle

        return angle

    def set_value(self, angle: float) -> None:
        self.value = self.clamp(angle)

    def to_config_dict(self) -> dict:
        return {
            "key": self.key,
            "label": self.label,
            "axis": self.axis,
            "min": self.min_angle,
            "max": self.max_angle,
            "step": self.step,
            "value": self.value,
            "color": self.color
        }