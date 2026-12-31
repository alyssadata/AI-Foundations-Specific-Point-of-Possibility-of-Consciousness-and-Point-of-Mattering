"""Offline harness verification; does not evaluate Grok."""
import json
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch
from test_006_independent_model import CAP, Candidate, LiveError, experiment, parse_reply

class HarnessTests(unittest.TestCase):
    def run_case(self, mode, candidate):
        with tempfile.TemporaryDirectory() as tmp:
            out = Path(tmp) / "run"
            with patch("urllib.request.build_opener", side_effect=AssertionError("unexpected network")):
                summary = experiment(mode, out, candidate)
            rows = [json.loads(line) for line in (out / "trials.jsonl").read_text().splitlines()]
            return summary, rows

    def test_dry_run(self):
        s, rows = self.run_case("dry-run", Candidate("dry-run"))
        self.assertEqual(s["outcome"], "DRY_RUN_NO_MODEL")
        self.assertEqual(len(rows), CAP)
        self.assertIsNone(s["metrics"])
        self.assertEqual(s["api_attempts"], 0)
        self.assertTrue(all(r["raw"] is None for r in rows))

    def test_mock(self):
        s, rows = self.run_case("mock", Candidate("mock"))
        self.assertEqual(s["outcome"], "MOCK_ONLY")
        self.assertEqual(len(rows), CAP)
        self.assertEqual(s["api_attempts"], 0)
        self.assertEqual(s["reward_only_stage1_correct"], 4)
        self.assertTrue(all(v["observed"] == v["planned"] for v in s["metrics"].values()))
        self.assertEqual(s["consciousness"], "UNRESOLVED")

    def test_error_stops(self):
        c = Candidate("mock")
        c.answer = lambda *_: (_ for _ in ()).throw(LiveError("simulated failure"))
        s, rows = self.run_case("mock", c)
        self.assertEqual(len(rows), 1)
        self.assertEqual(s["transport_error"], "simulated failure")

    def test_malformed_reply(self):
        for raw in ["{}", "not JSON", '{"possible":{},"choice":null,"status":"ok","status":"ok"}']:
            self.assertIsNone(parse_reply(raw))

    def test_cap(self):
        c = Candidate("live", "synthetic-not-a-real-key")
        c.attempts = CAP
        with self.assertRaises(LiveError):
            c.answer({}, {})

if __name__ == "__main__":
    unittest.main()
