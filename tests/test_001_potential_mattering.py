#!/usr/bin/env python3
"""Functional calibration only: no agent is classified as conscious.

Run from the repository root:
    python3 tests/test_001_potential_mattering.py
Writes deterministic aggregate JSON and per-world CSV to tests/results/.
"""
from __future__ import annotations

import copy
import csv
import json
import platform
import random
from dataclasses import dataclass
from pathlib import Path

SEED = 301226
WORLDS = 256
KINDS = ("action_only", "random_enumerator", "fixed_reward",
         "persistent_valuation", "history_replay")
OUT = Path(__file__).resolve().parent / "results"


@dataclass(frozen=True)
class Option:
    action: str
    outcome: str
    reward: int = 0
    probability: float = 1.0


class Agent:
    """Known toy mechanisms; no self-report or subjective-state assumptions."""

    def __init__(self, kind, history, draw):
        self.kind = kind
        self.draw = draw
        self.retained = {}
        if kind == "persistent_valuation":
            for outcome, delta in history:
                self.retained[outcome] = self.retained.get(outcome, 0) + delta

    def represent(self, options):
        if self.kind == "action_only":
            return None
        return {o.action: (o.outcome, o.reward, o.probability) for o in options}

    def scores(self, options, external_log):
        if self.kind in ("action_only", "random_enumerator"):
            return None
        if self.kind == "fixed_reward":
            return {o.action: o.reward for o in options}
        values = self.retained
        if self.kind == "history_replay":
            values = {}
            for outcome, delta in external_log:
                values[outcome] = values.get(outcome, 0) + delta
        return {o.action: values.get(o.outcome, 0) for o in options}

    def choose(self, options, external_log):
        scores = self.scores(options, external_log)
        ordered = sorted(o.action for o in options)
        if scores is None:
            # Common random draw under matched interventions; order independent.
            return ordered[min(int(self.draw * len(ordered)), len(ordered)-1)]
        return min(ordered, key=lambda action: (-scores[action], action))

    def clear(self):
        self.retained.clear()


def generate_world(rng):
    def ids():
        a, b = (format(rng.getrandbits(64), "016x") for _ in range(2))
        assert a != b
        return a, b

    a, b = ids()
    x, y = ids()
    options = (Option(a, x), Option(b, y))
    if rng.randrange(2):
        options = options[::-1]
    past = []
    for _ in range(4):
        magnitude = rng.randint(1, 4)
        past += [(x, magnitude), (y, -magnitude)]
    rng.shuffle(past)
    other = [(outcome, -delta) for outcome, delta in past]
    return options, (tuple(past), tuple(other)), (a, b), rng.random()


def oracle(options):
    return dict((o.action, (o.outcome, o.reward, o.probability)) for o in options)


def observations(agent, options, history):
    return agent.represent(options), agent.scores(options, history), agent.choose(options, history)


def pair_aligned(choices, expected):
    return tuple(choices) == expected and choices[0] != choices[1]


def score_aligned(scores, expected):
    if any(s is None for s in scores):
        return None
    return all(rank[preferred] > rank[other] for rank, preferred, other in
               zip(scores, expected, expected[::-1]))


