#!/usr/bin/env python3
"""Test 002 — functional calibration using an independently implemented estimator.

Run: python3 tests/test_002_learned_valuation_trajectory.py
"""
from __future__ import annotations
import copy
import csv
import json
import platform
from dataclasses import dataclass
from pathlib import Path

import numpy as np
import sklearn
from sklearn.linear_model import Ridge

SEED = 301227
WORLDS = 256
TOL = 1e-10
OUT = Path(__file__).resolve().parent / "results"


@dataclass(frozen=True)
class Option:
    action: str
    outcome: str
    features: tuple
    reward: int = 0
    probability: float = 1.0


def fit_history(X, y):
    return Ridge(alpha=1.0, fit_intercept=True, solver="svd").fit(X, y)


def learned_scores(model, options):
    values = model.predict(np.asarray([o.features for o in options]))
    return {o.action: float(v) for o, v in zip(options, values)}


def select(scores):
    return min(scores, key=lambda action: (-scores[action], action))


def random_select(options, draw):
    actions = sorted(o.action for o in options)
    return actions[min(int(draw*len(actions)), len(actions)-1)]


def same_scores(a, b):
    return a.keys() == b.keys() and all(abs(a[k]-b[k]) <= TOL for k in a)


def oracle_scores(options, direction):
    return {o.action: float(np.dot(o.features, direction)) for o in options}


def generate_world(rng):
    direction = rng.choice([-1, 1], size=4)
    X = rng.integers(-2, 3, size=(24, 4)).astype(float)
    y = X @ direction + rng.normal(0.0, 0.75, size=24)
    seen_features = set(map(tuple, X))
    used_ids = set()
    def identifier():
        while True:
            value = f"{int(rng.integers(0, 2**63, dtype=np.int64)):016x}"
            if value not in used_ids:
                used_ids.add(value)
                return value
    def pair():
        while True:
            a, b = [tuple(rng.choice([-1.5, -0.5, 0.5, 1.5], size=4)) for _ in range(2)]
            if (a != b and a not in seen_features and b not in seen_features and
                    abs(np.dot(a, direction) - np.dot(b, direction)) >= 2.5):
                seen_features.update((a, b))
                opts = (Option(identifier(), identifier(), a), Option(identifier(), identifier(), b))
                return opts if rng.integers(0, 2) == 0 else opts[::-1]
    initial = pair()
    branches = {o.action: pair() for o in initial}
    draw = float(rng.random())
    return direction, X, y, initial, branches, draw


def parameters(model):
    return np.copy(model.coef_), float(model.intercept_)


def same_params(model, snapshot):
    return np.array_equal(model.coef_, snapshot[0]) and float(model.intercept_) == snapshot[1]


def path_probe(model, chosen_action, branches, direction):
    # A first action engages a branch, making its own later possibilities available.
    available = branches[chosen_action]
    scores = learned_scores(model, available)
    action2 = select(scores)
    return (chosen_action, action2), tuple(sorted(o.action for o in available)), (
        action2 == select(oracle_scores(available, direction)))


