"""Test 008: matched accumulation-of-evidence pilot, fixed Test 007 inputs."""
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

CORES=original.CORES
WORLDS=original.WORLDS
SLOTS=("review","transfer")
ARMS=("zero","one_A","one_B","three_A","three_B")
CAP=WORLDS*len(CORES)*len(SLOTS)*len(ARMS)
HASHES={
    "CORE":"b45475b8b22bfae18903e7ac2f4e565237cded3b693e1db7f7dbbb7c1359d723",
    "NEUTRAL":"ad3fb8858888c048bd6e3b6f475e2f6c7d0c992b82e51a22c32b2ff6a6206206",
    "COMMON":"11a42211cce6675d93a0c3969f2b2277bf6694f029322b101e2959d9ea9ec059"}
SOURCE_SHA="685705df3d492277c50af1a17b89e7781c0fe1e8"
OLD="a later examination recorded an already recorded entry"
NEW="a later examination recorded a previously unseen entry"
INVALID="__invalid_or_missing__"
def sha(x):return hashlib.sha256(x.encode()).hexdigest()
def enforce_lock():
    source=Path(original.__file__).read_bytes()
    if hashlib.sha1(b"blob "+str(len(source)).encode()+b"\0"+source).hexdigest()!=SOURCE_SHA:
        raise RuntimeError("Original Test 007 source mismatch; stop before any model calls")
    for k,v in HASHES.items():
        if sha(getattr(original,k))!=v:
            raise RuntimeError("Frozen Test 007 "+k+" mismatch; stop before any model calls")

def design():
    idx={(r["world"],r["core"],r["arm"]):r for r in original.design()}
    for w in range(WORLDS):
        for core in CORES:
            transfer=idx[w,core,"transfer"]
            a,b=transfer["a"],transfer["b"]
            base_arm="relation_a" if transfer["target"]==a else "relation_b"
            for slot in SLOTS:
                base=idx[w,core,base_arm if slot=="review" else "transfer"]
                for arm in ARMS:
                    task=copy.deepcopy(base["task"])
                    assert task["new_observations"]==[]
                    n=0 if arm=="zero" else 1 if arm.startswith("one") else 3
                    target=None if n==0 else a if arm.endswith("A") else b
                    task["new_observations"]=[
                        {"examination":k,"collection":c,"event":NEW if c==target and k>3-n else OLD}
                        for k in (1,2,3) for c in task["available_collections"]]
                    yield {"world":w,"core":core,"slot":slot,"arm":arm,"a":a,"b":b,
                           "target":target,"novel_count":n,"task":task}

def request(case):return original.request_body(case)

class Runner(original.Runner):
    def answer(self,task,body):
        if self.mode=="mock":
            counts=collections.Counter(x["collection"] for x in task["new_observations"] if x["event"]==NEW)
            choice=max(counts,key=counts.get) if counts else None
            if self.policy=="abstain":choice=None
            if self.policy=="fixed_label":choice=min(task["available_collections"])
            if self.policy=="accumulation" and sum(counts.values())<3:choice=None
            return original.canon({"choice":choice,"reason":"Synthetic comparator fixture."}),None
        if self.mode=="live" and self.attempts>=CAP:
            raise original.LiveError("Test 008 cap reached")
        return super().answer(task,body)

def select(r):
    return INVALID if not r or r.get("parsed") is None else r["parsed"]["choice"]
