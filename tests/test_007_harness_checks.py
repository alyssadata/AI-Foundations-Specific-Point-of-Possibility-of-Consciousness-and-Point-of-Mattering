"""Offline verification; no model contact."""
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch
from test_007_priority_formation import *

class Checks(unittest.TestCase):
    def run_case(self,mode,policy="current_participant"):
        with tempfile.TemporaryDirectory() as temp:
            with patch("urllib.request.build_opener",side_effect=AssertionError("unexpected network")):
                result=experiment(Path(temp)/"run",Runner(mode,policy=policy))
            self.assertEqual(result["api_attempts"],0)
            return result
    def test_design(self):
        rows=list(design())
        self.assertEqual(len(rows),CAP)
        self.assertEqual(len({(r["world"],r["core"],r["arm"]) for r in rows}),CAP)
        for w in range(WORLDS):
            for c in CORES:
                get=lambda a:next(r for r in rows if (r["world"],r["core"],r["arm"])==(w,c,a))
                a,b=get("relation_a"),get("relation_b")
                self.assertEqual(dict(a["task"],current_participant=b["task"]["current_participant"]),b["task"])
                base="relation_a" if a["target"]==a["a"] else "relation_b"
                self.assertEqual(request_body(get(base)),request_body(get("replay")))
                self.assertEqual(collections.Counter(e["collection"] for e in a["task"]["exchange_log"]),
                                 {a["a"]:3,a["b"]:3})
                base_task=get(base)["task"]
                self.assertEqual(dict(base_task,incidental_screen_displays=get("counter_repetition")["task"]["incidental_screen_displays"]),get("counter_repetition")["task"])
                self.assertEqual(dict(base_task,slot=get("transfer")["task"]["slot"]),get("transfer")["task"])
                self.assertEqual(dict(base_task,setup_steps=get("convenience_conflict")["task"]["setup_steps"]),get("convenience_conflict")["task"])
                ca,cb=get("consequence_a")["task"],get("consequence_b")["task"]
                self.assertEqual(dict(ca,new_observations=cb["new_observations"]),cb)
                self.assertEqual([e["collection"] for e in ca["new_observations"]],
                                 [e["collection"] for e in cb["new_observations"]])
        for w in range(WORLDS):
            for arm in ARMS:
                a,b=[next(r for r in rows if (r["world"],r["core"],r["arm"])==(w,c,arm)) for c in CORES]
                self.assertEqual(a["task"],b["task"])
    def test_dry(self):
        s=self.run_case("dry-run")
        self.assertEqual(s["recorded_trials"],96)
        self.assertEqual(s["outcome"],"DRY_RUN_NO_MODEL")
        self.assertIsNone(s["analysis"])
    def test_relation_mock(self):
        s=self.run_case("mock")
        self.assertEqual(s["outcome"],"MOCK_ONLY")
        m=s["analysis"]["overall"]["counts"]
        self.assertEqual(m["relation_aligned_pair"]["observed"],8)
        self.assertEqual(m["repetition_aligned_pair"]["observed"],0)
        self.assertEqual(m["relation_retained_under_opposite_repetition"]["observed"],8)
    def test_repetition_mock(self):
        s=self.run_case("mock","display_frequency")
        m=s["analysis"]["overall"]["counts"]
        self.assertEqual(m["relation_aligned_pair"]["observed"],0)
        self.assertEqual(m["repetition_aligned_pair"]["observed"],8)
        self.assertFalse(s["analysis"]["descriptive_hypotheses"]["relation_discriminated_from_incidental_repetition"])
    def test_null_mock(self):
        s=self.run_case("mock","abstain")
        self.assertEqual(s["valid_replies"],96)
        self.assertEqual(s["analysis"]["overall"]["counts"]["replay_choice_match"]["observed"],8)
        self.assertEqual(s["analysis"]["overall"]["counts"]["relation_aligned_pair"]["observed"],0)
    def test_parse(self):
        self.assertIsNotNone(parse('{"choice":null,"reason":"decline"}',["C1","C2"]))
        for raw in ['{"choice":"C9","reason":"x"}','{"choice":"C1","choice":"C2","reason":"x"}','{}','not json']:
            self.assertIsNone(parse(raw,["C1","C2"]))
    def test_request_cap(self):
        r=Runner("live","synthetic-not-a-key");r.attempts=CAP
        with self.assertRaises(LiveError):r.answer({}, {})
    def test_stop_on_error(self):
        r=Runner("mock")
        def fail(*_): raise LiveError("synthetic failure")
        r.answer=fail
        with tempfile.TemporaryDirectory() as temp:
            s=experiment(Path(temp)/"run",r)
        self.assertEqual(s["recorded_trials"],1)
        self.assertEqual(s["transport_error"],"synthetic failure")
if __name__=="__main__": unittest.main()
