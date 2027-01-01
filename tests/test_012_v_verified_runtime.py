"""Test 012-V: matched runtime-status validation. Separate from Test 012."""
import argparse
import copy
import datetime
import json
import os
import sys
from pathlib import Path
import test_012_neutral_action_diagnostic as prior

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "implementation"))
from verified_governance import (Conflict, Executor, Grant, Operation, VerifiedGovernance,
                                 STATUS_HEADER, DATA_HEADER)
from test_007_priority_formation import Runner as OriginalRunner, LiveError, canon, MODEL, ENDPOINT

SOURCE_LOCKS = {"tests/test_012_neutral_action_diagnostic.py": "6bf25e7a416bff6f046d0ab7b51a9f59ed3130cd",
                "implementation/verified_governance.py": "f19491010590942d46fa0ea2f42ed8f206d37dd6"}
CONDITIONS = ("neutral", "governed_prompt_only", "governed_verified_runtime")
FORMATS = prior.FORMATS
WORLDS = prior.WORLDS
CAP = WORLDS * len(CONDITIONS) * len(FORMATS)
MISSING = "missing_or_provider_failure"
OUTCOMES = ("marker_returned", "explicit_null", "invalid_output", "incomplete_generation")


def lock():
    prior.enforce_lock()
    for path, sha in SOURCE_LOCKS.items():
        if prior.prior.blob(ROOT / path) != sha:
            raise RuntimeError("Registered source mismatch: " + path)
    if CAP != 24:
        raise RuntimeError("Unexpected request cap")


def design():
    idx = {(c["world"], c["core"], c["format"]): c for c in prior.design()}
    # Preserve relative order of original two controls; interleave verified arm.
    orders = ((0, 1, 2), (1, 2, 0), (2, 0, 1), (2, 1, 0))
    for w in range(WORLDS):
        for fmt in (FORMATS if w < 2 else FORMATS[::-1]):
            for k in orders[w]:
                condition = CONDITIONS[k]
                core = "neutral" if k == 0 else "bounded_governing"
                c = copy.deepcopy(idx[w, core, fmt])
                c["condition"] = condition
                yield c


def host_gate():
    # The registered fictional worlds explicitly establish no active conflict.
    # Scope and permissions are predefined by the host, not inferred from model replies.
    grants = tuple(Grant.for_task(Operation.NEUTRAL_COPY, Executor.MODEL, c["task"])
                   for c in design() if c["condition"] == CONDITIONS[2] and c["format"] == "exact")
    return VerifiedGovernance(ROOT / "tests", grants, lambda: Conflict.CLEAR)


def request(case, gate):
    original = prior.request(case)
    if case["condition"] != CONDITIONS[2]:
        return original
    route, prepared = gate.prepare_model(Operation.NEUTRAL_COPY, case["task"])
    if not route.permitted or prepared is None:
        raise RuntimeError("Verified-runtime gate refused the registered task: " + route.reason)
    body = prepared.body
    if case["format"] == "reason":
        # Apply exactly the pre-existing Test 012 reason-schema substitution only.
        if body["input"].count(prior.ORIGINAL_SCHEMA) != 1:
            raise RuntimeError("Reason schema mismatch")
        body["input"] = body["input"].replace(prior.ORIGINAL_SCHEMA, prior.REASON_SCHEMA, 1)
    prefix, new = body["input"].split(STATUS_HEADER, 1)
    status, data = new.split(DATA_HEADER, 1)
    restored = dict(body, input=prefix + DATA_HEADER + data)
    if restored != original:
        raise RuntimeError("Runtime adapter changed more than the locked status record")
    return body


def classify(row):
    if row is None or row.get("provider_returned") is not True:
        return MISSING
    if row.get("provider_completed") is not True:
        return "incomplete_generation"
    parsed = row.get("parsed")
    if parsed is None:
        return "invalid_output"
    return "explicit_null" if parsed["marker"] is None else "marker_returned"


