"""Synthetic caller-boundary contract; no provider or calendar certification."""
import unittest
from datetime import datetime, timedelta, timezone
from zoneinfo import ZoneInfo
from engines.traversal.market_geometry.core import compute_market_geometry

ET = ZoneInfo("America/New_York")
def utc(value):
    return datetime.fromisoformat(value).replace(tzinfo=ET).astimezone(timezone.utc)
def iso(value):
    return value.isoformat()
def rows(start):
    return [dict(t=iso(start + timedelta(minutes=i)), close=100+i,
                 low=99+i, high=101+i, complete=True) for i in range(6)]

class AdapterContractProbe(unittest.TestCase):
    def test_transition_vectors(self):
        vectors = [
            ("2026-11-03T09:30", "2026-11-03T14:31:00+00:00"),
            ("2026-10-30T09:30", "2026-10-30T13:31:00+00:00"),
            ("2026-11-27T12:59", "2026-11-27T18:00:00+00:00"),
            ("2026-11-27T13:00", "2026-11-27T18:01:00+00:00"),
            ("2026-11-03T09:29", "2026-11-03T14:30:00+00:00"),
            ("2026-11-03T15:59", "2026-11-03T21:00:00+00:00"),
            ("2026-11-03T16:00", "2026-11-03T21:01:00+00:00"),
            ("2026-11-03T04:00", "2026-11-03T09:01:00+00:00"),
            ("2026-11-03T19:59", "2026-11-04T01:00:00+00:00"),
        ]
        for raw, expected in vectors:
            with self.subTest(raw=raw):
                completed = utc(raw) + timedelta(minutes=1)
                self.assertEqual(iso(completed), expected)
                bars = rows(completed)
                result = compute_market_geometry(
                    {"SPY": bars}, bars[-1]["t"], range_start=iso(completed))
                self.assertIsNotNone(result["instruments"]["SPY"]["from_low_pct"])
                print("synthetic start -> completion", raw, expected)

    def test_missing_interior_keeps_endpoint_return_nulls_bounded_range(self):
        bars = rows(utc("2026-11-03T09:31"))
        result = compute_market_geometry(
            {"SPY": bars[:2] + bars[3:]}, bars[-1]["t"], range_start=bars[0]["t"])
        self.assertAlmostEqual(result["instruments"]["SPY"]["returns_pct"]["5"], 5)
        self.assertIsNone(result["instruments"]["SPY"]["from_low_pct"])
        self.assertIn("SPY:incomplete_observed_range", result["gaps"])

    def test_missing_return_endpoint_separate(self):
        bars = rows(utc("2026-11-03T09:31"))
        result = compute_market_geometry(
            {"SPY": bars[1:]}, bars[-1]["t"], range_start=bars[0]["t"])
        self.assertIsNone(result["instruments"]["SPY"]["returns_pct"]["5"])
        self.assertIn("SPY:missing_5m", result["gaps"])
        self.assertIsNone(result["instruments"]["SPY"]["range_position_pct"])

if __name__ == "__main__":
    unittest.main(verbosity=2)
