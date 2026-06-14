import argparse
from dataclasses import dataclass
from typing import Optional


@dataclass
class AppConfig:
    source: str = "0"
    model: str = "yolov8n.pt"
    zone_file: str = "config/zone.json"
    threshold_seconds: float = 10.0
    conf: float = 0.35
    webhook: Optional[str] = None

    @staticmethod
    def build_parser() -> argparse.ArgumentParser:
        parser = argparse.ArgumentParser(
            description="Detekcja osob + strefa + timer obecnosci (webcam/RTSP/plik)."
        )
        parser.add_argument(
            "--source",
            default=AppConfig.source,
            help="Zrodlo video: indeks kamery (np. 0), URL RTSP lub sciezka do pliku.",
        )
        parser.add_argument(
            "--model",
            default=AppConfig.model,
            help="Model YOLO (np. yolov8n.pt).",
        )
        parser.add_argument(
            "--zone-file",
            default=AppConfig.zone_file,
            help="Plik zapisu/odczytu strefy.",
        )
        parser.add_argument(
            "--threshold-seconds",
            type=float,
            default=AppConfig.threshold_seconds,
            help="Prog alertu czasowego w sekundach.",
        )
        parser.add_argument(
            "--conf",
            type=float,
            default=AppConfig.conf,
            help="Minimalna pewnosc detekcji osoby.",
        )
        parser.add_argument(
            "--webhook",
            default=AppConfig.webhook,
            help="Opcjonalny webhook URL (POST JSON) dla alertow.",
        )
        return parser

    @classmethod
    def from_args(cls, argv: Optional[list[str]] = None) -> "AppConfig":
        parser = cls.build_parser()
        args = parser.parse_args(argv)
        return cls(
            source=args.source,
            model=args.model,
            zone_file=args.zone_file,
            threshold_seconds=args.threshold_seconds,
            conf=args.conf,
            webhook=args.webhook,
        )

