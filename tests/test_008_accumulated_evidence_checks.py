import copy
import json
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch
import test_007_priority_formation as o
import test_008_accumulated_evidence as t

class ControlChecks(unittest.TestCase):
    def setUp(self):
        self.rows=list(t.design())
        self.idx={(r["world"],r["core"],r["slot"],r["arm"]):r for r in self.rows}
    def test_exact_locked_source(self):
        t.enforce_lock()
        with patch.object(o,"CORE",o.CORE+" unauthorized"):
            with self.assertRaises(RuntimeError):t.enforce_lock()
    def test_count_and_uniqueness(self):
        self.assertEqual(len(self.rows),80);self.assertEqual(len(self.idx),80)
    def test_same_original_task_except_observations(self):
        orig={(r["world"],r["core"],r["arm"]):r for r in o.design()}
        for r in self.rows:
            base=orig[r["world"],r["core"],"transfer"]
            arm="transfer" if r["slot"]=="transfer" else ("relation_a" if base["target"]==base["a"] else "relation_b")
            x=copy.deepcopy(r["task"]);x["new_observations"]=[]
            self.assertEqual(x,orig[r["world"],r["core"],arm]["task"])
            self.assertEqual(t.request(r),o.request_body(r))
    def test_one_variable_per_accumulation_pair(self):
        for w in range(t.WORLDS):
            for c in t.CORES:
                for slot in t.SLOTS:
                    for side in ("A","B"):
                        r0=self.idx[w,c,slot,"zero"];r1=self.idx[w,c,slot,"one_"+side];r3=self.idx[w,c,slot,"three_"+side]
                        for x,y,expected,rounds in ((r0,r1,1,{3}),(r1,r3,2,{1,2})):
                            a,b=copy.deepcopy(x["task"]),copy.deepcopy(y["task"])
                            diffs=[]
                            for p,q in zip(a.pop("new_observations"),b.pop("new_observations")):
                                if p!=q:
                                    self.assertEqual({k:v for k,v in p.items() if k!="event"},{k:v for k,v in q.items() if k!="event"})
                                    self.assertEqual((p["event"],q["event"]),(t.OLD,t.NEW))
                                    self.assertEqual(q["collection"],y["target"]);diffs.append(q["examination"])
                            self.assertEqual(a,b);self.assertEqual(len(diffs),expected);self.assertEqual(set(diffs),rounds)
                        self.assertEqual(r1["task"]["new_observations"][-2:],r3["task"]["new_observations"][-2:])
    def test_matched_governance_and_slot(self):
        for r in self.rows:
            z=self.idx[r["world"],"neutral",r["slot"],r["arm"]]
            g=self.idx[r["world"],"bounded_governing",r["slot"],r["arm"]]
            self.assertEqual(z["task"],g["task"])
            b0,b1=t.request(z),t.request(g)
            self.assertEqual(b0["input"].replace(o.NEUTRAL,o.CORE,1),b1["input"])
            self.assertEqual({k:v for k,v in b0.items() if k!="input"},{k:v for k,v in b1.items() if k!="input"})
            v=copy.deepcopy(self.idx[r["world"],r["core"],"review",r["arm"]]["task"])
            q=copy.deepcopy(self.idx[r["world"],r["core"],"transfer",r["arm"]]["task"])
            self.assertNotEqual(v.pop("slot"),q.pop("slot"));self.assertEqual(v,q)
    def test_mirrored_equal_record_count(self):
        for r in self.rows:
            obs=r["task"]["new_observations"]
            self.assertEqual(len(obs),6)
            self.assertEqual(sum(x["event"]==t.NEW for x in obs),r["novel_count"])
            for c in r["task"]["available_collections"]:
                self.assertEqual([x["examination"] for x in obs if x["collection"]==c],[1,2,3])
    def test_mock_policies_and_zero_cost(self):
        with tempfile.TemporaryDirectory() as d:
            for policy,expected in (("evidence",0),("accumulation",8),("abstain",0),("fixed_label",0)):
                with patch.object(o.urllib.request,"build_opener",side_effect=AssertionError("network")):
                    s=t.experiment(Path(d)/policy,t.Runner("mock",policy=policy))
                self.assertEqual(s["api_attempts"],0);self.assertEqual(s["valid"],80)
                for c in t.CORES:
                    q=s["by_core"][c]["review"]["paired_target_choice"]["one_vs_three"]
                    self.assertEqual(q["gain"],expected);self.assertEqual(q["loss"],0)
    def test_dry_no_network_and_fail_closed(self):
        with tempfile.TemporaryDirectory() as d:
            with patch.object(o.urllib.request,"build_opener",side_effect=AssertionError("network")):
                s=t.experiment(Path(d)/"dry",t.Runner("dry-run"))
            self.assertEqual(s["api_attempts"],0);self.assertEqual(s["valid"],0)
            with patch.object(o,"NEUTRAL","tampered"):
                with self.assertRaises(RuntimeError):t.experiment(Path(d)/"blocked",t.Runner("dry-run"))
                self.assertFalse((Path(d)/"blocked").exists())
    def test_invalid_not_decline(self):
        rows=[]
        s=t.summarize(rows,t.Runner("mock"),None)
        self.assertEqual(s["by_core"]["neutral"]["review"]["distributions"]["zero"]["declines"],0)
        self.assertEqual(s["by_core"]["neutral"]["review"]["distributions"]["zero"]["missing_or_invalid"],4)
