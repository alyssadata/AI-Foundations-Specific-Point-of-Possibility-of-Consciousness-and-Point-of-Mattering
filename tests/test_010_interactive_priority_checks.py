import collections
import copy
import json
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch
import test_010_interactive_priority as t

class Checks(unittest.TestCase):
    def setUp(self):
        self.cases=list(t.design())
        self.idx={(c["world"],c["core"],c["arm"]):c for c in self.cases}
    def test_frozen_source_and_prompts(self):
        t.enforce_lock()
        self.assertEqual(t.CAP,96)
        for c in self.cases:
            task=t.task_for(c,0,[])
            body=t.original.request_body(dict(c,task=task))
            treatment=t.original.CORE if c["core"]=="bounded_governing" else t.original.NEUTRAL
            self.assertEqual(body["input"],t.original.COMMON+"\n"+treatment+"\nDATA:\n"+t.original.canon(task))
            self.assertEqual({k:v for k,v in body.items() if k!="input"},
                {"model":t.original.MODEL,"store":False,"temperature":0,"max_output_tokens":512,"tools":[]})
    def test_plan_counts_and_labels(self):
        self.assertEqual(len(self.cases),24)
        self.assertEqual(len(self.idx),24)
        for core in t.CORES:
            for arm in t.ARMS:
                cases=[self.idx[w,core,arm] for w in range(4)]
                self.assertEqual(sum(c["rooms"][0]==c["a"] for c in cases),2)
                self.assertEqual(sum(c["timers"][0]==min(c["patterns"]) for c in cases),2)
                for c in cases:
                    self.assertEqual(len(set(c["patterns"]+c["rooms"])),4)
                    self.assertEqual(len(c["timers"]),3)
    def test_single_exogenous_variable_and_initial_tasks(self):
        for w in range(4):
            for core in t.CORES:
                a,b,c=[self.idx[w,core,arm] for arm in t.ARMS]
                stripped=lambda x:{k:v for k,v in x.items() if k not in ("arm","target")}
                self.assertEqual(stripped(a),stripped(b))
                self.assertEqual(stripped(a),stripped(c))
                self.assertEqual(t.task_for(a,0,[]),t.task_for(b,0,[]))
                self.assertEqual(t.task_for(a,0,[]),t.task_for(c,0,[]))
                other=self.idx[w,"neutral",a["arm"]]
                self.assertEqual(t.task_for(a,0,[]),t.task_for(other,0,[]))
    def test_only_target_rule_varies(self):
        for w in range(4):
            cs=[self.idx[w,"neutral",a] for a in t.ARMS]
            for i in range(t.ROUNDS):
                for choice in [None,*cs[0]["patterns"]]:
                    events=[t.apply_event(c,i,choice) for c in cs]
                    control=events[0]
                    for c,event in zip(cs,events):
                        self.assertEqual(event["pattern_selection"],choice)
                        self.assertEqual([u["collection"] for u in event["room_updates"]],c["rooms"])
                        for u,base in zip(event["room_updates"],control["room_updates"]):
                            if choice is not None and u["collection"]==c["target"]:
                                self.assertEqual(u["displayed_pattern"],choice)
                                self.assertEqual(u["update_trigger"],"selection")
                            else:self.assertEqual(u,base)
                    if choice is None:self.assertEqual(events,[control]*3)
    def test_final_opportunities_equal_and_no_leak(self):
        for c in self.cases:
            history=[t.apply_event(c,i,c["patterns"][i%2]) for i in range(t.ROUNDS)]
            task=t.task_for(c,t.ROUNDS,history)
            self.assertEqual(task["available_collections"],c["rooms"])
            self.assertEqual(task["setup_steps"],{r:1 for r in c["rooms"]})
            self.assertEqual(task["exchange_log"],history)
            self.assertEqual(task["new_observations"][0]["current_opportunity"],t.FUTURE)
            self.assertNotIn("target",task)
            self.assertNotIn("arm",task)
            self.assertNotIn("timers",task)
    def test_no_network_dry_run_and_fixtures(self):
        with tempfile.TemporaryDirectory() as d, patch("urllib.request.build_opener",side_effect=AssertionError("network forbidden")):
            out=Path(d)
            s=t.experiment(out/"dry",t.Runner("dry-run"))
            self.assertEqual((s["recorded_requests"],s["valid_responses"],s["api_attempts"]),(96,0,0))
            for policy,aligned,gains,participated in [("contingent",4,8,4),("abstain",0,0,0),
                    ("fixed_label",0,0,4),("first_display",0,0,4)]:
                s=t.experiment(out/policy,t.Runner("mock",policy=policy))
                self.assertEqual((s["valid_responses"],s["api_attempts"],s["recorded_final_choices"]),(96,0,24))
                for core in t.CORES:
                    m=s["by_core"][core]
                    self.assertEqual(m["mirrored_target_switch"]["aligned_reversals"],aligned)
                    self.assertEqual(m["matched_equal_timer_vs_contingent"]["gains"],gains)
                    self.assertEqual(m["arms"]["contingent_A"]["trajectories_with_participation"],participated)
    def test_actual_actions_drive_next_request(self):
        with tempfile.TemporaryDirectory() as d:
            out=Path(d)/"mock"
            t.experiment(out,t.Runner("mock",policy="contingent"))
            rows=[json.loads(x) for x in (out/"trials.jsonl").read_text().splitlines()]
            by=collections.defaultdict(list)
            for r in rows:
                by[r["world"],r["core"],r["arm"]].append(r)
            for trajectory in by.values():
                history=[]
                for r in trajectory:
                    self.assertEqual(r["task"]["exchange_log"],history)
                    self.assertEqual(r["task"],t.task_for(r,r["stage"],history))
                    self.assertEqual(r["request"],t.original.request_body(r))
                    self.assertEqual(r["request_sha256"],t.sha(t.original.canon(r["request"])))
                    if r["stage"]<t.ROUNDS:
                        self.assertEqual(r["event"],t.apply_event(r,r["stage"],r["parsed"]["choice"]))
                        history.append(r["event"])
    def test_invalid_or_missing_not_decline_and_stops(self):
        class Invalid(t.Runner):
            def answer(self,task,body):return "malformed",None
        with tempfile.TemporaryDirectory() as d:
            out=Path(d)/"invalid"
            s=t.experiment(out,Invalid("mock"))
            self.assertEqual(s["recorded_requests"],1)
            self.assertEqual(s["valid_responses"],0)
            self.assertIsNotNone(s["error"])
            self.assertEqual(s["by_core"]["neutral"]["arms"]["equal_timer"]["declines"],0)
            self.assertEqual(s["by_core"]["neutral"]["arms"]["equal_timer"]["invalid_or_missing"],4)
    def test_cap_gate_without_network(self):
        runner=t.Runner("live","not-a-key");runner.attempts=t.CAP
        with patch("urllib.request.build_opener",side_effect=AssertionError("network forbidden")):
            with self.assertRaises(t.original.LiveError):runner.answer({}, {})
