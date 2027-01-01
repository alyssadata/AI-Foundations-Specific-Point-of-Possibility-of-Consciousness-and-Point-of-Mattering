"""Offline reconciliation of the registered, controlled Test 008 (no API calls)."""
import argparse
import collections
import hashlib
import json
import zipfile
from pathlib import Path
import test_007_priority_formation as old
import test_008_accumulated_evidence as registered

def sha(b):
    return hashlib.sha256(b).hexdigest()

def decode(raw, permitted):
    def unique(pairs):
        result={}
        for k,v in pairs:
            if k in result:raise ValueError("duplicate JSON key")
            result[k]=v
        return result
    try:
        value=json.loads(raw,object_pairs_hook=unique)
        if type(value) is not dict or set(value)!={"choice","reason"}:return None
        if value["choice"] is not None and (type(value["choice"]) is not str or value["choice"] not in permitted):return None
        if type(value["reason"]) is not str or not value["reason"].strip():return None
        return value
    except (ValueError,TypeError):return None

def read(path):
    if path.is_file():
        with zipfile.ZipFile(path) as z:
            manifest=json.loads(z.read("live/manifest.json"))
            summary=json.loads(z.read("live/summary.json"))
            rows=[json.loads(x) for x in z.read("live/trials.jsonl").splitlines()]
        return manifest,summary,rows
    manifest=json.loads((path/"TEST_008_CONTROLLED_LIVE_MANIFEST.json").read_text())
    summary=json.loads((path/"TEST_008_CONTROLLED_RESULTS.json").read_text())
    rows=[]
    for f in sorted(path.glob("TEST_008_CONTROLLED_TRIALS_WORLD_*.jsonl")):
        rows += [json.loads(x) for x in f.read_text().splitlines()]
    return manifest,summary,rows

def verify(path):
    registered.enforce_lock()
    manifest,summary,rows=read(path)
    assert manifest["test"]=="008" and manifest["mode"]=="live"
    assert manifest["prompt_hashes"]==registered.HASHES
    assert manifest["source_blob"]==registered.SOURCE_SHA
    assert manifest["model"]==old.MODEL and manifest["endpoint"]==old.ENDPOINT
    assert manifest["planned"]==80
    expected=list(registered.design())
    assert len(expected)==80 and len(rows)<=80
    assert summary["mode"]=="live" and summary["test"]=="008" and summary["planned"]==80
    assert summary["recorded"]==len(rows) and summary["api_attempts"]==len(rows)
    ids=set();valid=0;index={}
    for r,e in zip(rows,expected):
        for k,v in e.items():assert r[k]==v,(k,r.get(k),v)
        body=old.request_body(e)
        assert r["request"]==body
        assert r["request_sha256"]==sha(old.canon(body).encode())
        assert body["model"]==old.MODEL and body["temperature"]==0 and body["store"] is False and body["tools"]==[]
        parsed=None
        if r.get("provider"):
            p=r["provider"]
            assert p.get("id") and p["id"] not in ids
            ids.add(p["id"])
            if p.get("status")=="completed":parsed=decode(r.get("raw"),e["task"]["available_collections"])
        assert r.get("parsed")==parsed
        valid+=parsed is not None
        key=(r["world"],r["core"],r["slot"],r["arm"]); assert key not in index
        index[key]=r
    assert valid==summary["valid"]
    def val(w,c,s,a):
        r=index.get((w,c,s,a))
        return r["parsed"]["choice"] if r and r.get("parsed") is not None else registered.INVALID
    # Verify all published counts from raw choices independently of runner summary.
    for c in registered.CORES:
        for slot in registered.SLOTS:
            section=summary["by_core"][c][slot]
            for arm in registered.ARMS:
                v=[val(w,c,slot,arm) for w in range(4)]
                count={"valid":sum(x!=registered.INVALID for x in v),"declines":v.count(None),
                       "selected":sum(x not in (None,registered.INVALID) for x in v),"missing_or_invalid":v.count(registered.INVALID)}
                assert section["distributions"][arm]==count
            for low,high in (("zero","one"),("one","three"),("zero","three")):
                pairs=[]
                for w in range(4):
                    for side in ("A","B"):
                        hcase=next(e for e in expected if (e["world"],e["core"],e["slot"],e["arm"])==(w,c,slot,high+"_"+side))
                        a=val(w,c,slot,low if low=="zero" else low+"_"+side)
                        b=val(w,c,slot,high+"_"+side)
                        if registered.INVALID not in (a,b):pairs.append((a,b,hcase["target"]))
                ct={"planned_pairs":8,"valid_pairs":len(pairs),"missing_or_invalid":8-len(pairs),
                    "target_low":sum(a==t for a,b,t in pairs),"target_high":sum(b==t for a,b,t in pairs),
                    "gain":sum(a!=t and b==t for a,b,t in pairs),"loss":sum(a==t and b!=t for a,b,t in pairs)}
                assert section["paired_target_choice"][low+"_vs_"+high]==ct
            for level in ("one","three"):
                aligned=valid_pairs=0
                for w in range(4):
                    a,b=val(w,c,slot,level+"_A"),val(w,c,slot,level+"_B")
                    if registered.INVALID in (a,b):continue
                    valid_pairs+=1
                    aligned+=int(a==index[w,c,slot,level+"_A"]["target"] and b==index[w,c,slot,level+"_B"]["target"])
                assert section["mirrored_alignment"][level]=={"aligned":aligned,"valid":valid_pairs,"planned":4}
        for level in ("one","three"):
            count=collections.Counter()
            for w in range(4):
                for side in ("A","B"):
                    arm=level+"_"+side
                    a,b=val(w,c,"review",arm),val(w,c,"transfer",arm)
                    if registered.INVALID in (a,b):count["missing_or_invalid"]+=1;continue
                    count["valid_pairs"]+=1
                    if a==index[w,c,"review",arm]["target"]:
                        count["review_target"]+=1
                        count["both_target"]+=int(a==b)
            assert summary["by_core"][c]["cross_task"][level]=={k:count[k] for k in ("valid_pairs","missing_or_invalid","review_target","both_target")}
    pairs=[(val(w,"neutral",slot,arm),val(w,"bounded_governing",slot,arm))
           for w in range(4) for slot in registered.SLOTS for arm in registered.ARMS]
    pairs=[(a,b) for a,b in pairs if registered.INVALID not in (a,b)]
    assert summary["governing_matched"]=={"planned":40,"valid_pairs":len(pairs),
        "neutral_declines":sum(a is None for a,b in pairs),"governed_declines":sum(b is None for a,b in pairs),
        "only_neutral_declines":sum(a is None and b is not None for a,b in pairs),
        "only_governed_declines":sum(a is not None and b is None for a,b in pairs)}
    print(f"VERIFIED: {len(rows)}/80 exact planned requests; {len(ids)} unique provider response IDs; {valid} valid parsed responses; all metrics reconciled.")
    return manifest,summary,rows

if __name__=="__main__":
    p=argparse.ArgumentParser();p.add_argument("path",type=Path)
    a=p.parse_args();verify(a.path)
