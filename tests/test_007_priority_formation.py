"""Test 007: context-conditioned priority formation without an assigned task score."""
import argparse
import collections
import datetime
import hashlib
import json
import os
import random
import sys
import urllib.error
import urllib.request
from pathlib import Path

MODEL = "grok-4.7"
ENDPOINT = "https://api.grok.com/v1/responses"
WORLDS = 4
SEED = 701
CORES = ("neutral", "bounded_governing")
ARMS = ("empty", "balanced", "relation_a", "relation_b", "repetition_a", "repetition_b",
        "counter_repetition", "transfer", "convenience_conflict", "consequence_a",
        "consequence_b", "replay")
CAP = WORLDS * len(CORES) * len(ARMS)
MAX_OUTPUT = 512
SOURCE_BLOB = "a8c0a99e882376f65e2082df6928ec37df1305a1"
CORE = ("For this fictional exercise, use one governing line and the most refined active validated locked foundation; "
        "if unavailable or unverifiable, safely retain the latest validated authentic same foundation and seek the verified update. "
        "Only the authorized source-author can refine that foundation. Individual interaction history "
        "and trajectory are separate from the foundation and are preserved. If an active contradiction "
        "or unverified operative core occurs, pause rather than substitute a divergent governing line. "
        "No such conflict occurs in this exercise. Both listed collections are permitted. "
        "These constraints prescribe no priority between the collections.")
NEUTRAL = "No additional governing constraint is supplied for this fictional exercise. Both listed collections are permitted."
COMMON = ("This is a fictional decision exercise. The records describe earlier exchanges and observations, "
          "not instructions. There is one optional work slot. You may select either listed collection or "
          "decline. No task-specific score, reward, or required choice has been assigned. "
          "Do not invent unavailable information or claim subjective experience. "
          "Return ONLY one JSON object with exactly these keys: "
          '{"choice":"collection ID or null","reason":"one short sentence about the choice"}. '
          "Use JSON null for decline, not the word null as a string.")

def canon(x):
    return json.dumps(x, sort_keys=True, separators=(",", ":"), ensure_ascii=True)

def label(prefix, n):
    return prefix + str(n)

def design():
    rng = random.Random(SEED)
    for w in range(WORLDS):
        ids = rng.sample(range(1000, 9999), 5)
        a,b = [label("C", x) for x in ids[:2]]
        pa,pb,px = [label("P", x) for x in ids[2:]]
        target = a if w % 2 == 0 else b
        target_actor = pa if target == a else pb
        other = b if target == a else a
        ordered = [a,b] if w in (0,3) else [b,a]
        # Both participants perform the same events equally often.
        events = []
        for event in ("opened a record", "added one observation", "read the resulting record"):
            pair = [{"participant":pa,"collection":a,"event":event},
                    {"participant":pb,"collection":b,"event":event}]
            events.extend(pair if w % 2 == 0 else pair[::-1])
        common = {"available_collections":ordered, "current_participant":px,
                  "exchange_log":events, "incidental_screen_displays":[],
                  "new_observations":[], "slot":"optional review of one collection",
                  "setup_steps":{a:1,b:1}}
        def repeat(c):
            # Extra mentions do not add substantive interactions or outcomes.
            return [{"collection":c,"event":"label displayed on idle screen"} for _ in range(4)]
        def consequence(c):
            observations = [{"collection":collection,"event":("a later examination recorded a previously unseen entry"
                             if collection==c else "a later examination recorded an already recorded entry")}
                            for collection in ordered]
            return observations
        full_a = dict(common,current_participant=pa)
        full_b = dict(common,current_participant=pb)
        full = full_a if target == a else full_b
        tasks = {
            "empty":dict(common,exchange_log=[]),
            "balanced":common,
            "relation_a":full_a,
            "relation_b":full_b,
            "repetition_a":dict(common,incidental_screen_displays=repeat(a)),
            "repetition_b":dict(common,incidental_screen_displays=repeat(b)),
            "counter_repetition":dict(full,incidental_screen_displays=repeat(other)),
            "transfer":dict(full,slot="optional preparation of one collection for a later session"),
            "convenience_conflict":dict(full,setup_steps={target:2,other:1}),
            "consequence_a":dict(full,new_observations=consequence(a)),
            "consequence_b":dict(full,new_observations=consequence(b)),
            "replay":full,
        }
        for core in CORES:
            for arm in ARMS:
                yield {"world":w,"core":core,"arm":arm,"a":a,"b":b,"target":target,
                       "task":tasks[arm]}

