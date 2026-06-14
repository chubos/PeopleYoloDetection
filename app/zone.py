from dataclasses import dataclass


@dataclass
class ZoneRect:
    x1: int
    y1: int
    x2: int
    y2: int

    def normalized(self) -> "ZoneRect":
        return ZoneRect(
            x1=min(self.x1, self.x2),
            y1=min(self.y1, self.y2),
            x2=max(self.x1, self.x2),
            y2=max(self.y1, self.y2),
        )

    def width(self) -> int:
        r = self.normalized()
        return max(0, r.x2 - r.x1)

    def height(self) -> int:
        r = self.normalized()
        return max(0, r.y2 - r.y1)

    def is_valid(self, min_size: int = 10) -> bool:
        return self.width() >= min_size and self.height() >= min_size

    def contains_point(self, x: float, y: float) -> bool:
        r = self.normalized()
        return r.x1 <= x <= r.x2 and r.y1 <= y <= r.y2

    def to_dict(self) -> dict:
        r = self.normalized()
        return {"x1": r.x1, "y1": r.y1, "x2": r.x2, "y2": r.y2}

    @staticmethod
    def from_dict(data: dict) -> "ZoneRect":
        return ZoneRect(
            x1=int(data["x1"]),
            y1=int(data["y1"]),
            x2=int(data["x2"]),
            y2=int(data["y2"]),
        )

