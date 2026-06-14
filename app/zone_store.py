import json
from pathlib import Path
from typing import Optional

from app.zone import ZoneRect


class ZoneStore:
    def __init__(self, path: str) -> None:
        self.path = Path(path)

    def load(self) -> Optional[ZoneRect]:
        if not self.path.exists():
            return None
        data = json.loads(self.path.read_text(encoding="utf-8"))
        return ZoneRect.from_dict(data)

    def save(self, zone: ZoneRect) -> None:
        self.path.parent.mkdir(parents=True, exist_ok=True)
        self.path.write_text(
            json.dumps(zone.to_dict(), indent=2),
            encoding="utf-8",
        )