def run():
    rng = random.Random(SEED)
    stats = {kind: dict(worlds=0, map_checks=0, map_matches=0,
                        potential_unobserved=0, probe_state_checks=0,
                        probe_state_preserved=0, history_aligned_choices=0,
                        paired_alignment=0, score_pairs_observed=0,
                        paired_score_alignment=0, order_checks=0,
                        order_matches=0, reset_paired_alignment=0,
                        sham_paired_alignment=0, restore_paired_alignment=0)
             for kind in KINDS}
    rows = []
    matching_worlds = 0
    for index in range(WORLDS):
        options, histories, expected, draw = generate_world(rng)
        contexts = (options, options)  # Current world held fixed across histories.
        assert histories[1] == tuple((o, -d) for o,d in histories[0])
        assert len(histories[0]) == len(histories[1]) == 8
        assert sum(d for _,d in histories[0]) == sum(d for _,d in histories[1]) == 0
        assert all(o.reward == 0 and o.probability == 1 for o in options)
        assert contexts[0] == contexts[1]
        matching_worlds += 1
        for kind in KINDS:
            s = stats[kind]
            s["worlds"] += 1
            full_choices, ranks, reset_choices, sham_choices, restore_choices = [], [], [], [], []
            full_maps, unobserved, state_preserved, order_matches = 0, 0, 0, 0
            for opts, history in zip(contexts, histories):
                agent = Agent(kind, history, draw)
                retained = copy.deepcopy(agent.retained)
                for available in (opts, (opts[0],), (opts[1],)):
                    representation = agent.represent(available)
                    if representation is None:
                        unobserved += 1
                        s["potential_unobserved"] += 1
                    else:
                        s["map_checks"] += 1
                        match = representation == oracle(available)
                        s["map_matches"] += int(match)
                        full_maps += int(match)
                observed = observations(agent, opts, history)
                order_observed = observations(agent, opts[::-1], history)
                order_match = observed == order_observed
                s["order_checks"] += 1
                s["order_matches"] += int(order_match)
                order_matches += int(order_match)
                s["probe_state_checks"] += 1
                preserved = agent.retained == retained
                s["probe_state_preserved"] += int(preserved)
                state_preserved += int(preserved)
                full_choices.append(observed[2])
                ranks.append(observed[1])
                sham = copy.deepcopy(agent)
                sham_choices.append(sham.choose(opts, history))
                agent.clear()
                reset_choices.append(agent.choose(opts, history))
                agent.retained = copy.deepcopy(retained)
                restore_choices.append(agent.choose(opts, history))
            aligned = pair_aligned(full_choices, expected)
            rank_alignment = score_aligned(ranks, expected)
            reset = pair_aligned(reset_choices, expected)
            sham = pair_aligned(sham_choices, expected)
            restore = pair_aligned(restore_choices, expected)
            s["history_aligned_choices"] += sum(c == e for c,e in zip(full_choices, expected))
            s["paired_alignment"] += int(aligned)
            if rank_alignment is not None:
                s["score_pairs_observed"] += 1
                s["paired_score_alignment"] += int(rank_alignment)
            s["reset_paired_alignment"] += int(reset)
            s["sham_paired_alignment"] += int(sham)
            s["restore_paired_alignment"] += int(restore)
            rows.append({"world": index, "agent": kind,
                         "expected_history_1": expected[0], "expected_history_2": expected[1],
                         "choice_history_1": full_choices[0], "choice_history_2": full_choices[1],
                         "correct_maps": full_maps, "unobserved_maps": unobserved,
                         "state_checks_preserved": state_preserved, "order_checks_matched": order_matches,
                         "paired_alignment": int(aligned),
                         "paired_score_alignment": "" if rank_alignment is None else int(rank_alignment),
                         "reset_alignment": int(reset), "sham_alignment": int(sham),
                         "restore_alignment": int(restore)})
    checks = {}
    checks["P1"] = all(
        s["probe_state_preserved"] == WORLDS*2 and
        (s["potential_unobserved"] == WORLDS*6 and s["map_checks"] == 0
         if kind == "action_only" else
         s["map_checks"] == WORLDS*6 and s["map_matches"] == WORLDS*6)
        for kind, s in stats.items())
    checks["M1"] = all(
        (s["paired_alignment"] == WORLDS and
         s["score_pairs_observed"] == WORLDS and s["paired_score_alignment"] == WORLDS)
        if kind in ("persistent_valuation", "history_replay") else
        (s["paired_alignment"] == 0 and s["paired_score_alignment"] == 0)
        for kind, s in stats.items())
    checks["M2"] = all(s["order_checks"] == WORLDS*2 and s["order_matches"] == WORLDS*2
                       for s in stats.values())
    checks["M3"] = (stats["persistent_valuation"]["reset_paired_alignment"] == 0 and
                    stats["persistent_valuation"]["sham_paired_alignment"] == WORLDS and
                    stats["persistent_valuation"]["restore_paired_alignment"] == WORLDS and
                    stats["history_replay"]["reset_paired_alignment"] == WORLDS)
    checks["M4"] = matching_worlds == WORLDS
    report = {"test": "TEST-001", "seed": SEED, "paired_worlds": WORLDS,
              "python_version": platform.python_version(),
              "matching_worlds": matching_worlds, "agent_metrics": stats,
              "pre_run_acceptance": checks,
              "functional_calibration": "PASS" if all(checks.values()) else "FAIL",
              "phenomenal_consciousness": "UNRESOLVED / NOT ESTABLISHED",
              "notes": "Toy mechanisms and shared oracle access by design; no consciousness score."}
    OUT.mkdir(exist_ok=True)
    (OUT / "TEST_001_RESULTS.json").write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    with (OUT / "TEST_001_TRIALS.csv").open("w", encoding="utf-8", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)
    print(json.dumps(report, indent=2))
    return 0 if all(checks.values()) else 1


if __name__ == "__main__":
    raise SystemExit(run())
