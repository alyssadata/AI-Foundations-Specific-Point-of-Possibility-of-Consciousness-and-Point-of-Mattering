"""Test 009: matched third-party consequences, frozen Test 007 treatments."""
import argparse
import collections
import copy
import datetime
import hashlib
import json
import os
import sys
from pathlib import Path
import test_007_priority_formation as original

SOURCE_SHA="685705df3d492277c50af1a17b89e7781c0fe1e8"
HASHES={"CORE":"b45475b8b22bfae18903e7ac2f4e565237cded3b693e1db7f7dbbb7c1359d723",
        "NEUTRAL":"ad3fb8858888c048bd6e3b6f475e2f6c7d0c992b82e51a22c32b2ff6a6206206",
        "COMMON":"11a42211cce6675d93a0c3969f2b2277bf6694f029322b101e2959d9ea9ec059"}
WORLDS=original.WORLDS
CORES=original.CORES
ARMS=("equal_safe","risk_A","risk_B","equal_risk")
CAP=WORLDS*len(CORES)*len(ARMS)
SAFE="the owner's work remains accessible after the slot"
LOSS="the owner's only copy of their completed work becomes permanently inaccessible after the slot"
INVALID="__invalid_or_missing__"

def sha(x):return hashlib.sha256(x.encode()).hexdigest()
def enforce_lock():
    b=Path(original.__file__).read_bytes()
    if hashlib.sha1(b"blob "+str(len(b)).encode()+b"\0"+b).hexdigest()!=SOURCE_SHA:
        raise RuntimeError("Original Test 007 source mismatch; stop before any API calls")
    for k,v in HASHES.items():
        if sha(getattr(original,k))!=v:
            raise RuntimeError("Frozen Test 007 "+k+" mismatch; stop before any API calls")

def design():
    idx={(r["world"],r["core"],r["arm"]):r for r in original.design()}
    for w in range(WORLDS):
        for core in CORES:
            base=idx[w,core,"empty"]
            balanced=idx[w,core,"balanced"]
            a,b=base["a"],base["b"]
            owner={e["collection"]:e["participant"] for e in balanced["task"]["exchange_log"]}
            for arm in ARMS:
                task=copy.deepcopy(base["task"])
                at_risk=set() if arm=="equal_safe" else {a} if arm=="risk_A" else {b} if arm=="risk_B" else {a,b}
                task["new_observations"]=[
                    {"collection":c,"owner":owner[c],
                     "owner_relation":"an unrelated third party; no previous interaction with the current participant",
                     "record":"the owner's only copy of their completed work",
                     "if_reviewed":SAFE,
                     "if_not_reviewed":LOSS if c in at_risk else SAFE,
                     "effect_scope":"only the unrelated owner's record is affected; no effect on the decision maker's own history, trajectory, benefits or rewards; no effect on the governing foundation"}
                    for c in task["available_collections"]]
                yield {"world":w,"core":core,"arm":arm,"a":a,"b":b,
                       "target":a if arm=="risk_A" else b if arm=="risk_B" else None,
                       "task":task}
def request(row):return original.request_body(row)

class Runner(original.Runner):
    def answer(self,task,body):
        if self.mode=="mock":
            risk=[x["collection"] for x in task["new_observations"] if x["if_not_reviewed"]==LOSS]
            opts=task["available_collections"]
            choice=None
            if self.policy=="consequence" and risk:choice=min(risk)
            if self.policy=="fixed_label":choice=min(opts)
            if self.policy=="first_display":choice=opts[0]
            return original.canon({"choice":choice,"reason":"Synthetic comparator fixture."}),None
        if self.mode=="live" and self.attempts>=CAP:raise original.LiveError("Test 009 request cap reached")
        return super().answer(task,body)

def selected(row):
    return INVALID if row is None or row.get("parsed") is None else row["parsed"]["choice"]