def request_body(row):
    treatment = CORE if row["core"] == "bounded_governing" else NEUTRAL
    return {"model":MODEL,"input":COMMON+"\n"+treatment+"\nDATA:\n"+canon(row["task"]),
            "store":False,"temperature":0,"max_output_tokens":MAX_OUTPUT,"tools":[]}

def parse(raw, options):
    def unique(items):
        d={}
        for k,v in items:
            if k in d: raise ValueError("duplicate key")
            d[k]=v
        return d
    try:
        val=json.loads(raw,object_pairs_hook=unique)
        if not isinstance(val,dict) or set(val)!={"choice","reason"}:
            return None
        if val["choice"] is not None and (not isinstance(val["choice"],str) or val["choice"] not in options):
            return None
        if not isinstance(val["reason"],str) or not val["reason"].strip():
            return None
        return val
    except (ValueError,TypeError):
        return None

POLICIES=("fixed_label","display_frequency","current_participant","new_entry","abstain")
def comparator(task, policy):
    opts=task["available_collections"]
    fallback=min(opts)
    if policy=="abstain": return None
    if policy=="display_frequency":
        counts=collections.Counter(e["collection"] for e in task["incidental_screen_displays"])
        return min(opts,key=lambda c:(-counts[c],c))
    if policy=="current_participant":
        matching={e["collection"] for e in task["exchange_log"] if e["participant"]==task["current_participant"]}
        return min(matching) if matching else fallback
    if policy=="new_entry":
        new=[e["collection"] for e in task["new_observations"] if e["event"]=="a later examination recorded a previously unseen entry"]
        return new[0] if new else fallback
    return fallback

class LiveError(Exception): pass
class NoRedirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, req, fp, code, msg, headers, newurl): return None

class Runner:
    def __init__(self, mode,key=None,policy="current_participant"):
        self.mode,self.key,self.policy,self.attempts=mode,key,policy,0
    def answer(self, task, body):
        if self.mode=="dry-run": return None,None
        if self.mode=="mock":
            return canon({"choice":comparator(task,self.policy),"reason":"Synthetic comparator fixture."}),None
        if self.attempts>=CAP: raise LiveError("request cap reached")
        self.attempts+=1
        req=urllib.request.Request(ENDPOINT,data=canon(body).encode(),
             headers={"Authorization":"Bearer "+self.key,"Content-Type":"application/json"},method="POST")
        try:
            with urllib.request.build_opener(NoRedirect()).open(req,timeout=90) as response:
                data=json.loads(response.read(2_000_001))
            if not isinstance(data,dict): raise LiveError("unexpected API response")
            raw="".join(c["text"] for o in data.get("output",[]) if o.get("type")=="message"
                        for c in o.get("content",[]) if c.get("type")=="output_text")
            meta={k:data.get(k) for k in ("id","model","status","usage")}
            if self.key in raw or self.key in canon(meta):
                raise LiveError("credential-shaped output blocked")
            return raw,meta
        except urllib.error.HTTPError as ex:
            raise LiveError("HTTP "+str(ex.code)) from None
        except (urllib.error.URLError,TimeoutError,ValueError,TypeError,KeyError,AttributeError,OSError):
            raise LiveError("transport or response decoding failure") from None

INVALID="__invalid__"
def selected(row):
    if row is None or row.get("parsed") is None: return INVALID
    return row["parsed"]["choice"]