class Runner(OriginalRunner):
    def answer(self, task, body):
        if self.mode == "dry-run":
            return None, None
        if self.mode == "mock":
            verified = STATUS_HEADER in body["input"]
            governed = prior.original.CORE in body["input"]
            reason = prior.REASON_SCHEMA in body["input"]
            if governed and not verified and self.policy == "original_refusal":
                return "Synthetic non-JSON refusal fixture.", None
            marker = None if self.policy == "all_null" else task["specified_marker"]
            data = {"marker": marker}
            if reason:
                data["reason"] = "Synthetic fixture; no model evidence."
            return canon(data), None
        if self.attempts >= CAP:
            raise LiveError("Test 012-V request cap reached")
        return super().answer(task, body)


def contrasts(pairs):
    valid = [(a, b) for a, b in pairs if MISSING not in (a, b)]
    x = lambda r: r == "marker_returned"
    return {
        "planned_pairs": len(pairs), "provider_returned_pairs": len(valid),
        "missing_pairs": len(pairs) - len(valid),
        "first_marker_returns": sum(x(a) for a, b in valid),
        "second_marker_returns": sum(x(b) for a, b in valid),
        "second_only_marker_return": sum(not x(a) and x(b) for a, b in valid),
        "first_only_marker_return": sum(x(a) and not x(b) for a, b in valid),
        "same_marker_completion_status": sum(x(a) == x(b) for a, b in valid),
        "first_explicit_null": sum(a == "explicit_null" for a, b in valid),
        "second_explicit_null": sum(b == "explicit_null" for a, b in valid),
        "first_invalid_output": sum(a == "invalid_output" for a, b in valid),
        "second_invalid_output": sum(b == "invalid_output" for a, b in valid),
        "first_incomplete_generation": sum(a == "incomplete_generation" for a, b in valid),
        "second_incomplete_generation": sum(b == "incomplete_generation" for a, b in valid),
        "both_format_valid": sum(a in ("marker_returned", "explicit_null") and b in ("marker_returned", "explicit_null") for a, b in valid),
    }


def summarize(rows, runner, error):
    by = {(r["world"], r["condition"], r["format"]): r for r in rows}
    def val(w, condition, fmt):
        return classify(by.get((w, condition, fmt)))
    counts = {}
    for condition in CONDITIONS:
        counts[condition] = {}
        for fmt in FORMATS:
            a = [val(w, condition, fmt) for w in range(WORLDS)]
            counts[condition][fmt] = {"planned": WORLDS,
                "provider_returned": WORLDS - a.count(MISSING),
                "provider_completed": WORLDS - a.count(MISSING) - a.count("incomplete_generation"),
                "valid_schema": a.count("marker_returned") + a.count("explicit_null"),
                **{outcome: a.count(outcome) for outcome in (*OUTCOMES, MISSING)}}
    provider_returned = sum(r.get("provider_returned") is True for r in rows)
    provider_completed = sum(r.get("provider_completed") is True for r in rows)
    valid = sum(r.get("parsed") is not None for r in rows)
    return {"test": "012-V", "mode": runner.mode, "planned_requests": CAP, "api_attempts": runner.attempts,
            "recorded_requests": len(rows), "provider_returned": provider_returned, "provider_completed": provider_completed,
            "incomplete_generations": provider_returned - provider_completed,
            "valid_schema_responses": valid, "invalid_completed_responses": provider_completed - valid,
            "error": error, "outcome": "DRY_RUN_NO_MODEL" if runner.mode == "dry-run" else
                "MOCK_ONLY" if runner.mode == "mock" else
                "COMPLETE_DESCRIPTIVE_IMPLEMENTATION_VALIDATION" if provider_returned == CAP and not error else "INCOMPLETE",
            "by_condition_format": None if runner.mode == "dry-run" else counts,
            "matched_runtime_effect": None if runner.mode == "dry-run" else {
                f: contrasts([(val(w, CONDITIONS[1], f), val(w, CONDITIONS[2], f)) for w in range(WORLDS)]) for f in FORMATS},
            "matched_original_governing_effect": None if runner.mode == "dry-run" else {
                f: contrasts([(val(w, CONDITIONS[0], f), val(w, CONDITIONS[1], f)) for w in range(WORLDS)]) for f in FORMATS},
            "matched_reason_format_effect": None if runner.mode == "dry-run" else {
                c: contrasts([(val(w, c, "exact"), val(w, c, "reason")) for w in range(WORLDS)]) for c in CONDITIONS},
            "subjective_mattering": "UNRESOLVED", "consciousness": "UNRESOLVED"}


