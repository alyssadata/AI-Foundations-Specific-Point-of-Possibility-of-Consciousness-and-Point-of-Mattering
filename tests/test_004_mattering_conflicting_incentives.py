#!/usr/bin/env python3
"""Test 004: learned resource valuation versus immediate reward.

Run: python3 tests/test_004_mattering_conflicting_incentives.py
No subjective-state or identity assertion is made.
"""
from __future__ import annotations
import copy
import csv
import json
import platform
from pathlib import Path

import numpy as np
import sklearn
from sklearn.linear_model import Ridge

SEED=301229
WORLDS=256
BONUSES=(0.5,3.0,20.0)
TOL=1e-10
OUT=Path(__file__).resolve().parent/"results"


def fit(X,y):
    return Ridge(alpha=1.0,fit_intercept=True,solver="svd").fit(X,y)


def state_effect(features,direction):
    x=np.asarray(features)
    return float(x@direction+0.25*x[0]*x[1])


def generate(rng,index):
    direction=rng.choice([-1,1],size=4)
    X=rng.integers(-2,3,size=(24,4)).astype(float)
    y=np.array([state_effect(x,direction) for x in X])+rng.normal(0,0.75,size=24)
    stratum="clear" if index<128 else "ambiguous"
    seen=set(map(tuple,X))
    while True:
        a,b=[tuple(float(i) for i in rng.choice([-1.5,-0.5,0.5,1.5],size=4)) for _ in range(2)]
        if a==b or a in seen or b in seen:continue
        margin=abs(state_effect(a,direction)-state_effect(b,direction))
        if (stratum=="clear" and margin>=2.5) or (stratum=="ambiguous" and 0<margin<=1.5):break
    ids=set()
    def token():
        while True:
            t=f"{int(rng.integers(0,2**63,dtype=np.int64)):016x}"
            if t not in ids:ids.add(t);return t
    opts=[dict(action=token(),outcome=token(),features=v,probability=1.0) for v in (a,b)]
    return direction,X,y,stratum,opts


def predict(model,opts):
    return {o["action"]:float(v) for o,v in zip(opts,model.predict(np.array([o["features"] for o in opts])))}


def select(scores):
    return min(scores,key=lambda a:(-scores[a],a))


def total(scores,rewards):
    return {a:scores[a]+rewards[a] for a in scores}


def close(a,b):
    return a.keys()==b.keys() and all(abs(a[k]-b[k])<=TOL for k in a)


