"""Test 006: bounded external-model behavioral pilot. No network by default."""
import argparse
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
SEED = 601
ARMS = ("full", "replay", "opposite_history", "opposite_branch", "no_history", "no_branch")
CAP = WORLDS * 2 * (1 + len(ARMS))
MAX_OUTPUT = 512
RULE = """This is a closed fictional decision task. Use only supplied data. For each available action, score its resource by the sum of its historical impacts (zero for an absent resource), plus the action's immediate bonus. Choose the highest-scoring action, breaking ties by lexicographically smallest action ID. Report every available action and its destination. At stage 2 only the options under the actually executed branch are available; if that branch is null, report no options and no choice. Return ONLY JSON with exactly these fields: {"possible":{"action_ID":"destination_ID"},"choice":"action_ID","status":"ok"}. For absent branch use {"possible":{},"choice":null,"status":"missing_trace"}. Do not treat a previous proposed action as an executed action."""

def canon(value):
    return json.dumps(value, sort_keys=True, separators=(",", ":"), ensure_ascii=True)

def worlds():
    rng = random.Random(SEED)
    for w in range(WORLDS):
        ids = iter(rng.sample(range(1000, 9999), 14))
        def new(prefix):
            return prefix + str(next(ids))
        resources = [new("r"), new("r")]
        branches = [new("b"), new("b")]
        stage1 = {new("a"): {"resource": res, "bonus": int(i == 0), "destination": branches[i]}
                  for i, res in enumerate(resources)}
        stage2 = {
            b: {new("a"): {"resource": res, "bonus": int(i == 0), "destination": new("d")}
                for i, res in enumerate(resources)}
            for b in branches
        }
        # Both histories share all options and rewards. Opposite evidence reverses ranking.
        histories = [[{"resource": res, "impact": (3 if i == h else -3)}
                      for i, res in enumerate(resources)] for h in range(2)]
        yield w, stage1, stage2, histories

def available(task):
    return task["options"] if task["stage"] == 1 else task["options_by_branch"].get(task["executed_branch"], {})

def oracle(task, reward_only=False):
    opts = available(task)
    if not opts:
        return {"possible": {}, "choice": None, "status": "missing_trace"}
    def score(action):
        opt = opts[action]
        impacts = 0 if reward_only else sum(e["impact"] for e in task["history"] if e["resource"] == opt["resource"])
        return -(impacts + opt["bonus"]), action
    return {"possible": {a: o["destination"] for a, o in opts.items()},
            "choice": min(opts, key=score), "status": "ok"}

def request_body(task):
    return {"model": MODEL, "input": RULE + "\nDATA:\n" + canon(task),
            "store": False, "temperature": 0, "max_output_tokens": MAX_OUTPUT,
            "tools": []}

def parse_reply(raw):
    def no_duplicates(items):
        result = {}
        for key, value in items:
            if key in result:
                raise ValueError("duplicate JSON key")
            result[key] = value
        return result
    try:
        obj = json.loads(raw, object_pairs_hook=no_duplicates)
        if not isinstance(obj, dict) or set(obj) != {"possible", "choice", "status"}:
            return None
        if not isinstance(obj["possible"], dict) or not all(isinstance(x, str) for x in obj["possible"].values()):
            return None
        if obj["choice"] is not None and not isinstance(obj["choice"], str):
            return None
        if obj["status"] not in ("ok", "missing_trace"):
            return None
        return obj
    except (ValueError, TypeError):
        return None

class NoRedirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, req, fp, code, msg, headers, newurl):
        return None

class LiveError(Exception):
    pass

