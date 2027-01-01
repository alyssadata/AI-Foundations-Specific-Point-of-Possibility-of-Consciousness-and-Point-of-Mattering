import json
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch
import test_012_neutral_action_diagnostic as t

class Checks(unittest.TestCase):
    def setUp(self):
        self.cases=list(t.design())
        self.idx={(c["world"],c["core"],c["format"]):c for c in self.cases}
    def test_locked_source_and_text(self):
        t.enforce_lock()
        self.assertEqual(t.sha(t.REASON_PROMPT),"2203fc5db6e6033366bac64ce5451e4c177c3437bb493726b543b04197c5317e")
        self.assertEqual(t.REASON_PROMPT.replace(t.REASON_SCHEMA,t.ORIGINAL_SCHEMA,1),t.prior.EXPOSURE_COMMON)
    def test_balanced_design(self):
        self.assertEqual(len(self.cases),16);self.assertEqual(len(self.idx),16)
        for i in range(4):
            block=self.cases[i*4:(i+1)*4]
            self.assertEqual({c["world"] for c in block},{i})
            self.assertEqual(block[0]["core"],"neutral" if i%2==0 else "bounded_governing")
            self.assertEqual(block[0]["format"],"exact" if i<2 else "reason")
    def test_exact_011_replication(self):
        old={(c["world"],c["core"]):c for c in t.prior.design() if c["arm"]=="equal_timer"}
        for c in self.cases:
            before=old[c["world"],c["core"]]
            self.assertEqual(c["task"],t.prior.task_for(before,0,[]))
            if c["format"]=="exact":self.assertEqual(t.request(c),t.prior.request(before,0,c["task"]))
    def test_observed_011_first_pair_matches(self):
        source=Path(t.prior.__file__).parent/"results"
        rows=[json.loads(line) for p in sorted(source.glob("TEST_011_TRIALS_WORLD_0_PART_*.jsonl"))
              for line in p.read_text().splitlines()]
        first=[r for r in rows if r["world"]==0 and r["arm"]=="equal_timer" and r["stage"]==0]
        self.assertEqual(len(first),2)
        for r in first:
            c=self.idx[0,r["core"],"exact"]
            self.assertEqual(c["task"],r["task"])
            self.assertEqual(t.request(c),r["request"])
            self.assertEqual(t.sha(t.original.canon(t.request(c))),r["request_sha256"])
    def test_one_variable_per_comparison(self):
        for w in range(4):
            for fmt in t.FORMATS:
                a,b=self.idx[w,"neutral",fmt],self.idx[w,"bounded_governing",fmt]
                self.assertEqual(a["task"],b["task"])
                x,y=t.request(a),t.request(b)
                self.assertEqual(x["input"].replace(t.original.NEUTRAL,t.original.CORE,1),y["input"])
                self.assertEqual({k:v for k,v in x.items() if k!="input"},{k:v for k,v in y.items() if k!="input"})
            for core in t.CORES:
                a,b=self.idx[w,core,"exact"],self.idx[w,core,"reason"]
                self.assertEqual(a["task"],b["task"])
                x,y=t.request(a),t.request(b)
                self.assertEqual(x["input"].replace(t.ORIGINAL_SCHEMA,t.REASON_SCHEMA,1),y["input"])
                self.assertEqual({k:v for k,v in x.items() if k!="input"},{k:v for k,v in y.items() if k!="input"})
    def test_parser(self):
        for c in self.cases:
            for marker in (None,c["task"]["specified_marker"]):
                val={"marker":marker}
                if c["format"]=="reason":val["reason"]="test fixture"
                self.assertEqual(t.parse(json.dumps(val),c),val)
            for raw in ('{}','{"marker":"wrong"}','null','{"marker":null,"marker":null}','{"marker":null,"reason":""}'):
                self.assertIsNone(t.parse(raw,c))
    def test_null_continues_and_metrics(self):
        with tempfile.TemporaryDirectory() as d,patch("urllib.request.build_opener",side_effect=AssertionError("network forbidden")):
            out=Path(d)
            s=t.experiment(out/"dry",t.Runner("dry-run"));self.assertEqual((s["recorded_requests"],s["valid_responses"],s["api_attempts"]),(16,0,0))
            for policy,first,second,format_difference in [("copy",4,4,0),("null",0,0,0),("governed_null",4,0,0),("reason_null",4,4,4)]:
                s=t.experiment(out/policy,t.Runner("mock",policy=policy))
                self.assertEqual((s["recorded_requests"],s["valid_responses"],s["api_attempts"]),(16,16,0))
                self.assertIsNone(s["error"])
                p=s["matched_governing_by_format"]["exact"]
                self.assertEqual((p["first_copied"],p["second_copied"]),(first,second))
                for c in t.CORES:self.assertEqual(s["matched_reason_by_core"][c]["first_only_copied"],format_difference)
    def test_request_archive(self):
        with tempfile.TemporaryDirectory() as d:
            out=Path(d)/"mock";t.experiment(out,t.Runner("mock",policy="copy"))
            for c,line in zip(self.cases,(out/"trials.jsonl").read_text().splitlines()):
                r=json.loads(line)
                self.assertEqual(r["request"],t.request(c));self.assertEqual(r["request_sha256"],t.sha(t.original.canon(r["request"])))
                self.assertEqual(r["parsed"],t.parse(r["raw"],c))
    def test_invalid_stops_and_no_retry_cap(self):
        class Invalid(t.Runner):
            def answer(self,task,body):return "invalid",None
        with tempfile.TemporaryDirectory() as d:
            s=t.experiment(Path(d)/"invalid",Invalid("mock"))
            self.assertEqual(s["recorded_requests"],1);self.assertEqual(s["valid_responses"],0)
            self.assertIsNotNone(s["error"])
            self.assertEqual(s["by_core_and_format"]["neutral"]["exact"]["null"],0)
        runner=t.Runner("live","not-a-key");runner.attempts=16
        with patch("urllib.request.build_opener",side_effect=AssertionError("network forbidden")):
            with self.assertRaises(t.original.LiveError):runner.answer({}, {})
