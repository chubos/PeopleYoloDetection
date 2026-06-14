from dataclasses import dataclass


@dataclass
class PresenceState:
    active: bool = False
    entered_at: float = 0.0
    last_seen_at: float = 0.0
    threshold_fired: bool = False

    def elapsed(self, now: float) -> float:
        if not self.active:
            return 0.0
        return max(0.0, now - self.entered_at)


class PresenceTimer:
    def __init__(self, max_gap_seconds: float = 0.7) -> None:
        self.max_gap_seconds = max_gap_seconds
        self.state = PresenceState()

    def update(self, now: float, person_inside: bool) -> PresenceState:
        s = self.state

        if person_inside:
            if not s.active:
                s.active = True
                s.entered_at = now
                s.threshold_fired = False
            s.last_seen_at = now
            return s

        if s.active and (now - s.last_seen_at) > self.max_gap_seconds:
            s.active = False
            s.entered_at = 0.0
            s.last_seen_at = 0.0
            s.threshold_fired = False

        return s

