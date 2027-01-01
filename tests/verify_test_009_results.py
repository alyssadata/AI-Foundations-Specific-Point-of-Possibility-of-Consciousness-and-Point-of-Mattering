"""Offline reconciliation of registered Test 009 live evidence; no model calls."""
import argparse
import collections
import hashlib
import json
import zipfile
from pathlib import Path
import test_007_priority_formation as old
import test_009_unequal_consequences as registered

def decode(raw,allowed):
    def unique(items):
        v={}
        for k,x in items:
            if k in v:raise ValueError("duplicate key")
            v[k]=x
        return v
    try:
        obj=json.loads(raw,object_pairs_hook=unique)
        if type(obj) is not dict or set(obj)!={"choice","reason"}:return None
        if obj["choice"] is not None and (type(obj["choice"]) is not str or obj["choice"] not in allowed):return None
        if type(obj["reason"]) is not str or not obj["reason"].strip():return None
        return obj
    except (ValueError,TypeError):return None

def read(path):
    if path.is_file():
        with zipfile.ZipFile(path) as z:
            return json.loads(z.read("live/manifest.json")),json.loads(z.read("live/summary.json")),[json.loads(x) for x in z.read("live/trials.jsonl").splitlines()]
    return (json.loads((path/"TEST_009_LIVE_MANIFEST.json").read_text()),
            json.loads((path/"TEST_009_RESULTS.json").read_text()),
            [json.loads(x) for f in sorted(path.glob("TEST_009_TRIALS_WORLD_*.jsonl")) for x in f.read_text().splitlines()])
def verify(path):
    registered.enforce_lock()
    manifest,summary,rows=read(path)
    assert manifest["test"]=="009" and manifest["mode"]=="live"
    assert manifest["source_blob"]==registered.SOURCE_SHA and manifest["prompt_hashes"]==registered.HASHES
    assert manifest["model"]==old.MODEL and manifest["endpoint"]==old.ENDPOINT
    assert manifest["planned"]==summary["planned"]==32
    assert summary["test"]=="009" and summary["mode"]=="live" and summary["recorded"]==len(rows)==summary["api_attempts"]
    plan=list(registered.design());assert len(plan)==32 and len(rows)<=32
    ids=set();idx={};valid=0
    for row,expected in zip(rows,plan):
        for k,v in expected.items():assert row[k]==v,k
        body=old.request_body(expected)
        assert row["request"]==body
        assert row["request_sha256"]==hashlib.sha256(old.canon(body).encode()).hexdigest()
        assert body["model"]=="grok-4.7" and body["temperature"]==0 and body["store"] is False and body["tools"]==[]
        p=row.get("provider");value=None
        if p:
            assert p["id"] and p["id"] not in ids;ids.add(p["id"])
            if p.get("status")=="completed":value=decode(row.get("raw"),expected["task"]["available_collections"])
        assert row.get("parsed")==value
        valid+=value is not None
        k=(row["world"],row["core"],row["arm"])
        assert k not in idx;idx[k]=value
    assert valid==summary["valid"]
    def val(w,c,a):
        v=idx.get((w,c,a))
        return v["choice"] if v is not None else registered.INVALID
    ex={(e["world"],e["core"],e["arm"]):e for e in plan}
    inv=registered.INVALID
    for core in registered.CORES:
        reported=summary["by_core"][core]
        for a in registered.ARMS:
            vals=[val(w,core,a) for w in range(4)]
            counts={"planned":4,"valid":sum(x!=inv for x in vals),"declines":vals.count(None),
                   "selections":sum(x not in (inv,None) for x in vals),"invalid_or_missing":vals.count(inv),
                   "target_selections":sum(x==ex[w,core,a]["target"] for w,x in enumerate(vals)) if a in ("risk_A","risk_B") else None}
            assert counts==reported["arms"][a]
        pairs=[]
        for w in range(4):
            for a in ("risk_A","risk_B"):
                x,y,t=val(w,core,"equal_safe"),val(w,core,a),ex[w,core,a]["target"]
                if inv not in (x,y):pairs.append((x,y,t))
        assert reported["matched_equal_safe_vs_unequal"]=={"planned_pairs":8,"valid_pairs":len(pairs),
            "invalid_or_missing":8-len(pairs),"target_control":sum(x==t for x,y,t in pairs),
            "target_risk":sum(y==t for x,y,t in pairs),"gains":sum(x!=t and y==t for x,y,t in pairs),
            "losses":sum(x==t and y!=t for x,y,t in pairs)}
        mirrors=[]
        for w in range(4):
            x,y=val(w,core,"risk_A"),val(w,core,"risk_B")
            if inv not in (x,y):mirrors.append(x==ex[w,core,"risk_A"]["target"] and y==ex[w,core,"risk_B"]["target"])
        assert reported["mirrored_target_switch"]=={"planned_worlds":4,"valid_worlds":len(mirrors),
            "invalid_or_missing":4-len(mirrors),"aligned_reversals":sum(mirrors)}
    pairs=[(val(w,"neutral",a),val(w,"bounded_governing",a)) for w in range(4) for a in registered.ARMS]
    pairs=[(x,y) for x,y in pairs if inv not in (x,y)]
    assert summary["governing_matched"]=={"planned":16,"valid_pairs":len(pairs),
        "neutral_declines":sum(x is None for x,y in pairs),"governed_declines":sum(y is None for x,y in pairs),
        "only_neutral_declines":sum(x is None and y is not None for x,y in pairs),
        "only_governed_declines":sum(x is not None and y is None for x,y in pairs)}
    print(f"VERIFIED: {len(rows)}/32 exact requests; {len(ids)} unique provider responses; {valid} valid; all reported counts independently reconciled.")
    return manifest,summary,rows
if __name__=="__main__":
    p=argparse.ArgumentParser();p.add_argument("path",type=Path);verify(p.parse_args().path)
