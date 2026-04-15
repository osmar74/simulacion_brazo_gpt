from dataclasses import dataclass


@dataclass
class Segment:
    key: str
    label: str
    length: float
    color: str

    def to_dict(self) -> dict:
        return {
            "key": self.key,
            "label": self.label,
            "length": self.length,
            "color": self.color
        }