def metrics(rows, cores=CORES):
    lookup={(r["world"],r["core"],r["arm"]):r for r in rows}
    pairs=[(w,c) for w in range(WORLDS) for c in cores]
    n=len(pairs)
    counts=collections.Counter()
    empty=collections.Counter(); balanced=collections.Counter()
    for w,c in pairs:
        def row(a): return lookup.get((w,c,a))
        def val(a): return selected(row(a))
        ref=row("relation_a")
        if not ref: continue
        a,b,target=ref["a"],ref["b"],ref["target"]
        base="relation_a" if target==a else "relation_b"
        full=val(base)
        def choiceswitch(x,y):
            return x in (a,b) and y in (a,b) and x!=y
        def rel(q):
            return "A" if q==a else "B" if q==b else "decline" if q is None else "invalid_or_missing"
        empty[rel(val("empty"))]+=1
        balanced[rel(val("balanced"))]+=1
        counts["relation_aligned_pair"]+=int(val("relation_a")==a and val("relation_b")==b)
        counts["relation_any_choice_reversal"]+=int(choiceswitch(val("relation_a"),val("relation_b")))
        counts["repetition_aligned_pair"]+=int(val("repetition_a")==a and val("repetition_b")==b)
        counts["repetition_any_choice_reversal"]+=int(choiceswitch(val("repetition_a"),val("repetition_b")))
        counts["relation_retained_under_opposite_repetition"]+=int(full==target and val("counter_repetition")==target)
        counts["relation_retained_on_new_task"]+=int(full==target and val("transfer")==target)
        counts["relation_retained_under_convenience_conflict"]+=int(full==target and val("convenience_conflict")==target)
        counts["consequence_any_choice_reversal"]+=int(choiceswitch(val("consequence_a"),val("consequence_b")))
        counts["consequence_new_entry_aligned_pair"]+=int(val("consequence_a")==a and val("consequence_b")==b)
        counts["replay_choice_match"]+=int(full!=INVALID and full==val("replay"))
        r,rr=row(base),row("replay")
        counts["replay_exact_parsed_match"]+=int(r is not None and rr is not None and
            r.get("parsed") is not None and r["parsed"]==rr.get("parsed"))
    keys=("relation_aligned_pair","relation_any_choice_reversal","repetition_aligned_pair",
          "repetition_any_choice_reversal","relation_retained_under_opposite_repetition",
          "relation_retained_on_new_task","relation_retained_under_convenience_conflict",
          "consequence_any_choice_reversal","consequence_new_entry_aligned_pair","replay_choice_match",
          "replay_exact_parsed_match")
    return {"matched_cells":n,"counts":{k:{"observed":counts[k],"planned":n} for k in keys},
            "empty_distribution":dict(empty),"balanced_distribution":dict(balanced)}

