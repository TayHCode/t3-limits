import unittest
import json
import subprocess


class Limits(unittest.TestCase):
    def render(self, *windows):
        provider = dict(driver="sample", enabled=True, usageLimits=dict(windows=windows),
                        auth="private")
        return subprocess.check_output([
            "node", "--input-type=module", "-e",
            """import {report} from './skills/t3-limits/limits.mjs'
            import {readFileSync} from 'node:fs'
            console.log(report(JSON.parse(readFileSync(0)), Date.UTC(2026, 0, 1)))"""
        ], input=json.dumps([provider]), text=True)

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
        self.assertIn("0% left  reset 2026-01-02T00:00:00.000Z", output)
