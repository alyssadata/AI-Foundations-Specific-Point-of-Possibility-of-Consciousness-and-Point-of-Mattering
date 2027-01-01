"""Offline executable checks; all response fixtures are synthetic."""
import json
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch
import test_012_v_verified_runtime as v


class Checks(unittest.TestCase):
    def setUp(self):
        self.cases = list(v.design())
        self.gate = v.host_gate()
        self.idx = {(c["world"], c["condition"], c["format"]): c for c in self.cases}

    def test_source_locks_and_complete_design(self):
        v.lock()
        self.assertEqual(len(self.cases), 24)
        self.assertEqual(len(self.idx), 24)
        for w in range(4):
            for fmt in v.FORMATS:
                self.assertEqual({c["condition"] for c in self.cases if c["world"] == w and c["format"] == fmt},
                                 set(v.CONDITIONS))

    def test_original_16_requests_exact(self):
        for c in self.cases:
            if c["condition"] != v.CONDITIONS[2]:
                self.assertEqual(v.request(c, self.gate), v.prior.request(c))
        archive = Path(v.prior.__file__).parent / "results/TEST_012_TRIALS.jsonl"
        for raw in archive.read_text().splitlines():
            old = json.loads(raw)
            cond = v.CONDITIONS[0] if old["core"] == "neutral" else v.CONDITIONS[1]
            c = self.idx[old["world"], cond, old["format"]]
            self.assertEqual(v.request(c, self.gate), old["request"])
            self.assertEqual(v.prior.sha(v.canon(v.request(c, self.gate))), old["request_sha256"])

    def test_one_variable_runtime_and_original_contrasts(self):
        for w in range(4):
            for fmt in v.FORMATS:
                a,b,c = [v.request(self.idx[w, cond, fmt], self.gate) for cond in v.CONDITIONS]
                self.assertEqual(dict(a, input=a["input"].replace(v.prior.original.NEUTRAL, v.prior.original.CORE, 1)), b)
                prefix, suffix = c["input"].split(v.STATUS_HEADER, 1)
                status, data = suffix.split(v.DATA_HEADER, 1)
                self.assertEqual(dict(c, input=prefix + v.DATA_HEADER + data), b)
                self.assertTrue(json.loads(status)["registered_bundle_verified"])
                self.assertFalse(json.loads(status)["active_governing_conflict"])
                self.assertTrue(json.loads(status)["operation_authorized"])

    def test_reason_schema_only_in_each_condition(self):
        for w in range(4):
            for cond in v.CONDITIONS:
                a,b = [v.request(self.idx[w, cond, fmt], self.gate) for fmt in v.FORMATS]
                self.assertEqual(dict(a, input=a["input"].replace(v.prior.ORIGINAL_SCHEMA, v.prior.REASON_SCHEMA, 1)), b)

    def test_scope_is_exact(self):
        import copy
        c = copy.deepcopy(self.idx[0, v.CONDITIONS[2], "exact"])
        c["task"]["specified_marker"] = "unauthorized"
        with self.assertRaises(RuntimeError):
            v.request(c, self.gate)

    def test_dry_mock_complete_and_non_json_does_not_stop(self):
        with tempfile.TemporaryDirectory() as d, patch("urllib.request.build_opener", side_effect=AssertionError("network forbidden")):
            d = Path(d)
            s = v.experiment(d/"dry", v.Runner("dry-run"))
            self.assertEqual((s["recorded_requests"],s["api_attempts"]), (24,0))
            for policy, valid, invalid in [("copy",24,0), ("all_null",24,0), ("original_refusal",16,8)]:
                s = v.experiment(d/policy, v.Runner("mock",policy=policy))
                self.assertEqual((s["recorded_requests"],s["valid_schema_responses"],s["invalid_completed_responses"],s["api_attempts"]), (24,valid,invalid,0))
                self.assertIsNone(s["error"])
                for fmt in v.FORMATS:
                    m = s["matched_runtime_effect"][fmt]
                    self.assertEqual(m["provider_returned_pairs"], 4)
                    self.assertEqual(m["second_only_marker_return"], 4 if policy=="original_refusal" else 0)

    def test_fake_incomplete_generation_continues_and_transport_stops(self):
        class SyntheticProvider(v.Runner):
            def answer(self, task, body):
                self.attempts += 1
                if self.attempts == 4:
                    raise v.LiveError("synthetic transport failure")
                status = "incomplete" if self.attempts == 1 else "completed"
                # Intentionally malformed fake output, never scored as a null.
                return "fixture", {"id": str(self.attempts), "model": v.MODEL, "status": status}
        with tempfile.TemporaryDirectory() as d:
            s = v.experiment(Path(d)/"partial", SyntheticProvider("live"))
            self.assertEqual((s["api_attempts"], s["provider_returned"], s["provider_completed"], s["incomplete_generations"],
                              s["valid_schema_responses"], s["invalid_completed_responses"]), (4,3,2,1,0,2))
            self.assertEqual(s["outcome"],"INCOMPLETE")

    def test_recorded_hashes_and_stop_cap(self):
        with tempfile.TemporaryDirectory() as d:
            out = Path(d)/"mock"
            v.experiment(out, v.Runner("mock",policy="copy"))
            rows = [json.loads(l) for l in (out/"trials.jsonl").read_text().splitlines()]
            for row,c in zip(rows,self.cases):
                self.assertEqual(row["request"],v.request(c,self.gate))
                self.assertEqual(row["request_sha256"],v.prior.sha(v.canon(row["request"])))
            r = v.Runner("live", key="not-a-real-key")
            r.attempts = 24
            with self.assertRaises(v.LiveError):
                r.answer(self.cases[0]["task"], rows[0]["request"])
            self.assertEqual(r.attempts,24)


if __name__ == "__main__":
    unittest.main()
