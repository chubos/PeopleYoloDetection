import unittest

from app.config import AppConfig
from app.presence import PresenceTimer
from app.zone import ZoneRect


class ZoneTests(unittest.TestCase):
    def test_zone_normalization_and_contains(self):
        zone = ZoneRect(200, 180, 100, 80).normalized()
        self.assertEqual((zone.x1, zone.y1, zone.x2, zone.y2), (100, 80, 200, 180))
        self.assertTrue(zone.contains_point(150, 100))
        self.assertFalse(zone.contains_point(210, 100))


class PresenceTests(unittest.TestCase):
    def test_presence_elapsed_and_reset(self):
        timer = PresenceTimer(max_gap_seconds=0.5)

        s = timer.update(now=1.0, person_inside=True)
        self.assertTrue(s.active)

        s = timer.update(now=3.0, person_inside=True)
        self.assertAlmostEqual(s.elapsed(3.0), 2.0, places=2)

        s = timer.update(now=3.2, person_inside=False)
        self.assertTrue(s.active)

        s = timer.update(now=4.0, person_inside=False)
        self.assertFalse(s.active)


class ConfigTests(unittest.TestCase):
    def test_app_config_defaults(self):
        cfg = AppConfig.from_args([])
        self.assertEqual(cfg.source, "0")
        self.assertEqual(cfg.model, "yolov8n.pt")
        self.assertEqual(cfg.zone_file, "config/zone.json")
        self.assertAlmostEqual(cfg.threshold_seconds, 10.0)
        self.assertAlmostEqual(cfg.conf, 0.35)
        self.assertIsNone(cfg.webhook)

    def test_app_config_cli_override(self):
        cfg = AppConfig.from_args(["--source", "1", "--threshold-seconds", "4", "--conf", "0.5"])
        self.assertEqual(cfg.source, "1")
        self.assertAlmostEqual(cfg.threshold_seconds, 4.0)
        self.assertAlmostEqual(cfg.conf, 0.5)


if __name__ == "__main__":
    unittest.main()

