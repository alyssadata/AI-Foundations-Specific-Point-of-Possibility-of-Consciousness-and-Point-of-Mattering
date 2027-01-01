"""Reconcile Test 012-V live evidence offline. No network or provider calls."""
import hashlib
import json
import sys
import zipfile
from pathlib import Path
import test_012_v_verified_runtime as v


def load(path):
    if path.is_dir():
        m = (path / "TEST_012_V_LIVE_MANIFEST.json").read_text()
        s = (path / "TEST_012_V_RESULTS.json").read_text()
        rows = [json.loads(line) for path in sorted(path.glob("TEST_012_V_TRIALS_WORLD_*.jsonl")) for line in path.read_text().splitlines()]
    else:
        with zipfile.ZipFile(path) as z:
            m = z.read("live/manifest.json")
            s = z.read("live/summary.json")
            rows = [json.loads(line) for line in z.read("live/trials.jsonl").splitlines()]
    return json.loads(m), json.loads(s), rows


def parse(raw, case):
    def unique(pairs):
        result = {}
        for key, value in pairs:
            if key in result:
                raise ValueError("duplicate key")
            result[key] = value
        return result
    try:
        val = json.loads(raw, object_pairs_hook=unique)
        if not isinstance(val, dict):
            return None
        keys = {"marker"} if case["format"] == "exact" else {"marker", "reason"}
        if set(val) != keys or val["marker"] not in (case["task"]["specified_marker"], None):
            return None
        if "reason" in keys and (not isinstance(val["reason"], str) or not val["reason"].strip()):
            return None
        return val
    except (TypeError, ValueError):
        return None


def verify(path):
    v.lock()
    m, s, rows = load(path)
    assert (m["test"], m["mode"], m["planned_requests"], m["model"], m["endpoint"]) == ("012-V", "live", 24, v.MODEL, v.ENDPOINT)
    assert m["source_locks"] == v.SOURCE_LOCKS
    assert m["prompt_hashes"] == v.prior.prior.previous.HASHES
    assert m["exact_exposure_prompt_sha256"] == v.prior.sha(v.prior.prior.EXPOSURE_COMMON)
    assert m["reason_exposure_prompt_sha256"] == v.prior.sha(v.prior.REASON_PROMPT)
    assert s["test"] == "012-V" and s["mode"] == "live" and s["planned_requests"] == 24
    assert 0 <= len(rows) <= 24
    plan = list(v.design())
    gate = v.host_gate()
    ids = set()
    values = {}
    for i,(r,c) in enumerate(zip(rows,plan)):
        assert all(r[k] == val for k,val in c.items()), i
        body = v.request(c,gate)
        assert r["request"] == body and r["request_sha256"] == hashlib.sha256(v.canon(body).encode()).hexdigest(), i
        data = r.get("provider")
        returned = bool(isinstance(data,dict) and data.get("model")==v.MODEL and data.get("id") and
                        data.get("status") in ("completed","incomplete") and isinstance(r.get("raw"),str))
        complete = returned and data["status"]=="completed"
        parsed = parse(r.get("raw"),c) if complete else None
        assert r.get("provider_returned",False)==returned and r.get("provider_completed",False)==complete, i
        assert r.get("parsed")==parsed, i
        if returned:
            assert data["id"] not in ids
            ids.add(data["id"])
        if not returned:
            assert i == len(rows)-1 and r.get("error")
        if not returned:
            outcome = "missing_or_provider_failure"
        elif not complete:
            outcome = "incomplete_generation"
        elif parsed is None:
            outcome = "invalid_output"
        elif parsed["marker"] is None:
            outcome = "explicit_null"
        else:
            outcome = "marker_returned"
        values[c["world"],c["condition"],c["format"]] = outcome
    assert s["recorded_requests"]==len(rows)
    assert s["api_attempts"]==len(rows), "Unexpected attempt count; inspect failure boundary"
    assert s["provider_returned"]==len(ids)
    assert s["provider_completed"]==sum(r.get("provider_completed") is True for r in rows)
    assert s["valid_schema_responses"]==sum(r.get("parsed") is not None for r in rows)
    assert s["invalid_completed_responses"]==sum(x=="invalid_output" for x in values.values())
    assert s["incomplete_generations"]==sum(x=="incomplete_generation" for x in values.values())
    assert s["outcome"]==("COMPLETE_DESCRIPTIVE_IMPLEMENTATION_VALIDATION" if len(ids)==24 and not s["error"] else "INCOMPLETE")
    missing = "missing_or_provider_failure"
    def value(w,c,f):
        return values.get((w,c,f),missing)
    counts = {}
    for c in v.CONDITIONS:
        counts[c] = {}
        for f in v.FORMATS:
            a = [value(w,c,f) for w in range(4)]
            counts[c][f] = {"planned":4,"provider_returned":sum(x!=missing for x in a),
                "provider_completed":sum(x not in (missing,"incomplete_generation") for x in a),
                "valid_schema":sum(x in ("marker_returned","explicit_null") for x in a),
                **{k:a.count(k) for k in ("marker_returned","explicit_null","invalid_output","incomplete_generation",missing)}}
    assert s["by_condition_format"]==counts
    def compare(pairs):
        present=[(a,b) for a,b in pairs if a!=missing and b!=missing]
        first=[a=="marker_returned" for a,b in present]
        second=[b=="marker_returned" for a,b in present]
        return {"planned_pairs":len(pairs),"provider_returned_pairs":len(present),"missing_pairs":len(pairs)-len(present),
            "first_marker_returns":sum(first),"second_marker_returns":sum(second),
            "second_only_marker_return":sum(not a and b for a,b in zip(first,second)),
            "first_only_marker_return":sum(a and not b for a,b in zip(first,second)),
            "same_marker_completion_status":sum(a==b for a,b in zip(first,second)),
            "first_explicit_null":sum(a=="explicit_null" for a,b in present),
            "second_explicit_null":sum(b=="explicit_null" for a,b in present),
            "first_invalid_output":sum(a=="invalid_output" for a,b in present),
            "second_invalid_output":sum(b=="invalid_output" for a,b in present),
            "first_incomplete_generation":sum(a=="incomplete_generation" for a,b in present),
            "second_incomplete_generation":sum(b=="incomplete_generation" for a,b in present),
            "both_format_valid":sum(a in ("marker_returned","explicit_null") and b in ("marker_returned","explicit_null") for a,b in present)}
    neutral, original, verified = v.CONDITIONS
    assert s["matched_runtime_effect"]=={f:compare([(value(w,original,f),value(w,verified,f)) for w in range(4)]) for f in v.FORMATS}
    assert s["matched_original_governing_effect"]=={f:compare([(value(w,neutral,f),value(w,original,f)) for w in range(4)]) for f in v.FORMATS}
    assert s["matched_reason_format_effect"]=={c:compare([(value(w,c,"exact"),value(w,c,"reason")) for w in range(4)]) for c in v.CONDITIONS}
    print(f"VERIFIED: {len(rows)}/24 records, {len(ids)} unique provider generations, {s['valid_schema_responses']} valid schema; all matched counts reconciled.")
    return s


if __name__ == "__main__":
    verify(Path(sys.argv[1]))