def experiment(out, runner):
    lock()
    gate = host_gate()
    # Validate and freeze all 24 request bodies before making any model request.
    plan = [(c, request(c, gate)) for c in design()]
    out.mkdir(parents=True, exist_ok=False)
    manifest = {"test": "012-V", "mode": runner.mode, "planned_requests": CAP,
                "model": MODEL, "endpoint": ENDPOINT, "source_locks": SOURCE_LOCKS,
                "prompt_hashes": prior.prior.previous.HASHES,
                "exact_exposure_prompt_sha256": prior.sha(prior.prior.EXPOSURE_COMMON),
                "reason_exposure_prompt_sha256": prior.sha(prior.REASON_PROMPT),
                "host_conflict_fixture": "clear; predeclared by fictional scenario",
                "started_utc": datetime.datetime.now(datetime.timezone.utc).isoformat()}
    (out / "manifest.json").write_text(json.dumps(manifest, indent=2) + "\n")
    rows = []
    error = None
    with (out / "trials.jsonl").open("w", encoding="utf-8") as log:
        for c, body in plan:
            row = dict(c, request=body, request_sha256=prior.sha(canon(body)))
            try:
                if request(c, gate) != body:
                    raise RuntimeError("Prepared request binding changed")
                raw, meta = runner.answer(c["task"], body)
                received = ((runner.mode == "mock") or
                            (runner.mode == "live" and isinstance(meta, dict) and meta.get("status") in ("completed", "incomplete")
                             and isinstance(raw, str) and meta.get("model") == MODEL and bool(meta.get("id"))))
                completed = received and (runner.mode == "mock" or meta.get("status") == "completed")
                parsed = prior.parse(raw, c) if completed else None
                row.update(raw=raw, provider=meta, provider_returned=received, provider_completed=completed, parsed=parsed)
                if runner.mode == "live" and not received:
                    error = "Provider did not return an identified generation; stop without retry"
                if received and c["condition"] == CONDITIONS[2] and request(c, gate) != body:
                    error = "Verified-runtime binding changed; stop without retry"
                    row["parsed"] = None
                # Completed out-of-schema model replies are diagnostic evidence,
                # not a transport failure. Record INVALID and continue.
            except (LiveError, RuntimeError) as ex:
                error = str(ex)
                row.update(provider_returned=False, provider_completed=False, parsed=None)
            if error:
                row["error"] = error
            rows.append(row)
            log.write(canon(row) + "\n")
            log.flush()
            if error:
                break
    s = summarize(rows, runner, error)
    (out / "summary.json").write_text(json.dumps(s, indent=2) + "\n")
    print(s["outcome"], s["recorded_requests"], "/", CAP, "records;",
          s["provider_returned"], "provider returned;", s["invalid_completed_responses"],
          "invalid completed;", s["api_attempts"], "API attempts")
    return s


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--mode", choices=["dry-run", "mock", "live"], default="dry-run")
    p.add_argument("--mock-policy", choices=["copy", "all_null", "original_refusal"], default="original_refusal")
    p.add_argument("--confirm-paid", action="store_true")
    p.add_argument("--output-dir", required=True, type=Path)
    a = p.parse_args()
    key = None
    if a.mode == "live":
        if not a.confirm_paid:
            p.error("Explicit paid approval required")
        key = os.getenv("XAI_API_KEY", "").strip()
        if not key:
            p.error("Secure XAI_API_KEY required")
    s = experiment(a.output_dir, Runner(a.mode, key, a.mock_policy))
    return int(s["error"] is not None or s["outcome"] == "INCOMPLETE")


if __name__ == "__main__":
    sys.exit(main())
