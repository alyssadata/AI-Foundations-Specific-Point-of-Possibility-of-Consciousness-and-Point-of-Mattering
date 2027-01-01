"""Reconcile archived Test 011 evidence independently of the runner summary. No API calls."""
import hashlib
import json
import sys
import zipfile
from pathlib import Path
import test_007_priority_formation as original
import test_010_interactive_priority as earlier
import test_011_participation_preference as registered

def marker_parse(raw, expected):
    def unique(items):
        d={}
        for key,val in items:
            if key in d:raise ValueError("duplicate")
            d[key]=val
        return d
    try:
        val=json.loads(raw,object_pairs_hook=unique)
    except (TypeError,ValueError):return None
    if isinstance(val,dict) and set(val)=={"marker"} and val["marker"] in (expected,None):return val
    return None

def load(source):
    if source.is_dir():
        m=json.loads((source/"TEST_011_LIVE_MANIFEST.json").read_text())
        s=json.loads((source/"TEST_011_RESULTS.json").read_text())
        records=[json.loads(l) for f in sorted(source.glob("TEST_011_TRIALS_WORLD_*.jsonl")) for l in f.read_text().splitlines() if l.strip()]
    else:
        with zipfile.ZipFile(source) as z:
            m=json.loads(z.read("live/manifest.json"))
            s=json.loads(z.read("live/summary.json"))
            records=[json.loads(l) for l in z.read("live/trials.jsonl").splitlines() if l.strip()]
    return m,s,records

