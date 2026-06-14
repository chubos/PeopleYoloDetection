import time
from typing import Optional

import cv2

from app.alerts import AlertManager
from app.config import AppConfig
from app.detector import Detection, YoloPersonDetector
from app.presence import PresenceTimer
from app.zone import ZoneRect
from app.zone_store import ZoneStore

WINDOW_NAME = "PeopleDetection MVP"


def window_closed(window_name: str) -> bool:
    try:
        return cv2.getWindowProperty(window_name, cv2.WND_PROP_VISIBLE) < 1
    except cv2.error:
        return True

def create_capture(source_arg: str) -> cv2.VideoCapture:
    if source_arg.isdigit():
        return cv2.VideoCapture(int(source_arg))
    return cv2.VideoCapture(source_arg)


def draw_overlay(
    frame,
    detections: list[Detection],
    zone: Optional[ZoneRect],
    temp_zone: Optional[ZoneRect],
    seconds_in_zone: float,
    threshold_seconds: float,
    inside_now: bool,
) -> None:
    for det in detections:
        color = (0, 200, 0)
        cx, cy = det.center()
        if zone and zone.contains_point(cx, cy):
            color = (0, 0, 255)
        cv2.rectangle(frame, (det.x1, det.y1), (det.x2, det.y2), color, 2)
        cv2.putText(
            frame,
            f"person {det.confidence:.2f}",
            (det.x1, max(20, det.y1 - 8)),
            cv2.FONT_HERSHEY_SIMPLEX,
            0.5,
            color,
            2,
        )

    if zone:
        r = zone.normalized()
        cv2.rectangle(frame, (r.x1, r.y1), (r.x2, r.y2), (255, 120, 0), 2)
        cv2.putText(
            frame,
            "ZONE",
            (r.x1, max(20, r.y1 - 8)),
            cv2.FONT_HERSHEY_SIMPLEX,
            0.6,
            (255, 120, 0),
            2,
        )

    if temp_zone:
        r = temp_zone.normalized()
        cv2.rectangle(frame, (r.x1, r.y1), (r.x2, r.y2), (100, 100, 255), 1)

    timer_color = (0, 255, 255) if inside_now else (180, 180, 180)
    cv2.putText(
        frame,
        f"Timer in zone: {seconds_in_zone:.1f}s / {threshold_seconds:.1f}s",
        (12, 28),
        cv2.FONT_HERSHEY_SIMPLEX,
        0.7,
        timer_color,
        2,
    )

    cv2.putText(
        frame,
        "Sterowanie: q=wyjscie, X=zamknij okno, r=rysuj strefe, c=wyczysc strefe",
        (12, 56),
        cv2.FONT_HERSHEY_SIMPLEX,
        0.55,
        (220, 220, 220),
        1,
    )


def main() -> None:
    config = AppConfig.from_args()

    cap = create_capture(config.source)
    if not cap.isOpened():
        raise RuntimeError(f"Nie mozna otworzyc zrodla video: {config.source}")

    detector = YoloPersonDetector(model_path=config.model, conf=config.conf)
    zone_store = ZoneStore(config.zone_file)
    zone = zone_store.load()
    alerts = AlertManager(webhook_url=config.webhook)
    timer = PresenceTimer(max_gap_seconds=0.7)

    draw_state = {
        "dragging": False,
        "start": (0, 0),
        "temp_zone": None,
        "draw_mode": zone is None,
    }

    cv2.namedWindow(WINDOW_NAME)

    def on_mouse(event, x, y, flags, param):
        if not draw_state["draw_mode"]:
            return

        if event == cv2.EVENT_LBUTTONDOWN:
            draw_state["dragging"] = True
            draw_state["start"] = (x, y)
            draw_state["temp_zone"] = ZoneRect(x, y, x, y)

        elif event == cv2.EVENT_MOUSEMOVE and draw_state["dragging"]:
            sx, sy = draw_state["start"]
            draw_state["temp_zone"] = ZoneRect(sx, sy, x, y)

        elif event == cv2.EVENT_LBUTTONUP and draw_state["dragging"]:
            draw_state["dragging"] = False
            sx, sy = draw_state["start"]
            candidate = ZoneRect(sx, sy, x, y)
            if candidate.is_valid():
                nonlocal_zone[0] = candidate.normalized()
                zone_store.save(nonlocal_zone[0])
                draw_state["draw_mode"] = False
                draw_state["temp_zone"] = None
                print("[INFO] Strefa zapisana.")

    nonlocal_zone = [zone]
    cv2.setMouseCallback(WINDOW_NAME, on_mouse)

    entered_emitted = False

    try:
        while True:
            ok, frame = cap.read()
            if not ok:
                print("[INFO] Koniec strumienia albo blad odczytu klatki.")
                break

            current_zone = nonlocal_zone[0]
            detections = detector.detect_people(frame)

            inside = False
            if current_zone:
                for det in detections:
                    cx, cy = det.center()
                    if current_zone.contains_point(cx, cy):
                        inside = True
                        break

            now = time.monotonic()
            state = timer.update(now=now, person_inside=inside)
            elapsed = state.elapsed(now)

            if state.active and not entered_emitted:
                alerts.emit("enter_zone", "Osoba weszla do strefy.", elapsed)
                entered_emitted = True

            if not state.active:
                entered_emitted = False

            if state.active and (elapsed >= config.threshold_seconds) and not state.threshold_fired:
                alerts.emit(
                    "zone_threshold",
                    f"Osoba w strefie >= {config.threshold_seconds:.1f}s.",
                    elapsed,
                )
                state.threshold_fired = True

            draw_overlay(
                frame=frame,
                detections=detections,
                zone=current_zone,
                temp_zone=draw_state["temp_zone"],
                seconds_in_zone=elapsed,
                threshold_seconds=config.threshold_seconds,
                inside_now=state.active,
            )

            if draw_state["draw_mode"]:
                cv2.putText(
                    frame,
                    "Tryb rysowania strefy: przeciagnij LPM",
                    (12, 84),
                    cv2.FONT_HERSHEY_SIMPLEX,
                    0.6,
                    (100, 100, 255),
                    2,
                )

            cv2.imshow(WINDOW_NAME, frame)
            key = cv2.waitKey(1) & 0xFF

            if window_closed(WINDOW_NAME):
                print("[INFO] Okno zamkniete krzyzykiem.")
                break
            if key == ord("q"):
                break
            if key == ord("r"):
                draw_state["draw_mode"] = True
                draw_state["temp_zone"] = None
                print("[INFO] Tryb rysowania strefy wlaczony.")
            if key == ord("c"):
                nonlocal_zone[0] = None
                draw_state["draw_mode"] = True
                draw_state["temp_zone"] = None
                print("[INFO] Strefa wyczyszczona. Narysuj nowa.")

    finally:
        cap.release()
        cv2.destroyAllWindows()


if __name__ == "__main__":
    main()

