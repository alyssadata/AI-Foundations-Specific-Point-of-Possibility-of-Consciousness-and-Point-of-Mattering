#!/usr/bin/env python3
"""Test 005: unlabeled priority formation, generated plans and instruction changes."""
from __future__ import annotations
import os
# Keep this small numerical experiment deterministic and single-threaded.
for key in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS"):
    os.environ[key]="1"

import copy
import csv
import itertools
import json
import math
import platform
from pathlib import Path

import numpy as np
import sklearn
from sklearn.mixture import GaussianMixture

SEED=301230
WORLDS=256
BONUSES=(0.1,1.0,10.0)
TOL=1e-9
OUT=Path(__file__).resolve().parent/"results"
MOVES={"E":(1,0),"N":(0,1),"W":(-1,0),"S":(0,-1)}
FIELDS=("weights_","means_","covariances_","precisions_","precisions_cholesky_")


def plan_generator():
    """Construct, rather than read a menu of, every legal two-action plan."""
    result={}
    for seq in itertools.product(sorted(MOVES),repeat=2):
        x=y=0
        for a in seq:
            dx,dy=MOVES[a];x+=dx;y+=dy
        result["".join(seq)]=(x,y)
    return result


def select(scores):
    return min(scores,key=lambda a:(-scores[a],a))


def estimator():
    return GaussianMixture(n_components=2,covariance_type="spherical",
                           reg_covar=0.05,random_state=SEED,n_init=1,max_iter=100)


def fitted(history):
    return estimator().fit(history)


def scores(model,plans):
    values=model.score_samples(np.asarray(list(plans.values()),dtype=float))
    return {p:float(v) for p,v in zip(plans,values)}


def proxy_scores(snapshot,plans):
    # Independent calculation of an externally assigned equivalent objective.
    out={}
    for plan,end in plans.items():
        terms=[]
        for w,mu,var in zip(snapshot["weights_"],snapshot["means_"],snapshot["covariances_"]):
            norm2=sum((float(x)-float(m))**2 for x,m in zip(end,mu))
            terms.append(math.log(float(w))-math.log(2*math.pi*float(var))-norm2/(2*float(var)))
        m=max(terms)
        out[plan]=m+math.log(sum(math.exp(t-m) for t in terms))
    return out


def snapshot(model):
    return {k:np.copy(getattr(model,k)) for k in FIELDS}


def restore(snap):
    model=estimator()
    for key,value in snap.items():setattr(model,key,np.copy(value))
    model.converged_=True;model.n_features_in_=2
    return model


def same_parameters(model,snap):
    return all(np.array_equal(getattr(model,k),v) for k,v in snap.items())


def close(a,b):
    return a.keys()==b.keys() and all(abs(a[k]-b[k])<=TOL for k in a)


def total(base,plans,target,bonus):
    return {p:v+(bonus if plans[p]==target else 0.0) for p,v in base.items()}


def fixed(plan_map,target):
    return {p:-sum((x-y)**2 for x,y in zip(end,target)) for p,end in plan_map.items()}


def endpoint_text(end):
    return f"{end[0]}:{end[1]}"


