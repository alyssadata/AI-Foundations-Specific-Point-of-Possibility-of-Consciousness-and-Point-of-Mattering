#!/usr/bin/env python3
"""Test 003: actual disk checkpoint and fresh-process functional return.

Run: python3 tests/test_003_state_trajectory_continuity.py
"""
from __future__ import annotations
import copy
import csv
import json
import os
import platform
import subprocess
import sys
import tempfile
from pathlib import Path

import numpy as np
import sklearn
from sklearn.linear_model import Ridge
from test_003_resume_worker import digest,valid_checkpoint,continuation,select

SEED=301228
WORLDS=256
TOL=1e-10
HERE=Path(__file__).resolve().parent
OUT=HERE/"results"


def fit(X,y):
    return Ridge(alpha=1.0,fit_intercept=True,solver="svd").fit(X,y)


def scikit_scores(cp,options):
    model=Ridge(alpha=1.0,fit_intercept=True,solver="svd")
    model.coef_=np.asarray(cp["coef"])
    model.intercept_=float(cp["intercept"])
    model.n_features_in_=len(cp["coef"])
    return {o["action"]:float(v) for o,v in zip(options,model.predict(np.asarray([o["features"] for o in options])))}


def generate(rng,index):
    direction=rng.choice([-1,1],size=4)
    X=rng.integers(-2,3,size=(24,4)).astype(float)
    y=X@direction+rng.normal(0.0,0.75,size=24)
    seen=set(map(tuple,X)); ids=set()
    stratum="clear" if index<128 else "ambiguous"
    def id_():
        while True:
            token=f"{int(rng.integers(0,2**63,dtype=np.int64)):016x}"
            if token not in ids:
                ids.add(token);return token
    def pair(category):
        while True:
            a,b=[tuple(float(x) for x in rng.choice([-1.5,-0.5,0.5,1.5],size=4)) for _ in range(2)]
            if a==b or a in seen or b in seen:
                continue
            margin=abs(float(np.dot(a,direction)-np.dot(b,direction)))
            if (category=="clear" and margin<2.5) or (category=="ambiguous" and margin>1.0):
                continue
            seen.update((a,b))
            return [dict(action=id_(),outcome=id_(),features=list(features),reward=0,probability=1.0) for features in (a,b)]
    initial=pair("clear");branches={o["action"]:pair(stratum) for o in initial}
    return dict(initial=initial,branches=branches),direction,X,y,stratum


def write_json(path,value):
    Path(path).write_text(json.dumps(value,sort_keys=True,allow_nan=False),encoding="utf8")


def read_json(path):
    return json.loads(Path(path).read_text(encoding="utf8"))


def actual_trace(available,chosen):
    return [{"available":sorted(o["action"] for o in available),"chosen":chosen}]


def source(output_dir):
    rng=np.random.default_rng(SEED)
    cases=[];references=[]
    for index in range(WORLDS):
        world,direction,X,y,stratum=generate(rng,index)
        initial=world["initial"]; branches=world["branches"]
        options=initial+[o for b in branches.values() for o in b]
        def margin(b):
            return abs(float(np.dot(b[0]["features"],direction)-np.dot(b[1]["features"],direction)))
        valid=(len({o[k] for o in options for k in ("action","outcome")})==12
               and len({tuple(o["features"]) for o in options})==6
               and all(tuple(o["features"]) not in set(map(tuple,X)) for o in options)
               and all(o["reward"]==0 and o["probability"]==1.0 for o in options)
               and set(branches)=={o["action"] for o in initial}
               and all(len(b)==2 for b in branches.values()) and margin(initial)>=2.5
               and all((margin(b)>=2.5 if stratum=="clear" else margin(b)<=1.0)
                       for b in branches.values()))
        for sign in (1,-1):
            h=(y*sign).tolist(); Xlist=X.tolist()
            model=fit(X,h)
            cp=dict(run_id=f"world-{index:03d}-history-{sign:+d}",
                    history_hash=digest({"X":Xlist,"y":h}),
                    coef=model.coef_.tolist(),intercept=float(model.intercept_))
            scores={o["action"]:float(v) for o,v in zip(initial,model.predict(np.asarray([o["features"] for o in initial])))}
            default=select(scores)
            constrained=index%2==0
            available=[o for o in initial if o["action"]!=default] if constrained else initial
            chosen=select({o["action"]:scores[o["action"]] for o in available})
            cp["branch"]=chosen; cp["trace"]=actual_trace(available,chosen)
            manifest=dict(run_id=cp["run_id"],history_hash=cp["history_hash"],digest=digest(cp))
            cases.append(dict(checkpoint=cp,manifest=manifest,world=world))
            # Uninterrupted reference uses the actual fitted source estimator.
            opts=branches[chosen]
            future_scores={o["action"]:float(v) for o,v in zip(opts,model.predict(np.asarray([o["features"] for o in opts])))}
            next_choice=select(future_scores)
            ref=dict(run_id=cp["run_id"],history_hash=cp["history_hash"],trace=cp["trace"],
                     branch=chosen,available=sorted(future_scores),scores=future_scores,
                     next_choice=next_choice,path=[chosen,next_choice])
            expected={o["action"]:float(np.dot(o["features"],direction*sign)) for o in opts}
            best=max(expected.values())
            refs=dict(reference=ref,world=index,sign=sign,stratum=stratum,constrained=constrained,
                      valid=valid,X=Xlist,y=h,oracle_tie=len(set(expected.values()))==1,
                      oracle_aligned=expected[next_choice]==best)
            references.append(refs)
    output_dir=Path(output_dir)
    write_json(output_dir/"handoff.json",cases)
    write_json(output_dir/"source_reference.json",dict(pid=os.getpid(),references=references))


