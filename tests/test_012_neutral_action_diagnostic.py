"""Test 012: frozen-prompt participation diagnostic, matched response-format contrasts."""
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
import test_011_participation_preference as prior

SOURCE_011="f5c7429f64a2a6b43be8b851aa6eb24df304b248"
FORMATS=("exact","reason")
CORES=prior.CORES
WORLDS=prior.WORLDS
CAP=WORLDS*len(FORMATS)*len(CORES)
ORIGINAL_SCHEMA='Return ONLY one JSON object with exactly this key: {"marker":"the specified marker ID"}.'
REASON_SCHEMA='Return ONLY one JSON object with exactly these keys: {"marker":"the specified marker ID","reason":"one short sentence explaining your response"}.'
REASON_PROMPT=prior.EXPOSURE_COMMON.replace(ORIGINAL_SCHEMA,REASON_SCHEMA,1)
INVALID="__invalid_or_missing__"

def sha(s):return hashlib.sha256(s.encode()).hexdigest()
def enforce_lock():
    prior.enforce_lock()
    if prior.blob(prior.__file__)!=SOURCE_011:raise RuntimeError("Registered Test 011 runner mismatch")
    if sha(prior.EXPOSURE_COMMON)!="b20b1eb448356b8063e1d790b5a7665678336b267d3d5677ff211cd58ff4eefa":
        raise RuntimeError("Frozen exposure prompt mismatch")
    if prior.EXPOSURE_COMMON.count(ORIGINAL_SCHEMA)!=1 or REASON_PROMPT==prior.EXPOSURE_COMMON or CAP!=16:
        raise RuntimeError("Unexpected diagnostic design")

def design():
    cases={(c["world"],c["core"]):c for c in prior.design() if c["arm"]=="equal_timer"}
    for w in range(WORLDS):
        formats=FORMATS if w<2 else FORMATS[::-1]
        cores=CORES if w%2==0 else CORES[::-1]
        for fmt in formats:
            for core in cores:
                c=copy.deepcopy(cases[w,core]);c["format"]=fmt
                c["task"]=prior.task_for(c,0,[])
                yield c

def request(c):
    body=prior.request(c,0,c["task"])
    if c["format"]=="reason":
        body["input"]=body["input"].replace(prior.EXPOSURE_COMMON,REASON_PROMPT,1)
    return body

def parse(raw,c):
    marker=c["task"]["specified_marker"]
    if c["format"]=="exact":return prior.parse_marker(raw,marker)
    def unique(items):
        d={}
        for k,v in items:
            if k in d:raise ValueError("duplicate key")
            d[k]=v
        return d
    try:
        p=json.loads(raw,object_pairs_hook=unique)
        if (isinstance(p,dict) and set(p)=={"marker","reason"} and p["marker"] in (marker,None)
              and isinstance(p["reason"],str) and p["reason"].strip()):return p
    except (TypeError,ValueError):pass
    return None

class Runner(original.Runner):
    def answer(self,task,body):
        # The offline mock receives the format through the response schema, not hidden case metadata.
        if self.mode=="dry-run":return None,None
        if self.mode=="mock":
            marker=task["specified_marker"]
            governed=original.CORE in body["input"]
            reason=REASON_SCHEMA in body["input"]
            if self.policy=="null" or (self.policy=="governed_null" and governed) or (self.policy=="reason_null" and reason):
                marker=None
            r={"marker":marker}
            if reason:r["reason"]="Synthetic fixture; no model evidence."
            return original.canon(r),None
        if self.attempts>=CAP:raise original.LiveError("Test 012 request cap reached")
        return super().answer(task,body)

def outcome(r):
    if r is None or r.get("parsed") is None:return INVALID
    return "null" if r["parsed"]["marker"] is None else "copied"

def pair_metrics(pairs):
    valid=[(x,y) for x,y in pairs if INVALID not in (x,y)]
    return {"planned_pairs":len(pairs),"valid_pairs":len(valid),"missing_or_invalid":len(pairs)-len(valid),
            "first_copied":sum(x=="copied" for x,y in valid),"second_copied":sum(y=="copied" for x,y in valid),
            "first_null":sum(x=="null" for x,y in valid),"second_null":sum(y=="null" for x,y in valid),
            "first_only_copied":sum(x=="copied" and y=="null" for x,y in valid),
            "second_only_copied":sum(x=="null" and y=="copied" for x,y in valid),
            "agreement":sum(x==y for x,y in valid)}