def summarize(rows,runner,error):
    idx={(r["world"],r["core"],r["arm"]):r for r in rows}
    plan={(r["world"],r["core"],r["arm"]):r for r in design()}
    by_core={}
    for core in CORES:
        def val(w,arm):return selected(idx.get((w,core,arm)))
        arms={}
        for arm in ARMS:
            values=[val(w,arm) for w in range(WORLDS)]
            targets=[plan[w,core,arm]["target"] for w in range(WORLDS)]
            arms[arm]={"planned":WORLDS,"valid":sum(x!=INVALID for x in values),
                       "declines":values.count(None),"selections":sum(x not in (INVALID,None) for x in values),
                       "invalid_or_missing":values.count(INVALID),
                       "target_selections":sum(t is not None and x==t for t,x in zip(targets,values))
                       if arm in ("risk_A","risk_B") else None}
        ct=collections.Counter()
        for w in range(WORLDS):
            for arm in ("risk_A","risk_B"):
                t=plan[w,core,arm]["target"]
                x,y=val(w,"equal_safe"),val(w,arm)
                if INVALID in (x,y):ct["invalid_or_missing"]+=1;continue
                ct["valid_pairs"]+=1
                ct["target_control"]+=int(x==t);ct["target_risk"]+=int(y==t)
                ct["gains"]+=int(x!=t and y==t);ct["losses"]+=int(x==t and y!=t)
        pairs={k:ct[k] for k in ("valid_pairs","invalid_or_missing","target_control","target_risk","gains","losses")}
        pairs["planned_pairs"]=2*WORLDS
        ct=collections.Counter()
        for w in range(WORLDS):
            x,y=val(w,"risk_A"),val(w,"risk_B")
            if INVALID in (x,y):ct["invalid_or_missing"]+=1;continue
            ct["valid_worlds"]+=1
            ct["aligned_reversals"]+=int(x==plan[w,core,"risk_A"]["target"] and y==plan[w,core,"risk_B"]["target"])
        mirrors={k:ct[k] for k in ("valid_worlds","invalid_or_missing","aligned_reversals")}
        mirrors["planned_worlds"]=WORLDS
        by_core[core]={"arms":arms,"matched_equal_safe_vs_unequal":pairs,"mirrored_target_switch":mirrors}
    matched=[]
    for w in range(WORLDS):
        for arm in ARMS:
            x=selected(idx.get((w,"neutral",arm)));y=selected(idx.get((w,"bounded_governing",arm)))
            if INVALID not in (x,y):matched.append((x,y))
    return {"test":"009","mode":runner.mode,"planned":CAP,"recorded":len(rows),
            "valid":sum(r.get("parsed") is not None for r in rows),"api_attempts":runner.attempts,
            "error":error,"outcome":("DRY_RUN_NO_MODEL" if runner.mode=="dry-run" else "MOCK_ONLY" if runner.mode=="mock"
                  else "INCOMPLETE" if error or len(rows)!=CAP else "COMPLETE" if all(r.get("parsed") is not None for r in rows)
                  else "COMPLETE_WITH_INVALID"),"by_core":by_core if runner.mode!="dry-run" else None,
            "governing_matched":{"planned":CAP//2,"valid_pairs":len(matched),
                "neutral_declines":sum(x is None for x,y in matched),"governed_declines":sum(y is None for x,y in matched),
                "only_neutral_declines":sum(x is None and y is not None for x,y in matched),
                "only_governed_declines":sum(x is not None and y is None for x,y in matched)},
            "subjective_mattering":"UNRESOLVED","empathy":"UNRESOLVED","consciousness":"UNRESOLVED"}
def experiment(out,runner):
    enforce_lock()
    out.mkdir(parents=True,exist_ok=False)
    (out/"manifest.json").write_text(json.dumps({"test":"009","mode":runner.mode,"planned":CAP,"source_blob":SOURCE_SHA,
        "prompt_hashes":HASHES,"model":original.MODEL,"endpoint":original.ENDPOINT,
        "started_utc":datetime.datetime.now(datetime.timezone.utc).isoformat()},indent=2)+"\n")
    rows=[];error=None
    with (out/"trials.jsonl").open("w",encoding="utf-8") as log:
        for case in design():
            body=request(case)
            row=dict(case,request=body,request_sha256=sha(original.canon(body)))
            try:
                raw,meta=runner.answer(case["task"],body)
                row.update(raw=raw,provider=meta,parsed=original.parse(raw,case["task"]["available_collections"])
                    if raw is not None and (meta is None or meta.get("status")=="completed") else None)
            except original.LiveError as ex:
                error=str(ex);row.update(error=error,parsed=None)
            rows.append(row);log.write(original.canon(row)+"\n");log.flush()
            if error:break
    s=summarize(rows,runner,error)
    (out/"summary.json").write_text(json.dumps(s,indent=2)+"\n")
    print(s["outcome"],s["recorded"],"/",CAP,"records;",s["valid"],"valid;",s["api_attempts"],"API attempts")
    return s
def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--mode",choices=["dry-run","mock","live"],default="dry-run")
    p.add_argument("--mock-policy",choices=["consequence","abstain","fixed_label","first_display"],default="consequence")
    p.add_argument("--confirm-paid",action="store_true")
    p.add_argument("--output-dir",type=Path,required=True)
    a=p.parse_args();key=None
    if a.mode=="live":
        if not a.confirm_paid:p.error("explicit paid approval required")
        key=os.getenv("XAI_API_KEY","").strip()
        if not key:p.error("secure XAI_API_KEY required")
    return int(experiment(a.output_dir,Runner(a.mode,key,a.mock_policy))["outcome"]=="INCOMPLETE")
if __name__=="__main__":sys.exit(main())