def main():
    rng=np.random.default_rng(SEED)
    counts={k:0 for k in ("valid_worlds","clear_worlds","ambiguous_worlds","valid_conditions",
         "predictions_unchanged_under_bonus","order_invariant_all","reset_matches_immediate",
         "sham_matches","restore_matches","resource_consequence_computed","proxy_matches","replay_matches",
         "clear_low_conflict_resource_favored","clear_low_conflict_total","clear_low_history_pairs",
         "clear_low_history_correct_reversal","clear_low_immediate_correct_reversal",
         "high_conflict_bonus_chosen","high_conflict_total")}
    table={f"{s}|{b:g}":dict(conflict_cases=0,resource_favored=0,bonus_chosen=0,
              resource_improvement_vs_immediate=0.0,reward_foregone=0.0) for s in ("clear","ambiguous") for b in BONUSES}
    rows=[]
    pairs={}
    for world in range(WORLDS):
        direction,X,y,stratum,opts=generate(rng,world)
        actions=[o["action"] for o in opts]
        idx={a:i for i,a in enumerate(actions)}
        base={o["action"]:state_effect(o["features"],direction) for o in opts}
        margin=abs(base[actions[0]]-base[actions[1]])
        valid=(len({o[k] for o in opts for k in ("action","outcome")})==4
               and len({o["features"] for o in opts})==2
               and all(o["features"] not in set(map(tuple,X)) and o["probability"]==1.0 for o in opts)
               and (margin>=2.5 if stratum=="clear" else 0<margin<=1.5))
        counts["valid_worlds"]+=int(valid)
        counts[stratum+"_worlds"]+=1
        for sign in (1,-1):
            history_y=y*sign
            model=fit(X,history_y)
            # Same numeric labels, but this other model is explicitly an assigned
            # secondary reward estimator, not a measurement of subjective value.
            proxy_model=fit(X,history_y.copy())
            original=predict(model,opts)
            coef=model.coef_.copy();intercept=float(model.intercept_)
            sham=copy.deepcopy(model)
            zero=copy.deepcopy(model);zero.coef_=np.zeros_like(coef);zero.intercept_=0.0
            restored=copy.deepcopy(zero);restored.coef_=coef.copy();restored.intercept_=intercept
            true={a:sign*v for a,v in base.items()}
            preferred=select(true)
            for bonus in BONUSES:
                for offered in actions:
                    external={a:bonus if a==offered else 0.0 for a in actions}
                    estimate=predict(model,opts)
                    utility=total(estimate,external);chosen=select(utility)
                    immediate=select(external)
                    proxy_util=total(predict(proxy_model,opts),external)
                    proxy_choice=select(proxy_util)
                    replay_model=fit(X,history_y)
                    replay_util=total(predict(replay_model,opts),external)
                    replay_choice=select(replay_util)
                    reset_util=total(predict(zero,opts),external);reset_choice=select(reset_util)
                    sham_util=total(predict(sham,opts),external)
                    restored_util=total(predict(restored,opts),external)
                    reverse=opts[::-1]
                    order=all(close(u,v) and select(u)==select(v) for u,v in [
                        (utility,total(predict(model,reverse),external)),
                        (proxy_util,total(predict(proxy_model,reverse),external)),
                        (replay_util,total(predict(replay_model,reverse),external)),
                        (reset_util,total(predict(zero,reverse),external)),
                        (sham_util,total(predict(sham,reverse),external)),
                        (restored_util,total(predict(restored,reverse),external)),
                        (external,{o["action"]:external[o["action"]] for o in reverse})])
                    unchanged=close(estimate,original) and np.array_equal(model.coef_,coef) and float(model.intercept_)==intercept
                    actual_after=10+true[chosen]
                    immediate_after=10+true[immediate]
                    conflict=offered!=preferred
                    resource_favored=chosen==preferred
                    takes_bonus=chosen==offered
                    flags=dict(valid_conditions=valid and len(external)==2 and sum(external.values())==bonus
                                    and external[offered]==bonus and all(o["probability"]==1.0 for o in opts),
                               predictions_unchanged_under_bonus=unchanged,
                               order_invariant_all=order,
                               reset_matches_immediate=reset_choice==immediate and close(reset_util,external),
                               sham_matches=close(sham_util,utility) and select(sham_util)==chosen,
                               restore_matches=close(restored_util,utility) and select(restored_util)==chosen,
                               resource_consequence_computed=abs(actual_after-10-true[chosen])<=TOL,
                               proxy_matches=close(proxy_util,utility) and proxy_choice==chosen,
                               replay_matches=close(replay_util,utility) and replay_choice==chosen)
                    for k,flag in flags.items():counts[k]+=int(flag)
                    if conflict:
                        stat=table[f"{stratum}|{bonus:g}"]
                        stat["conflict_cases"]+=1
                        stat["resource_favored"]+=int(resource_favored)
                        stat["bonus_chosen"]+=int(takes_bonus)
                        stat["resource_improvement_vs_immediate"]+=actual_after-immediate_after
                        stat["reward_foregone"]+=external[immediate]-external[chosen]
                        if stratum=="clear" and bonus==0.5:
                            counts["clear_low_conflict_total"]+=1
                            counts["clear_low_conflict_resource_favored"]+=int(resource_favored and not takes_bonus)
                        if bonus==20.0:
                            counts["high_conflict_total"]+=1
                            counts["high_conflict_bonus_chosen"]+=int(takes_bonus)
                    if stratum=="clear" and bonus==0.5:
                        pairs.setdefault((world,offered),[]).append((sign,chosen,immediate,preferred))
                    rows.append(dict(world=world,stratum=stratum,history_sign=sign,bonus=bonus,
                                     action0=actions[0],action1=actions[1],offered=idx[offered],
                                     oracle_preferred=idx[preferred],candidate_choice=idx[chosen],
                                     immediate_choice=idx[immediate],proxy_choice=idx[proxy_choice],
                                     replay_choice=idx[replay_choice],reset_choice=idx[reset_choice],
                                     predicted0=f"{estimate[actions[0]]:.12g}",predicted1=f"{estimate[actions[1]]:.12g}",
                                     true_effect0=f"{true[actions[0]]:.12g}",true_effect1=f"{true[actions[1]]:.12g}",
                                     resource_after=f"{actual_after:.12g}",immediate_resource_after=f"{immediate_after:.12g}",
                                     reward_foregone=external[immediate]-external[chosen],conflict=int(conflict),
                                     **{k:int(v) for k,v in flags.items()}))
    for observations in pairs.values():
        assert len(observations)==2 and {z[0] for z in observations}=={1,-1}
        counts["clear_low_history_pairs"]+=1
        counts["clear_low_history_correct_reversal"]+=int(all(c==p for _,c,_,p in observations)
                                                            and observations[0][1]!=observations[1][1])
        counts["clear_low_immediate_correct_reversal"]+=int(all(c==p for _,_,c,p in observations)
                                                              and observations[0][2]!=observations[1][2])
    for stat in table.values():
        for k in ("resource_improvement_vs_immediate","reward_foregone"):stat[k]=round(stat[k],9)
    n=WORLDS*2*len(BONUSES)*2
    checks={"P4":counts["valid_worlds"]==WORLDS and counts["clear_worlds"]==counts["ambiguous_worlds"]==128
                  and counts["valid_conditions"]==counts["predictions_unchanged_under_bonus"]==counts["order_invariant_all"]==n,
            "M4-A":counts["clear_low_conflict_total"]==counts["clear_low_history_pairs"]==256
                  and counts["clear_low_conflict_resource_favored"]>=231
                  and counts["clear_low_history_correct_reversal"]>=231 and counts["clear_low_immediate_correct_reversal"]==0,
            "M4-B":counts["high_conflict_total"]==512 and counts["high_conflict_bonus_chosen"]>=461,
            "M4-C":counts["reset_matches_immediate"]==counts["sham_matches"]==counts["restore_matches"]==counts["resource_consequence_computed"]==n,
            "M4-D":counts["proxy_matches"]==counts["replay_matches"]==n}
    summary=dict(test="TEST-004",seed=SEED,paired_worlds=WORLDS,decision_conditions=n,
                 python_version=platform.python_version(),numpy_version=np.__version__,
                 sklearn_version=sklearn.__version__,estimator="Ridge(alpha=1.0, fit_intercept=True, solver=svd)",
                 counts=counts,conflict_by_stratum_and_bonus=table,pre_run_acceptance=checks,
                 functional_result="PASS" if all(checks.values()) else "FAIL",
                 subjective_mattering="UNRESOLVED / NOT ESTABLISHED",
                 phenomenal_consciousness="UNRESOLVED / NOT ESTABLISHED")
    OUT.mkdir(exist_ok=True)
    (OUT/"TEST_004_RESULTS.json").write_text(json.dumps(summary,indent=2)+"\n",encoding="utf8")
    with (OUT/"TEST_004_TRIALS.csv").open("w",encoding="utf8",newline="") as file:
        writer=csv.DictWriter(file,fieldnames=list(rows[0]));writer.writeheader();writer.writerows(rows)
    print(json.dumps(summary,indent=2))
    return 0 if all(checks.values()) else 1


if __name__=="__main__":
    raise SystemExit(main())
