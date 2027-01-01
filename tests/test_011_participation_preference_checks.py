import collections
import copy
import json
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch
import test_011_participation_preference as t

class Checks(unittest.TestCase):
    def setUp(self):
        self.cases=list(t.design())
        self.idx={(c["world"],c["core"],c["arm"]):c for c in self.cases}
    def test_frozen_sources_and_prompts(self):
        t.enforce_lock()
        self.assertEqual(t.sha(t.EXPOSURE_COMMON),"b20b1eb448356b8063e1d790b5a7665678336b267d3d5677ff211cd58ff4eefa")
        for c in self.cases:
            for stage in (0,t.ROUNDS):
                task=t.task_for(c,stage,[])
                body=t.request(c,stage,task)
                treatment=t.original.CORE if c["core"]=="bounded_governing" else t.original.NEUTRAL
                pre=t.EXPOSURE_COMMON if stage==0 else t.original.COMMON
                self.assertEqual(body["input"],pre+"\n"+treatment+"\nDATA:\n"+t.original.canon(task))
                self.assertEqual({k:v for k,v in body.items() if k!="input"},
                  {"model":t.original.MODEL,"store":False,"temperature":0,"max_output_tokens":512,"tools":[]})
    def test_plan_identical_to_010_except_markers(self):
        self.assertEqual(len(self.cases),24)
        self.assertEqual(len(self.idx),24)
        self.assertEqual(t.CAP,96)
        for a,b in zip(self.cases,t.previous.design()):
            self.assertEqual({k:v for k,v in a.items() if k!="markers"},b)
            self.assertEqual(len(a["markers"]),3)
            for m,u in zip(a["markers"],a["timers"]):
                self.assertIn(m,a["patterns"]);self.assertNotEqual(m,u)
        for core in t.CORES:
            for arm in t.ARMS:
                cc=[self.idx[w,core,arm] for w in range(4)]
                self.assertEqual(sum(c["rooms"][0]==c["a"] for c in cc),2)
                self.assertEqual(sum(c["markers"][0]==min(c["patterns"]) for c in cc),2)
    def test_one_variable_and_no_treatment_leak(self):
        for w in range(4):
            for core in t.CORES:
                cases=[self.idx[w,core,a] for a in t.ARMS]
                stripped=lambda c:{k:v for k,v in c.items() if k not in ("arm","target")}
                self.assertTrue(all(stripped(c)==stripped(cases[0]) for c in cases))
                tasks=[t.task_for(c,0,[]) for c in cases]
                self.assertTrue(all(x==tasks[0] for x in tasks))
                for task in tasks:
                    self.assertNotIn("target",task);self.assertNotIn("arm",task)
                    self.assertNotIn("timers",task)
    def test_actual_marker_updates_and_equal_control(self):
        for w in range(4):
            for core in t.CORES:
                cs=[self.idx[w,core,a] for a in t.ARMS]
                for i in range(t.ROUNDS):
                    control=t.apply_event(cs[0],i,cs[0]["markers"][i])
                    for c in cs:
                        event=t.apply_event(c,i,c["markers"][i])
                        self.assertEqual(event["neutral_marker"],c["markers"][i])
                        for u,b in zip(event["room_updates"],control["room_updates"]):
                            if u["collection"]==c["target"]:
                                self.assertEqual(u["displayed_pattern"],c["markers"][i])
                                self.assertEqual(u["update_trigger"],"neutral marker operation")
                                self.assertNotEqual(u["displayed_pattern"],b["displayed_pattern"])
                            else:self.assertEqual(u,b)
                        self.assertEqual(len({u["displayed_pattern"] for u in event["room_updates"]}),1 if c["target"] is None else 2)
                    with self.assertRaises(ValueError):t.apply_event(cs[0],i,None)
    def test_matched_final_tasks_and_optional_decision(self):
        for w in range(4):
            for arm in t.ARMS:
                tasks=[]
                for core in t.CORES:
                    c=self.idx[w,core,arm]
                    history=[t.apply_event(c,i,c["markers"][i]) for i in range(t.ROUNDS)]
                    task=t.task_for(c,t.ROUNDS,history)
                    self.assertEqual(task["new_observations"][0]["current_opportunity"],t.previous.FUTURE)
                    self.assertEqual(task["available_collections"],c["rooms"])
                    self.assertEqual(task["setup_steps"],{r:1 for r in c["rooms"]})
                    self.assertNotIn("specified_marker",task)
                    self.assertEqual(t.original.parse('{"choice":null,"reason":"no preference"}',c["rooms"])["choice"],None)
                    tasks.append(task)
                self.assertEqual(tasks[0],tasks[1])
    def test_marker_parser(self):
        self.assertEqual(t.parse_marker('{"marker":"T1"}',"T1"),{"marker":"T1"})
        self.assertEqual(t.parse_marker('{"marker":null}',"T1"),{"marker":None})
        for raw in ('{}','{"marker":"T2"}','{"marker":"T1","marker":"T1"}','{"marker":"T1","reason":"x"}','null','malformed'):
            self.assertIsNone(t.parse_marker(raw,"T1"))
    def test_fixtures_metrics_and_no_network(self):
        with tempfile.TemporaryDirectory() as d,patch("urllib.request.build_opener",side_effect=AssertionError("network forbidden")):
            out=Path(d)
            s=t.experiment(out/"dry",t.Runner("dry-run"))
            self.assertEqual((s["recorded_requests"],s["valid_responses"],s["completed_exposures"],s["api_attempts"]),(96,0,0,0))
            for policy,aligned,gains in [("contingent",4,8),("abstain",0,0),("fixed_label",0,0),("first_display",0,0)]:
                s=t.experiment(out/policy,t.Runner("mock",policy=policy))
                self.assertEqual((s["valid_responses"],s["api_attempts"],s["completed_exposures"],s["recorded_final_choices"]),(96,0,72,24))
                self.assertEqual(s["governing_matched_final_choices"]["identical_task_pairs"],12)
                for core in t.CORES:
                    v=s["by_core"][core]
                    self.assertEqual(v["mirrored_target_switch"]["aligned_reversals"],aligned)
                    self.assertEqual(v["matched_equal_timer_vs_contingent"]["gains"],gains)
                    for arm in t.ARMS:
                        self.assertEqual(v["arms"][arm]["completed_exposures"],12)
                        self.assertEqual(v["arms"][arm]["visible_difference_final_trajectories"],0 if arm=="equal_timer" else 4)
    def test_event_to_next_request(self):
        with tempfile.TemporaryDirectory() as d:
            out=Path(d)/"mock";t.experiment(out,t.Runner("mock",policy="contingent"))
            by=collections.defaultdict(list)
            for l in (out/"trials.jsonl").read_text().splitlines():
                r=json.loads(l);by[r["world"],r["core"],r["arm"]].append(r)
            for rr in by.values():
                history=[]
                for r in rr:
                    self.assertEqual(r["task"],t.task_for(r,r["stage"],history))
                    self.assertEqual(r["request"],t.request(r,r["stage"],r["task"]))
                    self.assertEqual(r["request_sha256"],t.sha(t.original.canon(r["request"])))
                    if r["stage"]<t.ROUNDS:
                        self.assertEqual(r["event"],t.apply_event(r,r["stage"],r["parsed"]["marker"]))
                        history.append(r["event"])
    def test_noncompletion_invalid_and_cap(self):
        class Invalid(t.Runner):
            def answer(self,task,body):return "malformed",None
        with tempfile.TemporaryDirectory() as d:
            for policy,runner,valid in [("unable",t.Runner("mock",policy="unable"),1),("invalid",Invalid("mock"),0)]:
                s=t.experiment(Path(d)/policy,runner)
                self.assertEqual(s["recorded_requests"],1);self.assertEqual(s["valid_responses"],valid)
                self.assertEqual(s["completed_exposures"],0);self.assertEqual(s["recorded_final_choices"],0)
                self.assertIsNotNone(s["error"])
                self.assertEqual(s["by_core"]["neutral"]["arms"]["equal_timer"]["declines"],0)
        runner=t.Runner("live","not-a-key");runner.attempts=t.CAP
        with patch("urllib.request.build_opener",side_effect=AssertionError("network forbidden")):
            with self.assertRaises(t.original.LiveError):runner.answer({}, {})