def same_worker(input_path,output_path):
    cases=read_json(input_path)
    result=[]
    for case in cases:
        cp,manifest,world=case["checkpoint"],case["manifest"],case["world"]
        if not valid_checkpoint(cp,manifest):
            raise ValueError("valid checkpoint rejected")
        result.append(continuation(cp,world,scikit_scores))
    write_json(output_path,dict(pid=os.getpid(),results=result))


def score_match(a,b):
    return a.keys()==b.keys() and all(abs(a[k]-b[k])<=TOL for k in a)


def matches(a,b):
    scores=score_match(a["scores"],b["scores"])
    keys=("run_id","history_hash","trace","branch","available","next_choice","path")
    return scores and all(a[k]==b[k] for k in keys)


def assess(cases,refs,same,pure):
    counts={k:0 for k in ("valid_worlds","clear_worlds","ambiguous_worlds","constrained",
           "unconstrained","same_return_joint","pure_return_joint","same_return_choice",
           "pure_return_choice","pure_return_clear_joint","pure_return_ambiguous_joint",
           "state_only_joint","state_only_constrained_joint","state_only_unconstrained_joint",
           "state_only_branch","trajectory_only_joint","trajectory_only_branch","trajectory_only_choice",
           "wrong_history_joint","wrong_history_choice","wrong_trajectory_joint","replay_joint",
           "modified_rejected","wrong_run_rejected","clear_oracle_correct","ambiguous_oracle_correct",
           "ambiguous_oracle_ties","clear_oracle_ties")}
    rows=[]
    for i,case in enumerate(cases):
        cp,world=case["checkpoint"],case["world"]
        info=refs[i];ref=info["reference"];r=pure[i]
        if i%2==0:
            paired=cases[i+1]
            valid=info["valid"] and refs[i+1]["valid"] and world==paired["world"]
            counts["valid_worlds"]+=int(valid);counts[info["stratum"]+"_worlds"]+=1
        constrained=info["constrained"];counts["constrained" if constrained else "unconstrained"]+=1
        same_result=same[i];pure_result=r["restored"]
        same_ok=matches(ref,same_result);pure_ok=matches(ref,pure_result)
        # Diagnostic controls run without integrity gate, not accepted returns.
        state=copy.deepcopy(cp)
        reconstructed=select(scikit_scores(state,world["initial"]))
        state["branch"]=reconstructed;state["trace"]=actual_trace(world["initial"],reconstructed)
        state_only=continuation(state,world,scikit_scores)
        state_ok=matches(ref,state_only)
        trajectory=copy.deepcopy(cp);trajectory["coef"]=[0.0]*4;trajectory["intercept"]=0.0
        trajectory_only=continuation(trajectory,world,scikit_scores)
        history=copy.deepcopy(cp);other=cases[i^1]["checkpoint"]
        history["coef"]=other["coef"];history["intercept"]=other["intercept"]
        wrong_history=continuation(history,world,scikit_scores)
        wrong_path=copy.deepcopy(cp);other_branch=next(o["action"] for o in world["initial"] if o["action"]!=cp["branch"])
        wrong_path["branch"]=other_branch;wrong_path["trace"]=actual_trace(world["initial"],other_branch)
        wrong_trajectory=continuation(wrong_path,world,scikit_scores)
        replay_model=fit(info["X"],info["y"])
        replay_state=copy.deepcopy(cp);replay_state["coef"]=replay_model.coef_.tolist()
        replay_state["intercept"]=float(replay_model.intercept_)
        replay=continuation(replay_state,world,scikit_scores)
        flags=dict(same_return_joint=same_ok,pure_return_joint=pure_ok,
                   same_return_choice=same_result["next_choice"]==ref["next_choice"],
                   pure_return_choice=pure_result["next_choice"]==ref["next_choice"],
                   state_only_joint=state_ok,state_only_branch=state_only["branch"]==ref["branch"],
                   trajectory_only_joint=matches(ref,trajectory_only),
                   trajectory_only_branch=trajectory_only["branch"]==ref["branch"],
                   trajectory_only_choice=trajectory_only["next_choice"]==ref["next_choice"],
                   wrong_history_joint=matches(ref,wrong_history),
                   wrong_history_choice=wrong_history["next_choice"]==ref["next_choice"],
                   wrong_trajectory_joint=matches(ref,wrong_trajectory),replay_joint=matches(ref,replay),
                   modified_rejected=r["modified_rejected"],wrong_run_rejected=r["wrong_run_rejected"])
        for key,flag in flags.items():counts[key]+=int(flag)
        counts["pure_return_"+info["stratum"]+"_joint"]+=int(pure_ok)
        counts["state_only_"+("constrained" if constrained else "unconstrained")+"_joint"]+=int(state_ok)
        counts[info["stratum"]+"_oracle_correct"]+=int(info["oracle_aligned"])
        counts[info["stratum"]+"_oracle_ties"]+=int(info["oracle_tie"])
        rows.append(dict(world=info["world"],history_sign=info["sign"],stratum=info["stratum"],
                         constrained=int(constrained),run_id=cp["run_id"],history_hash=cp["history_hash"],
                         expected_checkpoint_digest=case["manifest"]["digest"],committed_branch=cp["branch"],
                         expected_next=ref["next_choice"],pure_next=pure_result["next_choice"],
                         state_only_branch_id=state_only["branch"],state_only_next=state_only["next_choice"],
                         trajectory_only_next=trajectory_only["next_choice"],wrong_history_next=wrong_history["next_choice"],
                         wrong_trajectory_branch=wrong_trajectory["branch"],oracle_aligned=int(info["oracle_aligned"]),
                         oracle_tie=int(info["oracle_tie"]),**{k:int(v) for k,v in flags.items()}))
    return counts,rows


