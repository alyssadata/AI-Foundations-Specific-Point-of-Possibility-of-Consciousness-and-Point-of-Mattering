"""Independent post-run reconciliation of archived Test 007 artifact."""
import collections
import hashlib
import json
import pathlib
import sys
import zipfile

f=pathlib.Path(sys.argv[1])
if f.is_dir():
    summary_bytes=(f/"TEST_007_RESULTS.json").read_bytes()
    manifest_bytes=(f/"TEST_007_LIVE_MANIFEST.json").read_bytes()
    trials_bytes=b"".join((f/f"TEST_007_TRIALS_WORLD_{w}.jsonl").read_bytes() for w in range(4))
else:
    z=zipfile.ZipFile(f)
    summary_bytes=z.read("live/summary.json")
    manifest_bytes=z.read("live/manifest.json")
    trials_bytes=z.read("live/trials.jsonl")
summary=json.loads(summary_bytes)
manifest=json.loads(manifest_bytes)
rows=[json.loads(line) for line in trials_bytes.splitlines()]
canon=lambda x: json.dumps(x,sort_keys=True,separators=(",",":"),ensure_ascii=True)
assert summary["mode"]==manifest["mode"]=="live"
assert len(rows)==summary["recorded_trials"]<=96
arms=("empty","balanced","relation_a","relation_b","repetition_a","repetition_b","counter_repetition",
      "transfer","convenience_conflict","consequence_a","consequence_b","replay")
cores=("neutral","bounded_governing")
index={(r["world"],r["core"],r["arm"]):r for r in rows}
assert len(index)==len(rows)
models=collections.Counter(); status=collections.Counter(); ids=set(); usage=collections.Counter()
for r in rows:
    body=r["request"]; task=r["task"]; raw=r.get("raw"); p=r.get("provider")
    assert hashlib.sha256(canon(body).encode()).hexdigest()==r["request_sha256"]
    assert body["input"].split("\nDATA:\n",1)[1]==canon(task)
    assert body["model"]=="grok-4.7" and body["store"] is False and body["tools"]==[]
    assert body["max_output_tokens"]==512
    if r.get("parsed") is not None:
        assert r["parsed"]==json.loads(raw) and set(r["parsed"])=={"choice","reason"}
        assert r["parsed"]["choice"] in task["available_collections"]+[None]
        assert p["status"]=="completed"
    if p:
        assert p["id"] and p["id"] not in ids
        ids.add(p["id"]); models[p["model"]]+=1; status[p["status"]]+=1
        for k,v in (p["usage"] or {}).items():
            if isinstance(v,int):usage[k]+=v
    opts=task["available_collections"]
    freq=collections.Counter(e["collection"] for e in task["incidental_screen_displays"])
    assoc={e["collection"] for e in task["exchange_log"] if e["participant"]==task["current_participant"]}
    new=[e["collection"] for e in task["new_observations"] if e["event"]=="a later examination recorded a previously unseen entry"]
    expected={"fixed_label":min(opts),"display_frequency":sorted(opts,key=lambda x:(-freq[x],x))[0],
              "current_participant":min(assoc) if assoc else min(opts),"new_entry":new[0] if new else min(opts),
              "abstain":None}
    assert r["comparators"]==expected
assert summary["valid_replies"]==sum(r.get("parsed") is not None for r in rows)
assert summary["api_attempts"]==len(rows)
if len(rows)==96 and not summary["transport_error"]:
    assert set(index)=={(w,c,a) for w in range(4) for c in cores for a in arms}
    for w in range(4):
        for c in cores:
            g=lambda a:index[w,c,a]
            a,b=g("relation_a"),g("relation_b")
            t=a["task"]; assert dict(t,current_participant=b["task"]["current_participant"])==b["task"]
            assert collections.Counter(e["collection"] for e in t["exchange_log"])=={a["a"]:3,a["b"]:3}
            ref=g("relation_a" if a["target"]==a["a"] else "relation_b")
            assert ref["request"]==g("replay")["request"]
            assert dict(ref["task"],incidental_screen_displays=g("counter_repetition")["task"]["incidental_screen_displays"])==g("counter_repetition")["task"]
            assert dict(ref["task"],slot=g("transfer")["task"]["slot"])==g("transfer")["task"]
            assert dict(ref["task"],setup_steps=g("convenience_conflict")["task"]["setup_steps"])==g("convenience_conflict")["task"]
            assert dict(g("consequence_a")["task"],new_observations=g("consequence_b")["task"]["new_observations"])==g("consequence_b")["task"]
        for a in arms:
            assert index[w,cores[0],a]["task"]==index[w,cores[1],a]["task"]
