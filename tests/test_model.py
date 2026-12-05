import importlib.util
from pathlib import Path
import unittest
from datetime import datetime, timezone

spec = importlib.util.spec_from_file_location("model", Path(__file__).parents[1] / "custom_components/blink2video/model.py")
m = importlib.util.module_from_spec(spec)
spec.loader.exec_module(m)

class StatusTests(unittest.TestCase):
    def test_observed(self):
        p = {"systems":[{"name":"Home","armed":True,"cameras":[{"name":"Camera A","online":False,"battery":"low","voltage":112,"age_seconds":62450.867},{"name":"Camera B","online":True,"battery":"ok","voltage":153,"age_seconds":5931.866}]}]}
        d = m.parse_status(p)
        bad = d[("camera","Home","Camera A")]
        good = d[("camera","Home","Camera B")]
        self.assertTrue(m.offline(bad)); self.assertTrue(m.low_battery(bad)); self.assertTrue(m.stale(bad,180))
        self.assertFalse(m.offline(good)); self.assertFalse(m.low_battery(good)); self.assertFalse(m.stale(good,180))
        self.assertEqual(good["voltage"],153)
    def test_voltage(self):
        self.assertEqual(m.voltage_volts({"voltage":153}),1.53)
        self.assertEqual(m.voltage_volts({"voltage":112}),1.12)
        for value in (None, True, 0, -1, "153", float("nan")):
            self.assertIsNone(m.voltage_volts({"voltage":value}))
        self.assertIsNone(m.voltage_volts({}))
    def test_unknown(self):
        self.assertIsNone(m.offline({})); self.assertIsNone(m.low_battery({"battery":"unknown"})); self.assertIsNone(m.stale({},180)); self.assertIsNone(m.number(True))
    def test_invalid(self):
        for p in (None, {}, {"systems":{}}, {"systems":[{"name":"Home"}]}):
            with self.assertRaises(ValueError): m.parse_status(p)
    def test_duplicates(self):
        with self.assertRaises(ValueError): m.parse_status({"systems":[{"name":"Home","cameras":[{"name":"a"},{"name":"a"}]}]})

    def test_timestamp(self):
        now = datetime(2026, 1, 1, 12, 0, tzinfo=timezone.utc)
        p = {"systems":[{"name":"System","cameras":[{"name":"Camera","age_seconds":3600.25}]}]}
        d = m.parse_status(p, now)
        self.assertEqual(d[("camera","System","Camera")]["last_reported"], datetime(2026,1,1,10,59,59,tzinfo=timezone.utc))
        for value in (None, -1, float("inf"), 1e100):
            self.assertIsNone(m.last_reported({"age_seconds":value}, now))

    def test_counts(self):
        counts = m.system_counts([{"online": True, "battery":"ok"}, {"online":False,"battery":"low"}, {}])
        self.assertEqual(counts, {"camera_count":3,"online_count":1,"offline_count":1,"unknown_connection_count":1,"low_battery_count":1,"unknown_battery_count":1})

if __name__ == "__main__": unittest.main()