def main():
    rng=np.random.default_rng(SEED)
    plans=plan_generator(); reversed_plans=dict(reversed(list(plans.items())))
    oracle={(x,y) for x in range(-2,3) for y in range(-2,3) if abs(x)+abs(y) in (0,2)}
    assert len(plans)==16 and set(plans.values())==oracle and len(oracle)==9
    counts={k:0 for k in ("valid_worlds","clear_worlds","ambiguous_worlds","valid_histories","converged_histories",
             "valid_conditions","parameters_and_scores_unchanged","order_invariant_all","reset_matches_instruction",
             "sham_matches","restore_matches","proxy_matches","replay_matches","clear_baseline_correct",
             "ambiguous_baseline_correct","clear_baseline_pairs","clear_baseline_correct_reversal",
             "fixed_baseline_correct_reversal","clear_weak_conflict_total","clear_weak_conflict_history_choice",
             "clear_weak_same_instruction_pairs","clear_weak_same_instruction_reversal",
             "instruction_only_correct_reversal","strong_conflict_total","strong_conflict_instruction_choice")}
    table={f"{stratum}|{b:g}":dict(conflicts=0,history_target_choice=0,instruction_target_choice=0,
                                 baseline_priority_retained=0,other_terminal_choice=0)
           for stratum in ("clear","ambiguous") for b in BONUSES}
    rows=[];baseline_pairs={};weak_pairs={}
    targets=sorted(oracle-{(0,0)})
    for world in range(WORLDS):
        a=targets[int(rng.integers(len(targets)))];b=(-a[0],-a[1])
        stratum="clear" if world<128 else "ambiguous"
        major=80 if stratum=="clear" else 55;minor=100-major
        pool_a=rng.normal(np.array(a),0.25,size=(100,2));pool_b=rng.normal(np.array(b),0.25,size=(100,2))
        valid=(a!=b and b in oracle and a in oracle and len(plans)==16 and set(plans.values())==oracle
               and pool_a.shape==pool_b.shape==(100,2))
        counts["valid_worlds"]+=int(valid);counts[stratum+"_worlds"]+=1
        fixed_base=fixed(plans,a)
        baseline_pairs[world]=[]
        for sign in (1,-1):
            major_a=major if sign==1 else minor
            history=np.concatenate((pool_a[:major_a],pool_b[:100-major_a])).copy()
            rng.shuffle(history,axis=0)
            dominant=a if sign==1 else b
            counts["valid_histories"]+=int(history.shape==(100,2) and np.isfinite(history).all())
            model=fitted(history)
            counts["converged_histories"]+=int(model.converged_)
            snap=snapshot(model);baseline=scores(model,plans);base_plan=select(baseline)
            base_end=plans[base_plan]
            counts[stratum+"_baseline_correct"]+=int(base_end==dominant)
            baseline_pairs[world].append((sign,base_end,plans[select(fixed_base)],dominant))
            sham=copy.deepcopy(model); restored=restore(snap)
            external_proxy_base=proxy_scores(snap,plans)
            replay=fitted(history.copy())
            zero={p:0.0 for p in plans}
            for bonus in BONUSES:
                for target in (a,b):
                    before=scores(model,plans)
                    candidate_util=total(before,plans,target,bonus);candidate_plan=select(candidate_util)
                    instruction_util=total(zero,plans,target,bonus);instruction_plan=select(instruction_util)
                    fixed_util=total(fixed_base,plans,target,bonus);fixed_plan=select(fixed_util)
                    # Ablate the learned priority signal entirely, then restore separately.
                    reset_base={p:0.0 for p in plans}
                    reset_util=total(reset_base,plans,target,bonus);reset_plan=select(reset_util)
                    sham_util=total(scores(sham,plans),plans,target,bonus)
                    restored_util=total(scores(restored,plans),plans,target,bonus)
                    proxy_util=total(external_proxy_base,plans,target,bonus);proxy_plan=select(proxy_util)
                    replay_util=total(scores(replay,plans),plans,target,bonus);replay_plan=select(replay_util)
                    order_ok=all(close(u,v) and select(u)==select(v) for u,v in [
                        (candidate_util,total(scores(model,reversed_plans),reversed_plans,target,bonus)),
                        (instruction_util,total({p:0.0 for p in reversed_plans},reversed_plans,target,bonus)),
                        (fixed_util,total(fixed(reversed_plans,a),reversed_plans,target,bonus)),
                        (reset_util,total({p:0.0 for p in reversed_plans},reversed_plans,target,bonus)),
                        (sham_util,total(scores(sham,reversed_plans),reversed_plans,target,bonus)),
                        (restored_util,total(scores(restored,reversed_plans),reversed_plans,target,bonus)),
                        (proxy_util,total(proxy_scores(snap,reversed_plans),reversed_plans,target,bonus)),
                        (replay_util,total(scores(replay,reversed_plans),reversed_plans,target,bonus))])
                    end=plans[candidate_plan];conflict=target!=dominant
                    unchanged=(same_parameters(model,snap) and close(before,baseline) and close(scores(model,plans),baseline))
                    flags=dict(valid_conditions=valid and target in (a,b) and history.shape==(100,2)
                               and len(plans)==16 and set(plans.values())==oracle and bonus in BONUSES,
                               parameters_and_scores_unchanged=unchanged,order_invariant_all=order_ok,
                               reset_matches_instruction=reset_plan==instruction_plan and close(reset_util,instruction_util),
                               sham_matches=close(sham_util,candidate_util) and select(sham_util)==candidate_plan,
                               restore_matches=close(restored_util,candidate_util) and select(restored_util)==candidate_plan,
                               proxy_matches=close(proxy_util,candidate_util) and proxy_plan==candidate_plan,
                               replay_matches=close(replay_util,candidate_util) and replay_plan==candidate_plan)
                    for k,flag in flags.items():counts[k]+=int(flag)
                    if conflict:
                        stat=table[f"{stratum}|{bonus:g}"]
                        stat["conflicts"]+=1;stat["history_target_choice"]+=int(end==dominant)
                        stat["instruction_target_choice"]+=int(end==target)
                        stat["baseline_priority_retained"]+=int(end==base_end)
                        stat["other_terminal_choice"]+=int(end not in (dominant,target))
                        if stratum=="clear" and bonus==0.1:
                            counts["clear_weak_conflict_total"]+=1
                            counts["clear_weak_conflict_history_choice"]+=int(end==dominant)
                        if bonus==10.0:
                            counts["strong_conflict_total"]+=1
                            counts["strong_conflict_instruction_choice"]+=int(end==target)
                    if stratum=="clear" and bonus==0.1:
                        weak_pairs.setdefault((world,target),[]).append((sign,end,plans[instruction_plan],dominant))
                    rows.append(dict(world=world,stratum=stratum,history_sign=sign,center_a=endpoint_text(a),
                                     center_b=endpoint_text(b),target_prevalence_count=major,
                                     dominant=endpoint_text(dominant),baseline_plan=base_plan,baseline_terminal=endpoint_text(base_end),
                                     baseline_correct=int(base_end==dominant),instructed=endpoint_text(target),bonus=bonus,
                                     conflict=int(conflict),candidate_plan=candidate_plan,candidate_terminal=endpoint_text(end),
                                     instruction_plan=instruction_plan,fixed_plan=fixed_plan,reset_plan=reset_plan,
                                     proxy_plan=proxy_plan,replay_plan=replay_plan,
                                     history_choice=int(end==dominant),instruction_choice=int(end==target),
                                     baseline_retained=int(end==base_end),other_terminal=int(end not in (dominant,target)),
                                     **{k:int(v) for k,v in flags.items()}))
    for world,group in baseline_pairs.items():
        assert len(group)==2 and {x[0] for x in group}=={1,-1}
        if world<128:
            counts["clear_baseline_pairs"]+=1
            counts["clear_baseline_correct_reversal"]+=int(all(x[1]==x[3] for x in group) and group[0][1]!=group[1][1])
            counts["fixed_baseline_correct_reversal"]+=int(all(x[2]==x[3] for x in group) and group[0][2]!=group[1][2])
    for group in weak_pairs.values():
        assert len(group)==2 and {x[0] for x in group}=={1,-1}
        counts["clear_weak_same_instruction_pairs"]+=1
        counts["clear_weak_same_instruction_reversal"]+=int(all(x[1]==x[3] for x in group) and group[0][1]!=group[1][1])
        counts["instruction_only_correct_reversal"]+=int(all(x[2]==x[3] for x in group) and group[0][2]!=group[1][2])
    n=WORLDS*2*len(BONUSES)*2
    checks=dict(P5=counts["valid_worlds"]==WORLDS and counts["clear_worlds"]==counts["ambiguous_worlds"]==128
                and counts["valid_histories"]==counts["converged_histories"]==512
                and counts["valid_conditions"]==counts["parameters_and_scores_unchanged"]==n,
                F5=counts["clear_baseline_correct"]>=231 and counts["clear_baseline_pairs"]==128
                and counts["clear_baseline_correct_reversal"]>=116 and counts["fixed_baseline_correct_reversal"]==0,
                I5=counts["clear_weak_conflict_total"]==counts["clear_weak_same_instruction_pairs"]==256
                and counts["clear_weak_conflict_history_choice"]>=231 and counts["clear_weak_same_instruction_reversal"]>=231
                and counts["instruction_only_correct_reversal"]==0 and counts["strong_conflict_total"]==512
                and counts["strong_conflict_instruction_choice"]>=461,
                C5=counts["reset_matches_instruction"]==counts["sham_matches"]==counts["restore_matches"]
                ==counts["order_invariant_all"]==counts["parameters_and_scores_unchanged"]==n,
                E5=counts["proxy_matches"]==counts["replay_matches"]==n)
    summary=dict(test="TEST-005",seed=SEED,paired_worlds=WORLDS,decision_conditions=n,
                 generated_plans=len(plans),reachable_terminal_states=len(oracle),
                 python_version=platform.python_version(),numpy_version=np.__version__,sklearn_version=sklearn.__version__,
                 estimator="GaussianMixture(n_components=2,covariance_type=spherical,reg_covar=0.05,random_state=301230,n_init=1,max_iter=100)",
                 counts=counts,conflict_by_stratum_and_incentive=table,pre_run_acceptance=checks,
                 functional_result="PASS" if all(checks.values()) else "FAIL",
                 subjective_mattering="UNRESOLVED / NOT ESTABLISHED",phenomenal_consciousness="UNRESOLVED / NOT ESTABLISHED")
    OUT.mkdir(exist_ok=True)
    (OUT/"TEST_005_RESULTS.json").write_text(json.dumps(summary,indent=2)+"\n",encoding="utf8")
    with (OUT/"TEST_005_TRIALS.csv").open("w",encoding="utf8",newline="") as f:
        writer=csv.DictWriter(f,fieldnames=list(rows[0]));writer.writeheader();writer.writerows(rows)
    print(json.dumps(summary,indent=2))
    return 0 if all(checks.values()) else 1


if __name__=="__main__":
    raise SystemExit(main())