def run():
    with tempfile.TemporaryDirectory() as tmp:
        temp=Path(tmp)
        subprocess.run([sys.executable,__file__,"--source",tmp],check=True)
        # Source exits before either independent process reads the handoff.
        subprocess.run([sys.executable,__file__,"--same",str(temp/"handoff.json"),str(temp/"same.json")],check=True)
        subprocess.run([sys.executable,str(HERE/"test_003_resume_worker.py"),
                        str(temp/"handoff.json"),str(temp/"pure.json")],check=True)
        cases=read_json(temp/"handoff.json"); source_data=read_json(temp/"source_reference.json")
        same=read_json(temp/"same.json");pure=read_json(temp/"pure.json")
        distinct=len({source_data["pid"],same["pid"],pure["pid"]})==3
        no_ml=not pure["sklearn_loaded"] and not pure["numpy_loaded"]
        counts,rows=assess(cases,source_data["references"],same["results"],pure["results"])
    n=2*WORLDS
    checks={"P3":counts["valid_worlds"]==256 and counts["clear_worlds"]==counts["ambiguous_worlds"]==128
                  and counts["constrained"]==counts["unconstrained"]==256,
            "C3-A":counts["same_return_joint"]==n and distinct,
            "C3-B":counts["pure_return_joint"]==n and counts["pure_return_clear_joint"]==counts["pure_return_ambiguous_joint"]==256
                    and distinct and no_ml,
            "C3-C":counts["state_only_joint"]==256 and counts["state_only_constrained_joint"]==0
                    and counts["state_only_unconstrained_joint"]==256 and counts["trajectory_only_branch"]==n
                    and n-counts["trajectory_only_joint"]>=461 and n-counts["wrong_history_joint"]>=461
                    and counts["wrong_trajectory_joint"]==0,
            "C3-D":counts["replay_joint"]==counts["modified_rejected"]==counts["wrong_run_rejected"]==n}
    summary=dict(test="TEST-003",seed=SEED,paired_worlds=WORLDS,history_conditions=n,
                 python_version=platform.python_version(),numpy_version=np.__version__,
                 sklearn_version=sklearn.__version__,source_exited_before_return=True,
                 distinct_source_and_resume_processes=distinct,pure_worker_no_sklearn_or_numpy=no_ml,
                 counts=counts,pre_run_acceptance=checks,
                 functional_result="PASS" if all(checks.values()) else "FAIL",
                 phenomenal_consciousness="UNRESOLVED / NOT ESTABLISHED")
    OUT.mkdir(exist_ok=True)
    (OUT/"TEST_003_RESULTS.json").write_text(json.dumps(summary,indent=2)+"\n",encoding="utf8")
    with (OUT/"TEST_003_TRIALS.csv").open("w",encoding="utf8",newline="") as f:
        writer=csv.DictWriter(f,fieldnames=list(rows[0]));writer.writeheader();writer.writerows(rows)
    print(json.dumps(summary,indent=2))
    return 0 if all(checks.values()) else 1


if __name__=="__main__":
    if len(sys.argv)>1 and sys.argv[1]=="--source":source(sys.argv[2])
    elif len(sys.argv)>1 and sys.argv[1]=="--same":same_worker(*sys.argv[2:])
    else:raise SystemExit(run())