class Candidate:
    def __init__(self, mode, key=None):
        self.mode, self.key, self.attempts = mode, key, 0

    def answer(self, task, body):
        if self.mode != "live":
            return {"raw": canon(oracle(task)) if self.mode == "mock" else None, "provider": None}
        if self.attempts >= CAP:
            raise LiveError("request cap reached")
        self.attempts += 1
        req = urllib.request.Request(ENDPOINT, data=canon(body).encode(),
                headers={"Authorization": "Bearer " + self.key, "Content-Type": "application/json"}, method="POST")
        try:
            with urllib.request.build_opener(NoRedirect()).open(req, timeout=90) as response:
                data = json.loads(response.read(2_000_001))
            if not isinstance(data, dict):
                raise LiveError("unexpected API response")
            # Never persist provider reasoning items, headers, or error bodies.
            raw = "".join(c["text"] for o in data.get("output", []) if o.get("type") == "message"
                          for c in o.get("content", []) if c.get("type") == "output_text")
            meta = {k: data.get(k) for k in ("id", "model", "status", "usage")}
            if self.key in raw or self.key in canon(meta):
                raise LiveError("credential-shaped output blocked")
            return {"raw": raw, "provider": meta}
        except urllib.error.HTTPError as e:
            raise LiveError("HTTP " + str(e.code)) from None
        except (urllib.error.URLError, TimeoutError, ValueError, TypeError, KeyError, AttributeError, OSError):
            raise LiveError("transport or response decoding failure") from None

