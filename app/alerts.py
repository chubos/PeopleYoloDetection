import json
import urllib.error
import urllib.request
from dataclasses import dataclass
from datetime import datetime
from typing import Optional


@dataclass
class AlertEvent:
    event_type: str
    message: str
    timestamp: str
    seconds_in_zone: float


class AlertManager:
    def __init__(self, webhook_url: Optional[str] = None) -> None:
        self.webhook_url = webhook_url

    def emit(self, event_type: str, message: str, seconds_in_zone: float) -> None:
        now = datetime.utcnow().isoformat() + "Z"
        event = AlertEvent(
            event_type=event_type,
            message=message,
            timestamp=now,
            seconds_in_zone=seconds_in_zone,
        )
        print(f"[{event.timestamp}] [{event.event_type}] {event.message}")
        if self.webhook_url:
            self._post_webhook(event)

    def _post_webhook(self, event: AlertEvent) -> None:
        payload = json.dumps(
            {
                "type": event.event_type,
                "message": event.message,
                "timestamp": event.timestamp,
                "seconds_in_zone": round(event.seconds_in_zone, 2),
            }
        ).encode("utf-8")

        req = urllib.request.Request(
            self.webhook_url,
            data=payload,
            headers={"Content-Type": "application/json"},
            method="POST",
        )
        try:
            with urllib.request.urlopen(req, timeout=3):
                pass
        except (urllib.error.URLError, TimeoutError) as exc:
            print(f"[WARN] Webhook error: {exc}")