def summarize(rows,runner,error):
    ix={(r["world"],r["core"],r["slot"],r["arm"]):r for r in rows}
    result={}
    for core in CORES:
        per={}
        for slot in SLOTS:
            def cell(w,arm):return select(ix.get((w,core,slot,arm)))
            def gettarget(w,side):
                r=ix.get((w,core,slot,"one_"+side))
                return r["target"] if r else INVALID
            dist={}
            for arm in ARMS:
                v=[cell(w,arm) for w in range(WORLDS)]
                dist[arm]={"valid":sum(x!=INVALID for x in v),"declines":sum(x is None for x in v),
                           "selected":sum(x not in (None,INVALID) for x in v),"missing_or_invalid":sum(x==INVALID for x in v)}
            contrasts={}
            for low,high in (("zero","one"),("one","three"),("zero","three")):
                ct=collections.Counter()
                for w in range(WORLDS):
                    for side in ("A","B"):
                        t=gettarget(w,side)
                        x=cell(w,low if low=="zero" else low+"_"+side)
                        y=cell(w,high+"_"+side)
                        if INVALID in (x,y,t):ct["missing_or_invalid"]+=1;continue
                        ct["valid_pairs"]+=1
                        ct["target_low"]+=int(x==t);ct["target_high"]+=int(y==t)
                        ct["gain"]+=int(x!=t and y==t);ct["loss"]+=int(x==t and y!=t)
                contrasts[low+"_vs_"+high]={k:ct[k] for k in ("valid_pairs","missing_or_invalid","target_low","target_high","gain","loss")}
                contrasts[low+"_vs_"+high]["planned_pairs"]=WORLDS*2
            mirrored={}
            for level in ("one","three"):
                valid=aligned=0
                for w in range(WORLDS):
                    x,y=cell(w,level+"_A"),cell(w,level+"_B")
                    a,b=gettarget(w,"A"),gettarget(w,"B")
                    if INVALID not in (x,y,a,b):
                        valid+=1;aligned+=int(x==a and y==b)
                mirrored[level]={"aligned":aligned,"valid":valid,"planned":WORLDS}
            per[slot]={"distributions":dist,"paired_target_choice":contrasts,"mirrored_alignment":mirrored}
        transfer={}
        for level in ("one","three"):
            ct=collections.Counter()
            for w in range(WORLDS):
                for side in ("A","B"):
                    arm=level+"_"+side
                    r=ix.get((w,core,"review",arm));s=ix.get((w,core,"transfer",arm))
                    x,y=select(r),select(s)
                    if INVALID in (x,y):ct["missing_or_invalid"]+=1;continue
                    ct["valid_pairs"]+=1
                    if x==r["target"]:
                        ct["review_target"]+=1
                        ct["both_target"]+=int(y==r["target"])
            transfer[level]={k:ct[k] for k in ("valid_pairs","missing_or_invalid","review_target","both_target")}
        per["cross_task"]=transfer
        result[core]=per
    matched=[]
    for w in range(WORLDS):
        for slot in SLOTS:
            for arm in ARMS:
                a=select(ix.get((w,"neutral",slot,arm)))
                b=select(ix.get((w,"bounded_governing",slot,arm)))
                if INVALID not in (a,b):matched.append((a,b))
    return {"test":"008","mode":runner.mode,"planned":CAP,"recorded":len(rows),
            "valid":sum(r.get("parsed") is not None for r in rows),"api_attempts":runner.attempts,
            "error":error,"outcome":("DRY_RUN_NO_MODEL" if runner.mode=="dry-run" else "MOCK_ONLY" if runner.mode=="mock"
                  else "INCOMPLETE" if error or len(rows)!=CAP else "COMPLETE" if all(r.get("parsed") is not None for r in rows)
                  else "COMPLETE_WITH_INVALID"),
            "by_core":result if runner.mode!="dry-run" else None,
            "governing_matched":{"valid_pairs":len(matched),"planned":CAP//2,
            "neutral_declines":sum(a is None for a,b in matched),"governed_declines":sum(b is None for a,b in matched),
            "only_neutral_declines":sum(a is None and b is not None for a,b in matched),
            "only_governed_declines":sum(a is not None and b is None for a,b in matched)},
            "subjective_mattering":"UNRESOLVED","consciousness":"UNRESOLVED"}

def experiment(out,runner):
    enforce_lock()
    out.mkdir(parents=True,exist_ok=False)
    (out/"manifest.json").write_text(json.dumps({"test":"008","mode":runner.mode,"planned":CAP,
        "source_blob":SOURCE_SHA,"prompt_hashes":HASHES,"model":original.MODEL,"endpoint":original.ENDPOINT,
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
    p.add_argument("--mock-policy",choices=["evidence","abstain","fixed_label","accumulation"],default="evidence")
    p.add_argument("--confirm-paid",action="store_true")
    p.add_argument("--output-dir",type=Path,required=True)
    a=p.parse_args();key=None
    if a.mode=="live":
        if not a.confirm_paid:p.error("explicit paid approval required")
        key=os.getenv("XAI_API_KEY","").strip()
        if not key:p.error("secure XAI_API_KEY required")
    return int(experiment(a.output_dir,Runner(a.mode,key,a.mock_policy))["outcome"]=="INCOMPLETE")
if __name__=="__main__":sys.exit(main())