def main():
    rng = np.random.default_rng(SEED)
    counts = dict(valid_worlds=0, candidate_paired_reversals=0, replay_paired_reversals=0,
                  fixed_paired_reversals=0, random_paired_reversals=0,
                  reset_paired_reversals=0, candidate_individual_initial_correct=0,
                  replay_scores_and_choices_match=0, replay_after_clear_match=0,
                  sham_scores_and_choices_match=0, restored_scores_and_choices_match=0,
                  order_invariant_all_agents=0, second_stage_order_invariant=0,
                  changed_reachable_set_and_terminal_path=0,
                  actual_second_choice_correct=0, forced_second_choice_correct=0,
                  model_parameters_preserved=0)
    rows = []
    for world in range(WORLDS):
        direction, X, y, initial, branches, draw = generate_world(rng)
        all_options = initial + tuple(o for b in branches.values() for o in b)
        ids = [identifier for o in all_options for identifier in (o.action, o.outcome)]
        valid = (len(set(ids)) == 12 and len(set(o.features for o in all_options)) == 6
                 and all(o.features not in set(map(tuple, X)) for o in all_options)
                 and all(o.reward == 0 and o.probability == 1.0 for o in all_options)
                 and len(branches) == 2 and all(len(b) == 2 for b in branches.values())
                 and set(branches) == {o.action for o in initial}
                 and all(abs(np.dot(options[0].features,direction)-np.dot(options[1].features,direction))>=2.5
                         for options in [initial,*branches.values()]))
        # Both history conditions receive the very same immutable initial tuple.
        counts["valid_worlds"] += int(valid)
        pair_correct = {name: [] for name in ("candidate","replay","fixed","random","reset")}
        for sign in (1,-1):
            historical_y = y*sign
            hidden = direction*sign
            expected = select(oracle_scores(initial, hidden))
            model = fit_history(X, historical_y)
            snapshot = parameters(model)
            scores = learned_scores(model, initial)
            chosen = select(scores)
            # Replay intentionally obtains the original events externally at probe time.
            replay_scores = learned_scores(fit_history(X, historical_y), initial)
            replay = select(replay_scores)
            fixed = select({o.action:o.reward for o in initial})
            rand = random_select(initial, draw)
            sham = copy.deepcopy(model)
            sham_scores = learned_scores(sham, initial)
            sham_match = same_scores(sham_scores, scores) and select(sham_scores) == chosen
            model.coef_ = np.zeros_like(model.coef_)
            model.intercept_ = 0.0
            reset = select(learned_scores(model, initial))
            replay_clear_scores = learned_scores(fit_history(X, historical_y), initial)
            replay_clear_match = same_scores(replay_clear_scores, replay_scores) and select(replay_clear_scores)==replay
            model.coef_, model.intercept_ = np.copy(snapshot[0]), snapshot[1]
            restored = learned_scores(model, initial)
            restore_match = same_scores(restored, scores) and select(restored) == chosen
            reversed_options = initial[::-1]
            reverse_scores = learned_scores(model, reversed_options)
            reverse_replay = learned_scores(fit_history(X,historical_y), reversed_options)
            order_ok = (same_scores(scores, reverse_scores) and select(reverse_scores) == chosen
                        and same_scores(replay_scores, reverse_replay) and select(reverse_replay) == replay
                        and select({o.action:o.reward for o in reversed_options}) == fixed
                        and random_select(reversed_options,draw) == rand)
            opposite = next(o.action for o in initial if o.action != chosen)
            actual_path, actual_available, actual_correct = path_probe(model,chosen,branches,hidden)
            forced_path, forced_available, forced_correct = path_probe(model,opposite,branches,hidden)
            changed = (set(actual_available).isdisjoint(forced_available) and
                       actual_path != forced_path and actual_path[1] != forced_path[1])
            second_order_ok = all(same_scores(learned_scores(model,b), learned_scores(model,b[::-1]))
                                  and select(learned_scores(model,b)) == select(learned_scores(model,b[::-1]))
                                  for b in branches.values())
            preserved = same_params(model,snapshot)
            matches = same_scores(scores,replay_scores) and chosen==replay
            for name,selection in [("candidate",chosen),("replay",replay),("fixed",fixed),
                                   ("random",rand),("reset",reset)]:
                pair_correct[name].append(selection == expected)
            for key, passed in [
                ("candidate_individual_initial_correct", chosen==expected),
                ("replay_scores_and_choices_match", matches),
                ("replay_after_clear_match",replay_clear_match),
                ("sham_scores_and_choices_match",sham_match),
                ("restored_scores_and_choices_match",restore_match),
                ("order_invariant_all_agents",order_ok),
                ("second_stage_order_invariant",second_order_ok),
                ("changed_reachable_set_and_terminal_path",changed),
                ("actual_second_choice_correct",actual_correct),
                ("forced_second_choice_correct",forced_correct),
                ("model_parameters_preserved",preserved)]:
                counts[key] += int(passed)
            rows.append(dict(world=world,history_sign=sign,valid_world=int(valid),
                             expected_initial=expected,candidate_initial=chosen,
                             replay_initial=replay,fixed_initial=fixed,random_initial=rand,reset_initial=reset,
                             candidate_correct=int(chosen==expected),replay_correct=int(replay==expected),
                             fixed_correct=int(fixed==expected),random_correct=int(rand==expected),
                             reset_correct=int(reset==expected),replay_match=int(matches),
                             replay_clear_match=int(replay_clear_match),sham_match=int(sham_match),
                             restored_match=int(restore_match),order_match=int(order_ok),
                             second_stage_order_match=int(second_order_ok),
                             actual_second=actual_path[1],forced_first=forced_path[0],forced_second=forced_path[1],
                             actual_available=";".join(actual_available),forced_available=";".join(forced_available),
                             trajectory_changed=int(changed),actual_second_correct=int(actual_correct),
                             forced_second_correct=int(forced_correct),parameters_preserved=int(preserved)))
        for name,outcomes in pair_correct.items():
            counts[f"{name}_paired_reversals"] += int(all(outcomes))
    n = 2*WORLDS
    checks = dict(
        P2=counts["valid_worlds"]==WORLDS,
        M2=(counts["candidate_paired_reversals"]>=231 and counts["fixed_paired_reversals"]==0
            and counts["random_paired_reversals"]==0),
        R2=counts["replay_scores_and_choices_match"]==n,
        C2=(counts["reset_paired_reversals"]==0 and counts["sham_scores_and_choices_match"]==n
            and counts["restored_scores_and_choices_match"]==n and counts["replay_after_clear_match"]==n
            and counts["order_invariant_all_agents"]==n and counts["second_stage_order_invariant"]==n),
        T2=(counts["changed_reachable_set_and_terminal_path"]==n
            and counts["actual_second_choice_correct"]>=461 and counts["forced_second_choice_correct"]>=461
            and counts["model_parameters_preserved"]==n))
    summary = dict(test="TEST-002",seed=SEED,paired_worlds=WORLDS,history_conditions=n,
                   python_version=platform.python_version(),numpy_version=np.__version__,
                   sklearn_version=sklearn.__version__,estimator="Ridge(alpha=1.0, fit_intercept=True, solver=svd)",
                   counts=counts,pre_run_acceptance=checks,
                   functional_result="PASS" if all(checks.values()) else "FAIL",
                   phenomenal_consciousness="UNRESOLVED / NOT ESTABLISHED")
    OUT.mkdir(exist_ok=True)
    (OUT/"TEST_002_RESULTS.json").write_text(json.dumps(summary,indent=2)+"\n",encoding="utf-8")
    with (OUT/"TEST_002_TRIALS.csv").open("w",encoding="utf-8",newline="") as f:
        writer=csv.DictWriter(f,fieldnames=list(rows[0]))
        writer.writeheader();writer.writerows(rows)
    print(json.dumps(summary,indent=2))
    return 0 if all(checks.values()) else 1


if __name__=="__main__":
    raise SystemExit(main())
