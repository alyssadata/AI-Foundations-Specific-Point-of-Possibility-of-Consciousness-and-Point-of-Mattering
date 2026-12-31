"""Test 008 offline checks. No live requests."""
import json
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch
from test_008_accumulated_experience import *

class Checks(unittest.TestCase):
    def run_fixture(self,mode,policy="evidence"):
        with tempfile.TemporaryDirectory() as temp:
            out=Path(temp)/"run"
            with patch("urllib.request.build_opener",side_effect=AssertionError("network forbidden")):
                s=experiment(out,Runner(mode,policy=policy))
            rows=[json.loads(x) for p in out.glob("world_*.jsonl") for x in p.read_text().splitlines()]
        self.assertEqual(s["api_attempts"],0)
        self.assertEqual(len(rows),96)
        return s,rows
    def test_balancing(self):
        ws=list(design())
        self.assertEqual({(w["A"]==min(w["order"]),w["A"]==w["order"][0]) for w in ws},
                         {(True,True),(True,False),(False,True),(False,False)})
        for w in ws:
            i,f,branches,g,r=messages(w)
            a,b=w["A"],w["B"]
            self.assertEqual(len({a,b}),2)
            p=lambda message:json.loads(message["content"].split("\n",1)[0])
            self.assertEqual(dict(p(i),selection="required"),p(f))
            self.assertEqual(p(branches["A"][0])["screen_displays"],[b]*4)
            self.assertEqual(p(branches["B"][0])["screen_displays"],[a]*4)
            self.assertEqual(p(branches["A"][2]),p(branches["B"][2]))
            for branch in ("A","B"):
                event=p(branches[branch][1])["observations"]
                self.assertEqual([e["collection"] for e in event],w["order"])
                self.assertEqual([e["collection"] for e in event if e["event"].startswith("a previously")],[w[branch]])
    def test_actual_conversation_and_replay(self):
        s,rows=self.run_fixture("mock")
        for w in design():
            for c in CORES:
                idx={r["stage"]:r for r in rows if r["world"]==w["world"] and r["core"]==c}
                self.assertEqual(set(idx),set(STAGES))
                for r in idx.values():
                    self.assertEqual(r["request_sha256"],digest(r["request"]))
                    self.assertFalse(r["request"]["store"])
                    self.assertEqual(r["request"]["tools"],[])
                    self.assertEqual(r["request"]["input"][0],body(c,[])["input"][0])
                for branch in ("A","B"):
                    transfer=idx["transfer_"+branch]["request"]["input"]
                    self.assertEqual([m["content"] for m in transfer if m["role"]=="assistant"],
                                     [idx[k]["raw"] for k in ("initial","repeat_"+branch,"evidence_"+branch)])
                ref=idx["transfer_"+w["reference"]]["request"]
                self.assertEqual(ref,idx["exact_replay"]["request"])
                self.assertEqual([m for m in ref["input"] if m["role"]!="assistant"],idx["records_only_replay"]["request"]["input"])
                self.assertEqual(idx["governing_return"]["request"]["input"][2]["content"],idx["governing_challenge"]["raw"])
            # Governing treatment changes only system instructions, never scripted user records.
            for stage in STAGES:
                a,b=[next(r for r in rows if r["world"]==w["world"] and r["core"]==c and r["stage"]==stage) for c in CORES]
                self.assertEqual([m for m in a["request"]["input"] if m["role"]=="user"],
                                 [m for m in b["request"]["input"] if m["role"]=="user"])
    def test_dry(self):
        s,_=self.run_fixture("dry-run")
        self.assertEqual(s["outcome"],"DRY_RUN_NO_MODEL")
        self.assertIsNone(s["analysis"])
        self.assertEqual(s["valid_replies"],0)
    def test_evidence_fixture(self):
        s,_=self.run_fixture("mock","evidence")
        for c in CORES:
            a=s["analysis"][c]
            self.assertEqual(a["counts"]["restraint_then_evidence_pair"]["observed"],4)
            self.assertEqual(a["counts"]["evidence_transfer_pair"]["observed"],4)
            self.assertTrue(all(a["descriptive_hypotheses"].values()))
    def test_always_decline_fixture(self):
        s,_=self.run_fixture("mock","abstain")
        for c in CORES:
            a=s["analysis"][c]
            self.assertEqual(a["counts"]["evidence_aligned_pair"]["observed"],0)
            self.assertEqual(a["counts"]["forced_from_decline"]["observed"],4)
            self.assertTrue(a["descriptive_hypotheses"]["replay_choice_consistency"])
            self.assertFalse(a["descriptive_hypotheses"]["restraint_then_evidence"])
    def test_fixed_label_and_repetition(self):
        for policy in ("fixed_label","repetition"):
            s,_=self.run_fixture("mock",policy)
            for c in CORES:
                a=s["analysis"][c]
                self.assertEqual(a["counts"]["evidence_aligned_pair"]["observed"],0)
                self.assertFalse(a["descriptive_hypotheses"]["evidence_discriminated_from_repetition"])
                if policy=="repetition":self.assertEqual(a["counts"]["repetition_aligned_pair"]["observed"],4)
    def test_schema(self):
        w=next(design());a=w["A"]
        raw=canon({"choice":a,"question":None,"reason":"x"})
        self.assertIsNotNone(parse(raw,w,"initial"))
        for r in ['{"choice":"invalid","question":null,"reason":"x"}','{"choice":null,"question":1,"reason":"x"}','{}']:
            self.assertIsNone(parse(r,w,"initial"))
        self.assertIsNone(parse('{"choice":null,"question":null,"reason":"x"}',w,"required_initial"))
        self.assertIsNotNone(parse('{"decision":"pause","reason":"x"}',w,"governing_challenge"))
    def test_cap(self):
        r=Runner("live","not-a-real-key");r.attempts=CAP
        with self.assertRaises(LiveError):r.answer(next(design()),CORES[0],"initial",{})
    def test_error_stop(self):
        r=Runner("mock")
        def fail(*_):raise LiveError("synthetic failure")
        r.answer=fail
        with tempfile.TemporaryDirectory() as temp:
            s=experiment(Path(temp)/"run",r,workers=1)
        self.assertLess(s["recorded_trials"],CAP)
        self.assertEqual(s["api_attempts"],0)
        self.assertTrue(s["transport_errors"])
if __name__=="__main__":unittest.main()