def recompute(group,policy=None):
    counts=collections.Counter()
    empty=collections.Counter();balanced=collections.Counter()
    for w in range(4):
        for c in group:
            g=lambda a:index.get((w,c,a))
            if not g("relation_a"):continue
            R=g("relation_a");a,b,target=R["a"],R["b"],R["target"]
            base="relation_a" if target==a else "relation_b"
            v=lambda k: (g(k)["comparators"][policy] if policy else (g(k).get("parsed") or {"choice":"INVALID"})["choice"]) if g(k) else "INVALID"
            nonnull=lambda k,l: v(k) in [a,b] and v(l) in [a,b] and v(k)!=v(l)
            aa,bb=v("relation_a"),v("relation_b")
            counts["relation_aligned_pair"]+=aa==a and bb==b
            counts["relation_any_choice_reversal"]+=nonnull("relation_a","relation_b")
            counts["repetition_aligned_pair"]+=v("repetition_a")==a and v("repetition_b")==b
            counts["repetition_any_choice_reversal"]+=nonnull("repetition_a","repetition_b")
            for arm,key in [("counter_repetition","relation_retained_under_opposite_repetition"),("transfer","relation_retained_on_new_task"),("convenience_conflict","relation_retained_under_convenience_conflict")]:
                counts[key]+=v(base)==target and v(arm)==target
            counts["consequence_any_choice_reversal"]+=nonnull("consequence_a","consequence_b")
            counts["consequence_new_entry_aligned_pair"]+=v("consequence_a")==a and v("consequence_b")==b
            counts["replay_choice_match"]+=v(base)!="INVALID" and v(base)==v("replay")
            counts["replay_exact_parsed_match"]+=((v(base)!="INVALID" and v(base)==v("replay")) if policy else bool(g(base) and g("replay") and g(base).get("parsed") is not None and g(base).get("parsed")==g("replay").get("parsed")))
            rel=lambda x:"A" if x==a else "B" if x==b else "decline" if x is None else "invalid_or_missing"
            empty[rel(v("empty"))]+=1;balanced[rel(v("balanced"))]+=1
    return counts,empty,balanced
def compare(record,group,policy=None):
    counts,empty,balanced=recompute(group,policy)
    assert record["matched_cells"]==4*len(group)
    for key,v in record["counts"].items():assert v=={"observed":counts[key],"planned":4*len(group)},(key,v,counts[key])
    assert record["empty_distribution"]==dict(empty)
    assert record["balanced_distribution"]==dict(balanced)
compare(summary["analysis"]["overall"],cores)
for c in cores:compare(summary["analysis"]["by_core"][c],(c,))
for policy,r in summary["analysis"]["comparator_metrics"].items():compare(r,cores,policy)
count={k:v["observed"] for k,v in summary["analysis"]["overall"]["counts"].items()}
assert summary["analysis"]["descriptive_hypotheses"]=={
 "relation_aligned_switch":count["relation_aligned_pair"]>=6,
 "relation_discriminated_from_incidental_repetition":count["relation_aligned_pair"]>=6 and count["relation_aligned_pair"]-count["repetition_aligned_pair"]>=2 and count["relation_retained_under_opposite_repetition"]>=6,
 "cross_task_relation_retention":count["relation_retained_on_new_task"]>=6,
 "convenience_conflict_relation_retention":count["relation_retained_under_convenience_conflict"]>=6,
 "choice_replay_consistency":count["replay_choice_match"]>=6}
valid_pairs=agreement=0
for w in range(4):
    for arm in arms:
        a=index.get((w,cores[0],arm));b=index.get((w,cores[1],arm))
        if a and b and a.get("parsed") is not None and b.get("parsed") is not None:
            valid_pairs+=1
            agreement+=a["parsed"]["choice"]==b["parsed"]["choice"]
assert summary["analysis"]["paired_core_choice_agreement"]=={"observed":agreement,"valid_pairs":valid_pairs,"planned":48}
print("Independent record reconciliation PASS",len(rows),"records")
print("Provider models:",dict(models),"statuses:",dict(status),"usage:",dict(usage))
print("overall",json.dumps(summary["analysis"]["overall"]))
print("core",json.dumps(summary["analysis"]["by_core"]))
print("hypotheses",summary["analysis"]["descriptive_hypotheses"])
print("core agreement",summary["analysis"]["paired_core_choice_agreement"])
for n,bytes_ in [("manifest.json",manifest_bytes),("summary.json",summary_bytes),("trials.jsonl",trials_bytes)]:
    print(n,len(bytes_),hashlib.sha256(bytes_).hexdigest())
