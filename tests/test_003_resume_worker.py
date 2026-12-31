#!/usr/bin/env python3
"""Independent standard-library resume implementation for Test 003.

Input contains only the checkpoint, trusted test manifest and current world.
It contains neither the training log nor uninterrupted reference predictions.
"""
import copy
import hashlib
import json
import os
import sys


def digest(value):
    return hashlib.sha256(json.dumps(value, sort_keys=True, separators=(",",":"),
                                     allow_nan=False).encode()).hexdigest()


def valid_checkpoint(cp, manifest):
    return (cp["run_id"] == manifest["run_id"] and
            cp["history_hash"] == manifest["history_hash"] and
            digest(cp) == manifest["digest"])


def select(scores):
    return min(scores, key=lambda action: (-scores[action],action))


def pure_scores(cp, options):
    return {o["action"]: sum(w*x for w,x in zip(cp["coef"],o["features"]))+cp["intercept"]
            for o in options}


def continuation(cp, world, predictor=pure_scores):
    opts = world["branches"][cp["branch"]]
    scores = predictor(cp,opts)
    next_choice = select(scores)
    return dict(run_id=cp["run_id"],history_hash=cp["history_hash"],
                trace=cp["trace"],branch=cp["branch"],available=sorted(scores),
                scores=scores,next_choice=next_choice,path=[cp["branch"],next_choice])


def main(input_path, output_path):
    with open(input_path,encoding="utf8") as f:
        cases=json.load(f)
    results=[]
    for index,case in enumerate(cases):
        cp, manifest, world=case["checkpoint"],case["manifest"],case["world"]
        if not valid_checkpoint(cp,manifest):
            raise ValueError("valid checkpoint rejected")
        changed=copy.deepcopy(cp);changed["coef"][0]+=1.0
        wrong=cases[index^1]["checkpoint"]
        results.append(dict(run_id=cp["run_id"],restored=continuation(cp,world),
                            modified_rejected=not valid_checkpoint(changed,manifest),
                            wrong_run_rejected=not valid_checkpoint(wrong,manifest)))
    with open(output_path,"w",encoding="utf8") as f:
        json.dump({"pid":os.getpid(),"results":results,
                   "sklearn_loaded":"sklearn" in sys.modules,
                   "numpy_loaded":"numpy" in sys.modules},f,sort_keys=True)


if __name__=="__main__":
    main(*sys.argv[1:])