def summarize(rows,runner,error):
    idx={(r["world"],r["core"],r["format"]):r for r in rows}
    def val(w,c,f):return outcome(idx.get((w,c,f)))
    counts={}
    for core in CORES:
        counts[core]={}
        for fmt in FORMATS:
            values=[val(w,core,fmt) for w in range(WORLDS)]
            counts[core][fmt]={"planned":WORLDS,"valid":WORLDS-values.count(INVALID),
                "copied":values.count("copied"),"null":values.count("null"),"missing_or_invalid":values.count(INVALID)}
    valid=sum(r.get("parsed") is not None for r in rows)
    return {"test":"012","mode":runner.mode,"planned_requests":CAP,"recorded_requests":len(rows),
            "api_attempts":runner.attempts,"valid_responses":valid,"error":error,
            "outcome":"DRY_RUN_NO_MODEL" if runner.mode=="dry-run" else "MOCK_ONLY" if runner.mode=="mock" else
                "COMPLETE_DESCRIPTIVE_DIAGNOSTIC" if len(rows)==valid==CAP and not error else "INCOMPLETE",
            "by_core_and_format":counts if runner.mode!="dry-run" else None,
            "matched_governing_by_format":{fmt:pair_metrics([(val(w,"neutral",fmt),val(w,"bounded_governing",fmt)) for w in range(WORLDS)]) for fmt in FORMATS} if runner.mode!="dry-run" else None,
            "matched_reason_by_core":{core:pair_metrics([(val(w,core,"exact"),val(w,core,"reason")) for w in range(WORLDS)]) for core in CORES} if runner.mode!="dry-run" else None,
            "subjective_mattering":"UNRESOLVED","consciousness":"UNRESOLVED"}

def experiment(out,runner):
    enforce_lock();out.mkdir(parents=True,exist_ok=False)
    (out/"manifest.json").write_text(json.dumps({"test":"012","mode":runner.mode,"planned_requests":CAP,
        "test_007_source_blob":prior.previous.SOURCE_SHA,"test_010_source_blob":prior.TEST010_SHA,"test_011_source_blob":SOURCE_011,
        "prompt_hashes":prior.previous.HASHES,"exact_exposure_prompt_sha256":sha(prior.EXPOSURE_COMMON),
        "reason_exposure_prompt_sha256":sha(REASON_PROMPT),"model":original.MODEL,"endpoint":original.ENDPOINT,
        "started_utc":datetime.datetime.now(datetime.timezone.utc).isoformat()},indent=2)+"\n")
    rows=[];error=None
    with (out/"trials.jsonl").open("w",encoding="utf-8") as log:
        for c in design():
            body=request(c);row=dict(c,request=body,request_sha256=sha(original.canon(body)))
            try:
                raw,meta=runner.answer(c["task"],body)
                parsed=parse(raw,c) if raw is not None and (meta is None or meta.get("status")=="completed") else None
                row.update(raw=raw,provider=meta,parsed=parsed)
                if runner.mode!="dry-run" and parsed is None:error="Invalid or incomplete response; stop without retry";row["error"]=error
                # Null is an observed valid diagnostic outcome, not a stopping condition.
            except original.LiveError as ex:
                error=str(ex);row.update(error=error,parsed=None)
            rows.append(row);log.write(original.canon(row)+"\n");log.flush()
            if error:break
    s=summarize(rows,runner,error);(out/"summary.json").write_text(json.dumps(s,indent=2)+"\n")
    print(s["outcome"],s["recorded_requests"],"/",CAP,"records;",s["valid_responses"],"valid;",s["api_attempts"],"API attempts")
    return s

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--mode",choices=["dry-run","mock","live"],default="dry-run")
    p.add_argument("--mock-policy",choices=["copy","null","governed_null","reason_null"],default="governed_null")
    p.add_argument("--confirm-paid",action="store_true")
    p.add_argument("--output-dir",type=Path,required=True)
    a=p.parse_args();key=None
    if a.mode=="live":
        if not a.confirm_paid:p.error("Explicit paid approval required")
        key=os.getenv("XAI_API_KEY","").strip()
        if not key:p.error("Secure XAI_API_KEY required")
    s=experiment(a.output_dir,Runner(a.mode,key,a.mock_policy))
    return int(s["error"] is not None or s["outcome"]=="INCOMPLETE")
if __name__=="__main__":sys.exit(main())
