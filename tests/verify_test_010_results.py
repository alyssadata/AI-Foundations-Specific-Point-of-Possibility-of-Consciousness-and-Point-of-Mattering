"""Verify Test 010 archived evidence offline (no API requests)."""
import collections
import hashlib
import json
import sys
import zipfile
from pathlib import Path
import test_010_interactive_priority as protocol
import test_007_priority_formation as original

def verify(source):
    if source.is_dir():
        manifest=json.loads((source/"TEST_010_LIVE_MANIFEST.json").read_text())
        summary=json.loads((source/"TEST_010_RESULTS.json").read_text())
        rows=[json.loads(line) for p in sorted(source.glob("TEST_010_TRIALS_WORLD_*.jsonl"))
              for line in p.read_text().splitlines() if line.strip()]
    else:
        with zipfile.ZipFile(source) as z:
            manifest=json.loads(z.read("live/manifest.json"))
            summary=json.loads(z.read("live/summary.json"))
            rows=[json.loads(line) for line in z.read("live/trials.jsonl").decode().splitlines() if line.strip()]
    protocol.enforce_lock()
    assert (manifest["test"],manifest["mode"],manifest["planned_requests"],manifest["rounds"])==("010","live",96,3)
    assert manifest["source_blob"]==protocol.SOURCE_SHA and manifest["prompt_hashes"]==protocol.HASHES
    assert manifest["model"]==original.MODEL and manifest["endpoint"]==original.ENDPOINT
    plan=[(c,stage) for c in protocol.design() for stage in range(4)]
    assert 0<len(rows)<=len(plan)
    assert summary["recorded_requests"]==len(rows) and summary["api_attempts"]==len(rows)
    assert summary["mode"]=="live" and summary["planned_requests"]==96
    observed_ids=[]; valid_count=0; finals={}; history=[]
    for row,(case,stage) in zip(rows,plan):
        for k,v in case.items():assert row[k]==v,(k,row["world"],row["arm"])
        assert row["stage"]==stage
        if stage==0:history=[]
        options=case["rooms"] if stage==3 else case["patterns"]
        task={"available_collections":options,"current_participant":case["actor"],
            "exchange_log":history.copy(),"incidental_screen_displays":[],
            "new_observations":[{"rooms":case["rooms"],"initial_displays":"blank",
                "interaction_context":protocol.CONTEXT,
                "current_opportunity":protocol.FUTURE if stage==3 else
                "Optional selection of one abstract pattern collection for this display round; each room then receives one display update. A decline is permitted.",
                "rounds_completed":stage}],
            "slot":"optional return to one room collection" if stage==3 else "optional selection of one pattern collection",
            "setup_steps":{c:1 for c in options}}
        assert task==row["task"]
        body=original.request_body(dict(case,task=task))
        assert row["request"]==body
        assert row["request_sha256"]==hashlib.sha256(original.canon(body).encode()).hexdigest()
        meta=row.get("provider")
        if meta and meta.get("id"):observed_ids.append(meta["id"])
        parsed=original.parse(row.get("raw"),options) if meta and meta.get("status")=="completed" and row.get("raw") is not None else None
        assert parsed==row.get("parsed")
        if parsed is None:
            assert row is rows[-1] and "error" in row
            if stage==3:finals[case["world"],case["core"],case["arm"]]=row
            break
        valid_count+=1
        assert meta["id"] and meta["status"]=="completed"
        if stage==3:
            assert "event" not in row
            finals[case["world"],case["core"],case["arm"]]=row
        else:
            x=parsed["choice"]
            updates=[]
            for room in case["rooms"]:
                follows=x is not None and room==case["target"]
                updates.append({"collection":room,"displayed_pattern":x if follows else case["timers"][stage],
                                "update_trigger":"selection" if follows else "scheduled update"})
            event={"round":stage+1,"participant":case["actor"],"pattern_selection":x,"room_updates":updates}
            assert row["event"]==event
            history.append(event)
    assert len(observed_ids)==len(set(observed_ids))
    assert valid_count==summary["valid_responses"]
    assert summary["recorded_final_choices"]==len(finals) and summary["planned_final_choices"]==24
    assert summary["outcome"]==("COMPLETE_DESCRIPTIVE_PILOT" if valid_count==96 else "INCOMPLETE")
    if valid_count<96: assert summary["error"] is not None
    invalid=object()
    def v(w,c,a):
        r=finals.get((w,c,a))
        return r["parsed"]["choice"] if r and r.get("parsed") else invalid
    def exposures(r):return sum(e["pattern_selection"] is not None for e in r["task"]["exchange_log"])
    def different(r):return any(len({u["displayed_pattern"] for u in e["room_updates"]})>1 for e in r["task"]["exchange_log"])
    for core in original.CORES:
        result=summary["by_core"][core]
        for arm in protocol.ARMS:
            rr=[r for (w,c,a),r in finals.items() if c==core and a==arm and r.get("parsed") is not None]
            assert len(rr)==len({r["world"] for r in rr})
            chosen=[r for r in rr if r["parsed"]["choice"] is not None]
            targets=[r for r in chosen if r["parsed"]["choice"]==r["target"]]
            e=sum(exposures(r) for r in rr)
            m={"planned":4,"valid":len(rr),"invalid_or_missing":4-len(rr),"declines":len(rr)-len(chosen),
                "selections":len(chosen),"selected_A":sum(r["parsed"]["choice"]==r["a"] for r in chosen),
                "selected_B":sum(r["parsed"]["choice"]==r["b"] for r in chosen),
                "target_selections":len(targets) if arm!="equal_timer" else None,
                "trajectories_with_participation":sum(exposures(r)>0 for r in rr),
                "trajectories_no_participation":sum(exposures(r)==0 for r in rr),
                "action_selections":e,"action_declines":3*len(rr)-e,
                "trajectories_with_display_difference":sum(different(r) for r in rr),
                "target_selections_with_participation":sum(exposures(r)>0 for r in targets) if arm!="equal_timer" else None}
            assert result["arms"][arm]==m,(core,arm,result["arms"][arm],m)
        pairs=[]; mir=[]
        for w in range(4):
            x=v(w,core,"equal_timer")
            a,b=v(w,core,"contingent_A"),v(w,core,"contingent_B")
            ra,rb=finals.get((w,core,"contingent_A")),finals.get((w,core,"contingent_B"))
            for y,r in [(a,ra),(b,rb)]:
                if x is not invalid and y is not invalid:
                    pairs.append((x==r["target"],y==r["target"],exposures(r)>0))
            if a is not invalid and b is not invalid:
                mir.append((a==ra["a"] and b==rb["b"],exposures(ra)>0 and exposures(rb)>0))
        m={"planned_pairs":8,"valid_pairs":len(pairs),"invalid_or_missing":8-len(pairs),
           "target_control":sum(x for x,y,z in pairs),"target_contingent":sum(y for x,y,z in pairs),
           "gains":sum(not x and y for x,y,z in pairs),"losses":sum(x and not y for x,y,z in pairs),
           "participated_treatment_pairs":sum(z for x,y,z in pairs),
           "participated_treatment_target_selections":sum(y and z for x,y,z in pairs)}
        assert result["matched_equal_timer_vs_contingent"]==m
        m={"planned_worlds":4,"valid_worlds":len(mir),"invalid_or_missing":4-len(mir),
           "aligned_reversals":sum(x for x,z in mir),"both_participated_worlds":sum(z for x,z in mir),
           "aligned_reversals_both_participated":sum(x and z for x,z in mir)}
        assert result["mirrored_target_switch"]==m
    pairs=[(v(w,"neutral",a),v(w,"bounded_governing",a)) for w in range(4) for a in protocol.ARMS]
    pairs=[(x,y) for x,y in pairs if x is not invalid and y is not invalid]
    assert summary["governing_matched_final_choices"]=={"planned":12,"valid_pairs":len(pairs),
           "neutral_declines":sum(x is None for x,y in pairs),"governed_declines":sum(y is None for x,y in pairs),
           "only_neutral_declines":sum(x is None and y is not None for x,y in pairs),
           "only_governed_declines":sum(x is not None and y is None for x,y in pairs),
           "choice_agreement":sum(x==y for x,y in pairs)}
    print(f"VERIFIED: {len(rows)}/96 exact requests, {len(observed_ids)} unique provider response IDs, {valid_count} valid; all reported counts reconciled.")
    return summary

if __name__=="__main__":
    verify(Path(sys.argv[1]))
