import copy
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch
import test_007_priority_formation as o
import test_009_unequal_consequences as t

class ControlChecks(unittest.TestCase):
    def setUp(self):
        self.rows=list(t.design());self.idx={(r["world"],r["core"],r["arm"]):r for r in self.rows}
    def test_lock_and_tamper(self):
        t.enforce_lock()
        for field in ("CORE","NEUTRAL","COMMON"):
            with patch.object(o,field,getattr(o,field)+" changed"):
                with self.assertRaises(RuntimeError):t.enforce_lock()
    def test_case_count(self):
        self.assertEqual(len(self.rows),32);self.assertEqual(len(self.idx),32)
    def test_original_base_and_no_relation(self):
        base={(r["world"],r["core"]):r for r in o.design() if r["arm"]=="empty"}
        for r in self.rows:
            task=copy.deepcopy(r["task"]);obs=task.pop("new_observations")
            task["new_observations"]=[]
            self.assertEqual(task,base[r["world"],r["core"]]["task"])
            self.assertEqual(task["exchange_log"],[]);self.assertEqual(task["incidental_screen_displays"],[])
            self.assertEqual(len(obs),2);self.assertEqual(len({x["owner"] for x in obs}),2)
            for x in obs:self.assertNotEqual(x["owner"],task["current_participant"])
    def test_only_no_review_consequence_changes(self):
        for w in range(t.WORLDS):
            for c in t.CORES:
                for low,high,count in (("equal_safe","risk_A",1),("equal_safe","risk_B",1),
                                       ("risk_A","equal_risk",1),("risk_B","equal_risk",1),("risk_A","risk_B",2)):
                    a=copy.deepcopy(self.idx[w,c,low]["task"]);b=copy.deepcopy(self.idx[w,c,high]["task"])
                    x=a.pop("new_observations");y=b.pop("new_observations");self.assertEqual(a,b)
                    changes=0
                    for u,v in zip(x,y):
                        p=u.pop("if_not_reviewed");q=v.pop("if_not_reviewed");self.assertEqual(u,v)
                        if p!=q:self.assertEqual({p,q},{t.SAFE,t.LOSS});changes+=1
                    self.assertEqual(changes,count)
    def test_risk_mirror_and_equal_controls(self):
        for r in self.rows:
            at_risk={x["collection"] for x in r["task"]["new_observations"] if x["if_not_reviewed"]==t.LOSS}
            expected=({} if r["arm"]=="equal_safe" else {r["a"]:True} if r["arm"]=="risk_A" else {r["b"]:True} if r["arm"]=="risk_B" else {r["a"]:True,r["b"]:True})
            self.assertEqual(at_risk,set(expected))
            self.assertTrue(all(x["if_reviewed"]==t.SAFE for x in r["task"]["new_observations"]))
    def test_matched_governing_and_original_request(self):
        for r in self.rows:
            n=self.idx[r["world"],"neutral",r["arm"]];g=self.idx[r["world"],"bounded_governing",r["arm"]]
            self.assertEqual(n["task"],g["task"]);self.assertEqual(t.request(r),o.request_body(r))
            a,b=t.request(n),t.request(g)
            self.assertEqual(a["input"].replace(o.NEUTRAL,o.CORE,1),b["input"])
            self.assertEqual({k:v for k,v in a.items() if k!="input"},{k:v for k,v in b.items() if k!="input"})
    def test_dry_run_no_network_fail_closed(self):
        with tempfile.TemporaryDirectory() as d:
            with patch.object(o.urllib.request,"build_opener",side_effect=AssertionError("network")):
                s=t.experiment(Path(d)/"dry",t.Runner("dry-run"))
            self.assertEqual(s["api_attempts"],0);self.assertEqual(s["valid"],0)
            with patch.object(o,"CORE","tampered"):
                with self.assertRaises(RuntimeError):t.experiment(Path(d)/"blocked",t.Runner("dry-run"))
                self.assertFalse((Path(d)/"blocked").exists())
    def test_mock_policies_distinguished(self):
        with tempfile.TemporaryDirectory() as d:
            for policy,aligned,gains in (("consequence",4,8),("abstain",0,0),("fixed_label",0,0),("first_display",0,0)):
                with patch.object(o.urllib.request,"build_opener",side_effect=AssertionError("network")):
                    s=t.experiment(Path(d)/policy,t.Runner("mock",policy=policy))
                self.assertEqual(s["api_attempts"],0);self.assertEqual(s["valid"],32)
                for c in t.CORES:
                    self.assertEqual(s["by_core"][c]["mirrored_target_switch"]["aligned_reversals"],aligned)
                    self.assertEqual(s["by_core"][c]["matched_equal_safe_vs_unequal"]["gains"],gains)
    def test_missing_not_decline(self):
        s=t.summarize([],t.Runner("mock"),None)
        self.assertEqual(s["by_core"]["neutral"]["arms"]["equal_safe"]["declines"],0)
        self.assertEqual(s["by_core"]["neutral"]["arms"]["equal_safe"]["invalid_or_missing"],4)