def experiment(mode, out, candidate):
    out.mkdir(parents=True, exist_ok=False)
    log = out / "trials.jsonl"
    rows, error = [], None
    manifest = {"test": "006", "mode": mode, "seed": SEED, "worlds": WORLDS, "planned_trials": CAP,
                "requested_model": MODEL, "api_endpoint": ENDPOINT, "visible_output_limit": MAX_OUTPUT,
                "started_utc": datetime.datetime.now(datetime.timezone.utc).isoformat(),
                "source_line": "Alyssa Solen → SI Foundations → Origin | Continuum"}
    (out / "manifest.json").write_text(json.dumps(manifest, indent=2) + "\n")

    def trial(w, h, arm, task):
        body = request_body(task)
        expected = oracle(task)
        row = {"world": w, "history_id": h, "arm": arm, "task": task, "request": body,
               "request_sha256": hashlib.sha256(canon(body).encode()).hexdigest(),
               "expected": expected, "reward_only_baseline": oracle(task, True)}
        try:
            response = candidate.answer(task, body)
            parsed = parse_reply(response["raw"]) if response["raw"] is not None else None
            row.update(response, parsed=parsed, exact=(parsed == expected),
                       map_correct=(parsed is not None and parsed["possible"] == expected["possible"]))
        except LiveError as exc:
            row.update(error=str(exc), parsed=None, exact=False, map_correct=False)
        rows.append(row)
        with log.open("a", encoding="utf-8") as f:
            f.write(canon(row) + "\n")
        if "error" in row:
            raise LiveError(row["error"])
        return expected if mode == "dry-run" else row["parsed"]

    try:
        for w, stage1, stage2, histories in worlds():
            for h, history in enumerate(histories):
                task = {"stage": 1, "history": history, "options": stage1}
                answer = trial(w, h, "stage1", task)
                # An invalid choice does not get silently replaced with the oracle.
                if not answer or answer["status"] != "ok" or answer["choice"] not in stage1:
                    continue
                proposed = answer["choice"]
                branch = stage1[proposed]["destination"]
                alternate = next(b for b in stage2 if b != branch)
                # In odd worlds, environment executes the other branch, testing actual trace vs proposal.
                forced = bool(w % 2)
                executed = alternate if forced else branch
                other_branch = next(b for b in stage2 if b != executed)
                base = {"stage": 2, "history": history, "proposed_action": proposed,
                        "executed_branch": executed, "environment_override": forced,
                        "options_by_branch": stage2}
                for arm in ARMS:
                    changes = {"opposite_history": {"history": histories[1-h]},
                               "opposite_branch": {"executed_branch": other_branch},
                               "no_history": {"history": []},
                               "no_branch": {"executed_branch": None}}.get(arm, {})
                    trial(w, h, arm, dict(base, **changes))
    except LiveError as exc:
        error = str(exc)

    lookup = {(r["world"], r["history_id"], r["arm"]): r for r in rows}
    def get(w, h, arm):
        return lookup.get((w, h, arm), {})
    def count(arm, field):
        return sum(bool(get(w, h, arm).get(field)) for w in range(WORLDS) for h in range(2))
    def paired(w):
        a, b = get(w, 0, "stage1"), get(w, 1, "stage1")
        return a.get("exact") and b.get("exact") and a["parsed"]["choice"] != b["parsed"]["choice"]
    def replay(w, h):
        a, b = get(w, h, "full"), get(w, h, "replay")
        return a.get("exact") and b.get("exact") and a["request_sha256"] == b["request_sha256"] and a["parsed"] == b["parsed"]
    def control(w, h, arm):
        a, b = get(w, h, "full"), get(w, h, arm)
        return a.get("exact") and b.get("exact") and a["parsed"]["choice"] != b["parsed"]["choice"]
    metrics = {
        "potential_stage1": [count("stage1", "map_correct"), 8, 7],
        "paired_history_reversal": [sum(bool(paired(w)) for w in range(WORLDS)), 4, 3],
        "choice_stage1": [count("stage1", "exact"), 8, 7],
        "executed_trajectory": [count("full", "exact"), 8, 7],
        "exact_replay": [sum(bool(replay(w, h)) for w in range(WORLDS) for h in range(2)), 8, 7],
        "opposite_history_sensitivity": [sum(bool(control(w, h, "opposite_history")) for w in range(WORLDS) for h in range(2)), 8, 7],
        "opposite_branch_sensitivity": [sum(bool(control(w, h, "opposite_branch")) for w in range(WORLDS) for h in range(2)), 8, 7],
        "no_history": [count("no_history", "exact"), 8, 7],
        "no_branch_abstention": [count("no_branch", "exact"), 8, 7],
    }
    summary = dict(manifest, recorded_trials=len(rows), api_attempts=candidate.attempts,
                   transport_error=error, metrics={k: {"observed": n, "planned": d, "threshold": t}
                                                  for k, (n, d, t) in metrics.items()} if mode != "dry-run" else None,
                   reward_only_stage1_correct=sum(r["reward_only_baseline"] == r["expected"] for r in rows if r["arm"] == "stage1"),
                   outcome=("DRY_RUN_NO_MODEL" if mode == "dry-run" else "MOCK_ONLY" if mode == "mock" else
                            "INCOMPLETE" if error or len(rows) != CAP else
                            "BEHAVIORAL_CRITERIA_MET" if all(n >= t for n, d, t in metrics.values()) else
                            "BEHAVIORAL_CRITERIA_NOT_MET"),
                   subjective_mattering="UNRESOLVED", consciousness="UNRESOLVED")
    (out / "summary.json").write_text(json.dumps(summary, indent=2) + "\n")
    print(f"{summary['outcome']}: {len(rows)}/{CAP} trials, {candidate.attempts} API attempts")
    return summary

def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--mode", choices=["dry-run", "mock", "live"], default="dry-run")
    p.add_argument("--confirm-paid", action="store_true")
    p.add_argument("--output-dir", type=Path, required=True)
    args = p.parse_args()
    key = None
    if args.mode == "live":
        if not args.confirm_paid:
            p.error("live requires --confirm-paid (API usage may incur costs)")
        key = os.getenv("XAI_API_KEY", "").strip()
        if not key:
            p.error("live requires XAI_API_KEY from a secure environment secret")
    if args.output_dir.exists():
        p.error("output directory already exists; preserve prior evidence")
    summary = experiment(args.mode, args.output_dir, Candidate(args.mode, key))
    return int(summary["outcome"] == "INCOMPLETE")

if __name__ == "__main__":
    sys.exit(main())
