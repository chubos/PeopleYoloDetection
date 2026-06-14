from dataclasses import dataclass
from typing import List


@dataclass
class Detection:
    x1: int
    y1: int
    x2: int
    y2: int
    confidence: float

    def center(self) -> tuple[float, float]:
        return (self.x1 + self.x2) / 2.0, (self.y1 + self.y2) / 2.0


class YoloPersonDetector:
    def __init__(self, model_path: str = "yolov8n.pt", conf: float = 0.35) -> None:
        try:
            from ultralytics import YOLO
        except ImportError as exc:
            raise RuntimeError(
                "Brak biblioteki ultralytics. Zainstaluj zaleznosci: pip install -r requirements.txt"
            ) from exc

        self.model = YOLO(model_path)
        self.conf = conf

    def detect_people(self, frame) -> List[Detection]:
        results = self.model(frame, verbose=False, conf=self.conf)
        out: list[Detection] = []

        for result in results:
            if result.boxes is None:
                continue
            for box in result.boxes:
                cls_id = int(box.cls.item())
                if cls_id != 0:
                    continue
                x1, y1, x2, y2 = box.xyxy[0].tolist()
                conf = float(box.conf.item())
                out.append(
                    Detection(
                        x1=int(x1),
                        y1=int(y1),
                        x2=int(x2),
                        y2=int(y2),
                        confidence=conf,
                    )
                )
        return out

