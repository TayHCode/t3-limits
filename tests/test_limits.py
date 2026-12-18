import unittest
from datetime import datetime, timezone
from scripts.limits import report


class Limits(unittest.TestCase):
    def render(self, *windows):
        provider = dict(driver="sample", enabled=True, usageLimits=dict(windows=windows),
                        auth="private")
        return "\n".join(report(dict(providers=[provider]), datetime(2026, 1, 1, tzinfo=timezone.utc)))

    def test_pools(self):
        output = self.render(dict(id="session", usedPercent=0), dict(id="week", usedPercent=94.6))
        self.assertIn("session  100% left", output)
        self.assertIn("week  5% left", output)
        self.assertNotIn("private", output)

    def test_expired(self):
        output = self.render(dict(id="week", usedPercent=0, resetsAt="2025-12-31T19:00:00-05:00"))
        self.assertIn("expired reading", output)
        self.assertNotIn("%", output)

    def test_unknown(self):
        for value in (None, False, -1, 101, "0"):
            self.assertIn("week  unknown", self.render(dict(id="week", usedPercent=value)))

    def test_missing(self):
        self.assertIn("unavailable", self.render())

    def test_reset(self):
        output = self.render(dict(id="week", usedPercent=100, resetsAt="2026-01-02T01:00:00+01:00"))
        self.assertIn("0% left  reset 2026-01-02 00:00:00+00:00", output)