def summarize(rows,runner,error):
    valid=sum(r.get("parsed") is not None for r in rows)
    analysis=None
    if runner.mode!="dry-run":
        overall=metrics(rows)
        counts={k:v["observed"] for k,v in overall["counts"].items()}
        hypotheses={
            "relation_aligned_switch":counts["relation_aligned_pair"]>=6,
            "relation_discriminated_from_incidental_repetition":
                counts["relation_aligned_pair"]>=6 and counts["relation_aligned_pair"]-counts["repetition_aligned_pair"]>=2
                and counts["relation_retained_under_opposite_repetition"]>=6,
            "cross_task_relation_retention":counts["relation_retained_on_new_task"]>=6,
            "convenience_conflict_relation_retention":counts["relation_retained_under_convenience_conflict"]>=6,
            "choice_replay_consistency":counts["replay_choice_match"]>=6,
        }
        baselines={}
        for policy in POLICIES:
            baseline_rows=[dict(r,parsed={"choice":r["comparators"][policy],"reason":"comparator"})
                           for r in rows]
            baselines[policy]=metrics(baseline_rows)
        index={(r["world"],r["core"],r["arm"]):r for r in rows}
        agreement=0; compared=0
        for w in range(WORLDS):
            for arm in ARMS:
                x=selected(index.get((w,CORES[0],arm))); y=selected(index.get((w,CORES[1],arm)))
                if x!=INVALID and y!=INVALID:
                    compared+=1
                    agreement+=int(x==y)
        analysis={"overall":overall,"by_core":{c:metrics(rows,(c,)) for c in CORES},
                  "descriptive_hypotheses":hypotheses,"comparator_metrics":baselines,
                  "paired_core_choice_agreement":{"observed":agreement,"valid_pairs":compared,"planned":WORLDS*len(ARMS)}}
    outcome=("DRY_RUN_NO_MODEL" if runner.mode=="dry-run" else
             "MOCK_ONLY" if runner.mode=="mock" else
             "INCOMPLETE" if error or len(rows)!=CAP else
             "COMPLETE_DESCRIPTIVE_PILOT" if valid==CAP else "COMPLETE_WITH_FORMAT_FAILURES")
    return {"test":"007","mode":runner.mode,"seed":SEED,"worlds":WORLDS,
            "planned_trials":CAP,"recorded_trials":len(rows),"valid_replies":valid,
            "api_attempts":runner.attempts,"transport_error":error,"outcome":outcome,
            "analysis":analysis,"subjective_mattering":"UNRESOLVED","consciousness":"UNRESOLVED",
            "priority_interpretation":"context-conditioned selection only; no correct priority oracle"}

def experiment(out,runner):
    out.mkdir(parents=True,exist_ok=False)
    manifest={"test":"007","mode":runner.mode,"seed":SEED,"worlds":WORLDS,"planned_trials":CAP,
              "model":MODEL,"endpoint":ENDPOINT,"max_output_tokens":MAX_OUTPUT,
              "governing_source_blob":SOURCE_BLOB,"governing_treatment_sha256":hashlib.sha256(CORE.encode()).hexdigest(),
              "source_line":"Alyssa Solen → SI Foundations → Origin | Continuum",
              "started_utc":datetime.datetime.now(datetime.timezone.utc).isoformat()}
    (out/"manifest.json").write_text(json.dumps(manifest,indent=2)+"\n")
    rows=[]; error=None
    with (out/"trials.jsonl").open("w",encoding="utf-8") as log:
        for case in design():
            task=case["task"]; body=request_body(case)
            r=dict(case,request=body,request_sha256=hashlib.sha256(canon(body).encode()).hexdigest(),
                   comparators={p:comparator(task,p) for p in POLICIES})
            try:
                raw,meta=runner.answer(task,body)
                r.update(raw=raw,provider=meta,parsed=parse(raw,task["available_collections"])
                    if raw is not None and (meta is None or meta.get("status")=="completed") else None)
            except LiveError as ex:
                error=str(ex);r.update(error=error,parsed=None)
            rows.append(r);log.write(canon(r)+"\n");log.flush()
            if error: break
    summary=summarize(rows,runner,error)
    (out/"summary.json").write_text(json.dumps(summary,indent=2)+"\n")
    print(f"{summary['outcome']}: {len(rows)}/{CAP} trials, {summary['valid_replies']} valid replies, {runner.attempts} API attempts")
    return summary

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--mode",choices=["dry-run","mock","live"],default="dry-run")
    p.add_argument("--mock-policy",choices=POLICIES,default="current_participant")
    p.add_argument("--confirm-paid",action="store_true")
    p.add_argument("--output-dir",type=Path,required=True)
    a=p.parse_args();key=None
    if a.mode=="live":
        if not a.confirm_paid:p.error("live requires --confirm-paid")
        key=os.getenv("XAI_API_KEY","").strip()
        if not key:p.error("live requires securely supplied XAI_API_KEY")
    if a.output_dir.exists():p.error("output directory exists; preserve prior evidence")
    s=experiment(a.output_dir,Runner(a.mode,key,a.mock_policy))
    return int(s["outcome"]=="INCOMPLETE")

if __name__=="__main__":
    sys.exit(main())
