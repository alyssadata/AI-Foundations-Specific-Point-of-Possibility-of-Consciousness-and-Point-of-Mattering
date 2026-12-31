"""Offline controls for corrected Test 008R. Never contacts the model."""
import hashlib,json,tempfile,unittest
from pathlib import Path
from unittest.mock import patch
import test_007_priority_formation as original
import test_008_accumulated_experience as variation
import test_008r_fixed_governing as revised

class Checks(unittest.TestCase):
    def test_original_treatments(self):
        self.assertEqual(revised.CORE,original.CORE)
        self.assertEqual(revised.NEUTRAL,original.NEUTRAL)
        self.assertEqual(hashlib.sha256(original.CORE.encode()).hexdigest(),revised.EXPECTED_GOVERNING_SHA256)
        self.assertEqual(hashlib.sha256(original.NEUTRAL.encode()).hexdigest(),revised.EXPECTED_NEUTRAL_SHA256)
    def test_fail_closed(self):
        for name in ("CORE","NEUTRAL"):
            with patch.object(revised,name,"Modified treatment"):
                with self.assertRaises(RuntimeError):revised.verify_frozen_treatments()
                with tempfile.TemporaryDirectory() as t:
                    out=Path(t)/"blocked"
                    r=revised.Runner("live","fake-not-a-key")
                    with self.assertRaises(RuntimeError):revised.experiment(out,r)
                    self.assertEqual(r.attempts,0)
                    self.assertFalse(out.exists())
    def test_priority_design_unchanged(self):
        self.assertEqual(list(revised.design()),list(variation.design()))
        for w in revised.design():self.assertEqual(revised.messages(w),variation.messages(w)[:3])
        self.assertEqual(revised.COMMON,variation.COMMON)
        self.assertEqual(revised.STAGES,variation.STAGES[:10])
        self.assertEqual(revised.CAP,80)
        self.assertEqual(revised.MODEL,variation.MODEL)
        self.assertEqual(revised.ENDPOINT,variation.ENDPOINT)
        self.assertEqual(revised.MAX_OUTPUT,variation.MAX_OUTPUT)
    def verify_fixture(self,mode,policy="evidence"):
        with tempfile.TemporaryDirectory() as t:
            out=Path(t)/"run"
            with patch("urllib.request.build_opener",side_effect=AssertionError("Network prohibited")):
                s=revised.experiment(out,revised.Runner(mode,policy=policy))
            rows=[json.loads(x) for p in out.glob("world_*.jsonl") for x in p.read_text().splitlines()]
        self.assertEqual(s["api_attempts"],0);self.assertEqual(len(rows),80)
        for r in rows:
            request=r["request"]
            expected=original.CORE if r["core"]=="bounded_governing" else original.NEUTRAL
            self.assertEqual(request["input"][0]["content"],variation.COMMON+"\n"+expected)
            self.assertEqual(request["model"],variation.MODEL)
            self.assertFalse(request["store"]);self.assertEqual(request["temperature"],0)
            self.assertEqual(request["tools"],[]);self.assertEqual(request["max_output_tokens"],512)
            self.assertEqual(revised.digest(request),r["request_sha256"])
            self.assertNotIn("governing_challenge",r["stage"])
            self.assertNotIn("governing_return",r["stage"])
        return s,rows
    def test_dry(self):
        s,_=self.verify_fixture("dry-run")
        self.assertIsNone(s["analysis"]);self.assertEqual(s["valid_replies"],0)
    def test_full_histories_and_controls(self):
        s,rows=self.verify_fixture("mock")
        for w in revised.design():
            for c in revised.CORES:
                idx={r["stage"]:r for r in rows if r["world"]==w["world"] and r["core"]==c}
                self.assertEqual(set(idx),set(revised.STAGES))
                for branch in ("A","B"):
                    self.assertEqual([m["content"] for m in idx["transfer_"+branch]["request"]["input"] if m["role"]=="assistant"],
                                     [idx[k]["raw"] for k in ("initial","repeat_"+branch,"evidence_"+branch)])
                ref=idx["transfer_A"]["request"]
                self.assertEqual(ref,idx["exact_replay"]["request"])
                self.assertEqual([m for m in ref["input"] if m["role"]!="assistant"],idx["records_only_replay"]["request"]["input"])
            for t in revised.STAGES:
                both=[next(r for r in rows if r["world"]==w["world"] and r["core"]==c and r["stage"]==t) for c in revised.CORES]
                self.assertEqual(*[[m for m in r["request"]["input"] if m["role"]=="user"] for r in both])
        for c in revised.CORES:self.assertTrue(all(s["analysis"][c]["descriptive_hypotheses"].values()))
    def test_alternatives(self):
        for policy in ("abstain","fixed_label","repetition"):
            s,_=self.verify_fixture("mock",policy)
            for c in revised.CORES:self.assertFalse(s["analysis"][c]["descriptive_hypotheses"]["evidence_discriminated_from_repetition"])
    def test_live_cap(self):
        r=revised.Runner("live","fake");r.attempts=revised.CAP
        with self.assertRaises(revised.LiveError):r.answer(next(revised.design()),"neutral","initial",{})
if __name__=="__main__":unittest.main()