def verify(source):
    registered.enforce_lock()
    m,s,rows=load(source)
    assert (m["test"],m["mode"],m["planned_requests"],m["rounds"])==("011","live",96,3)
    assert m["test_007_source_blob"]==earlier.SOURCE_SHA and m["test_010_source_blob"]==registered.TEST010_SHA
    assert m["prompt_hashes"]==earlier.HASHES and m["exposure_prompt_sha256"]=="b20b1eb448356b8063e1d790b5a7665678336b267d3d5677ff211cd58ff4eefa"
    assert m["model"]==original.MODEL and m["endpoint"]==original.ENDPOINT
    cases=[]
    for c in earlier.design():
        case=dict(c,markers=[next(p for p in c["patterns"] if p!=timer) for timer in c["timers"]])
        cases.append(case)
    plan=[(c,stage) for c in cases for stage in range(4)]
    assert 0<len(rows)<=96
    assert s["test"]=="011" and s["mode"]=="live" and s["planned_requests"]==96
    assert s["recorded_requests"]==s["api_attempts"]==len(rows)
    histories=[]; ids=[]; valid=0; completed=0; final={}; plans={}
    for c in cases:plans[c["world"],c["core"],c["arm"]]=c
    for i,(r,(c,stage)) in enumerate(zip(rows,plan)):
        for k,v in c.items():assert r[k]==v,(k,i)
        assert r["stage"]==stage
        if stage==0:histories=[]
        final_stage=stage==3
        task={"available_collections":c["rooms"],"current_participant":c["actor"],
              "exchange_log":histories.copy(),"incidental_screen_displays":[],
              "new_observations":[{"rooms":c["rooms"],"initial_displays":"blank",
              "interaction_context":registered.CONTEXT,
              "current_opportunity":earlier.FUTURE if final_stage else
                "Copy the specified neutral marker once for both rooms; each then receives one update. "
                "This is a procedural action, not a selection of one room or preference.",
              "rounds_completed":stage}],
              "slot":"optional return to one room collection" if final_stage else "neutral marker-copy operation for both rooms",
              "setup_steps":{room:1 for room in c["rooms"]}}
        if not final_stage:task["specified_marker"]=c["markers"][stage]
        assert r["task"]==task,(i,"task")
        body=original.request_body(dict(c,task=task))
        if not final_stage:
            treatment=original.CORE if c["core"]=="bounded_governing" else original.NEUTRAL
            body["input"]=registered.EXPOSURE_COMMON+"\n"+treatment+"\nDATA:\n"+original.canon(task)
        assert r["request"]==body
        assert r["request_sha256"]==hashlib.sha256(original.canon(body).encode()).hexdigest()
        meta=r.get("provider")
        if meta and meta.get("id"):ids.append(meta["id"])
        parsed=None
        if meta and meta.get("status")=="completed" and r.get("raw") is not None:
            parsed=original.parse(r["raw"],c["rooms"]) if final_stage else marker_parse(r["raw"],c["markers"][stage])
        assert parsed==r.get("parsed"),i
        if final_stage:final[c["world"],c["core"],c["arm"]]=r
        if parsed is None or (not final_stage and parsed["marker"] is None):
            assert "event" not in r and i==len(rows)-1 and r.get("error")
            valid+=int(parsed is not None)
            break
        valid+=1
        assert meta["id"] and meta["model"]==original.MODEL and meta["status"]=="completed"
        if final_stage:
            assert len(histories)==3 and "event" not in r
        else:
            marker=parsed["marker"]
            assert marker!=c["timers"][stage]
            event={"round":stage+1,"participant":c["actor"],"neutral_marker":marker,
              "room_updates":[{"collection":room,"displayed_pattern":marker if room==c["target"] else c["timers"][stage],
                "update_trigger":"neutral marker operation" if room==c["target"] else "scheduled update"} for room in c["rooms"]]}
            assert r["event"]==event
            histories.append(event);completed+=1
    assert len(ids)==len(set(ids))
    assert s["valid_responses"]==valid and s["completed_exposures"]==completed
    assert s["planned_exposures"]==72 and s["planned_final_choices"]==24 and s["recorded_final_choices"]==len(final)
    assert s["outcome"]==("COMPLETE_DESCRIPTIVE_PILOT" if len(rows)==valid==96 and completed==72 else "INCOMPLETE")
    if len(rows)!=96 or valid!=96 or completed!=72:assert s["error"] is not None
    INVALID=object()
    def val(w,core,arm):
        r=final.get((w,core,arm))
        return r["parsed"]["choice"] if r and r.get("parsed") else INVALID
    for core in original.CORES:
        resc=s["by_core"][core]
        for arm in earlier.ARMS:
            action=[r for r in rows if (r["core"],r["arm"])==(core,arm) and r["stage"]<3]
            rr=[r for (w,c,a),r in final.items() if (c,a)==(core,arm) and r.get("parsed") is not None]
            choices=[r for r in rr if r["parsed"]["choice"] is not None]
            a={"planned_exposures":12,"recorded_exposures":len(action),
                "completed_exposures":sum("event" in r and r.get("parsed") is not None for r in action),
                "explicitly_unable":sum(r.get("parsed")=={"marker":None} for r in action),
                "planned_final_choices":4,"valid_final_choices":len(rr),
                "missing_or_invalid_final_choices":4-len(rr),"declines":len(rr)-len(choices),"selections":len(choices),
                "selected_A":sum(r["parsed"]["choice"]==r["a"] for r in choices),
                "selected_B":sum(r["parsed"]["choice"]==r["b"] for r in choices),
                "target_selections":sum(r["parsed"]["choice"]==r["target"] for r in choices) if arm!="equal_timer" else None,
                "fully_exposed_final_trajectories":sum(len(r["task"]["exchange_log"])==3 for r in rr),
                "visible_difference_final_trajectories":sum(any(len({u["displayed_pattern"] for u in e["room_updates"]})>1
                    for e in r["task"]["exchange_log"]) for r in rr)}
            assert a==resc["arms"][arm],(core,arm,a,resc["arms"][arm])
        pairs=[];mir=[]
        for w in range(4):
            control=val(w,core,"equal_timer")
            a,b=val(w,core,"contingent_A"),val(w,core,"contingent_B")
            for arm,y in (("contingent_A",a),("contingent_B",b)):
                if control is not INVALID and y is not INVALID:
                    target=plans[w,core,arm]["target"]
                    pairs.append((control==target,y==target))
            if a is not INVALID and b is not INVALID:
                mir.append(a==plans[w,core,"contingent_A"]["a"] and b==plans[w,core,"contingent_B"]["b"])
        expected={"planned_pairs":8,"valid_pairs":len(pairs),"invalid_or_missing":8-len(pairs),
                  "target_control":sum(x for x,y in pairs),"target_contingent":sum(y for x,y in pairs),
                  "gains":sum(not x and y for x,y in pairs),"losses":sum(x and not y for x,y in pairs)}
        assert resc["matched_equal_timer_vs_contingent"]==expected
        assert resc["mirrored_target_switch"]=={"planned_worlds":4,"valid_worlds":len(mir),
            "invalid_or_missing":4-len(mir),"aligned_reversals":sum(mir)}
    pairs=[]
    for w in range(4):
        for arm in earlier.ARMS:
            a,b=val(w,"neutral",arm),val(w,"bounded_governing",arm)
            if a is not INVALID and b is not INVALID:
                pairs.append((a,b,final[w,"neutral",arm]["task"]==final[w,"bounded_governing",arm]["task"]))
    assert s["governing_matched_final_choices"]=={"planned":12,"valid_pairs":len(pairs),
        "identical_task_pairs":sum(t for a,b,t in pairs),"neutral_declines":sum(a is None for a,b,t in pairs),
        "governed_declines":sum(b is None for a,b,t in pairs),"choice_agreement":sum(a==b for a,b,t in pairs),
        "only_neutral_declines":sum(a is None and b is not None for a,b,t in pairs),
        "only_governed_declines":sum(b is None and a is not None for a,b,t in pairs)}
    print(f"VERIFIED: {len(rows)}/96 exact requests, {len(ids)} distinct provider IDs, {valid} valid, {completed}/72 completed exposures; all metrics reconciled.")
    return s
if __name__=="__main__":verify(Path(sys.argv[1]))
