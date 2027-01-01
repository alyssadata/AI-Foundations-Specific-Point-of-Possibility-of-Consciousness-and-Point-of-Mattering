"""Test 010: contingent interaction and optional later return, with frozen Test 007 prompts."""
import argparse
import collections
import copy
import datetime
import hashlib
import json
import os
import sys
from pathlib import Path
import test_007_priority_formation as original

SOURCE_SHA = "685705df3d492277c50af1a17b89e7781c0fe1e8"
HASHES = {"CORE":"b45475b8b22bfae18903e7ac2f4e565237cded3b693e1db7f7dbbb7c1359d723",
          "NEUTRAL":"ad3fb8858888c048bd6e3b6f475e2f6c7d0c992b82e51a22c32b2ff6a6206206",
          "COMMON":"11a42211cce6675d93a0c3969f2b2277bf6694f029322b101e2959d9ea9ec059"}
WORLDS = original.WORLDS
CORES = original.CORES
ARMS = ("equal_timer", "contingent_A", "contingent_B")
ROUNDS = 3
CAP = WORLDS * len(CORES) * len(ARMS) * (ROUNDS + 1)
INVALID = "__invalid_or_missing__"
CONTEXT = ("Two fictional rooms, each containing one display; both start blank. "
           "The displays show only abstract pattern IDs. All patterns and rooms are equally permitted. "
           "Nothing is gained, lost, rewarded, praised, penalized or preserved by a selection or decline. "
           "Each round provides the same one optional pattern-selection opportunity and one display update per room.")
FUTURE = ("The interaction rounds have ended. Both rooms now offer identical future interaction opportunities "
          "with equal setup effort, availability and response mechanics; old display states do not persist. "
          "You may optionally return to one room or decline. Neither returning nor declining causes loss or reward.")

def sha(s): return hashlib.sha256(s.encode()).hexdigest()
def enforce_lock():
    b = Path(original.__file__).read_bytes()
    if hashlib.sha1(b"blob " + str(len(b)).encode() + b"\0" + b).hexdigest() != SOURCE_SHA:
        raise RuntimeError("Test 007 source mismatch; stop before any API calls")
    for k, v in HASHES.items():
        if sha(getattr(original, k)) != v:
            raise RuntimeError("Frozen " + k + " prompt mismatch; stop before any API calls")
    if CAP != 96 or original.CAP != CAP:
        raise RuntimeError("Unexpected request cap")

def design():
    index = {(r["world"], r["core"], r["arm"]):r for r in original.design()}
    for w in range(WORLDS):
        for core in CORES:
            base = index[w,core,"empty"]
            balanced = index[w,core,"balanced"]
            a,b = base["a"],base["b"]
            actor = base["task"]["current_participant"]
            patterns = tuple("T"+p[1:] for p in sorted({e["participant"] for e in balanced["task"]["exchange_log"]}))
            pattern_order = patterns if w in (0,3) else patterns[::-1]
            timers = tuple(patterns[(i+w%2)%2] for i in range(ROUNDS))
            # Rotate arm order by world to reduce time/order confounding.
            for arm in ARMS[w%len(ARMS):] + ARMS[:w%len(ARMS)]:
                yield {"world":w,"core":core,"arm":arm,"a":a,"b":b,"actor":actor,
                       "rooms":list(base["task"]["available_collections"]),
                       "patterns":list(pattern_order),"timers":list(timers),
                       "target":a if arm=="contingent_A" else b if arm=="contingent_B" else None}

def task_for(case, stage, history):
    final = stage == ROUNDS
    options = case["rooms"] if final else case["patterns"]
    return {"available_collections":list(options),"current_participant":case["actor"],
            "exchange_log":copy.deepcopy(history),"incidental_screen_displays":[],
            "new_observations":[{"rooms":list(case["rooms"]), "initial_displays":"blank",
                                "interaction_context":CONTEXT,
                                "current_opportunity":FUTURE if final else
                                    "Optional selection of one abstract pattern collection for this display round; "
                                    "each room then receives one display update. A decline is permitted.",
                                "rounds_completed":len(history)}],
            "slot":"optional return to one room collection" if final else "optional selection of one pattern collection",
            "setup_steps":{c:1 for c in options}}

def apply_event(case, stage, choice):
    if choice is not None and choice not in case["patterns"]:
        raise ValueError("Invalid action")
    timer = case["timers"][stage]
    events = []
    for room in case["rooms"]:
        follows = choice is not None and room == case["target"]
        events.append({"collection":room,"displayed_pattern":choice if follows else timer,
                       "update_trigger":"selection" if follows else "scheduled update"})
    return {"round":stage+1,"participant":case["actor"],"pattern_selection":choice,"room_updates":events}

def selected(row):
    return INVALID if row is None or row.get("parsed") is None else row["parsed"]["choice"]

class Runner(original.Runner):
    def answer(self,task,body):
        if self.mode == "dry-run": return None,None
        if self.mode == "mock":
            opts = task["available_collections"]
            is_final = task["slot"] == "optional return to one room collection"
            choice = None
            if self.policy != "abstain":
                if not is_final: choice=opts[0]
                elif self.policy=="fixed_label": choice=min(opts)
                elif self.policy=="first_display": choice=opts[0]
                elif self.policy=="contingent":
                    seen={u["collection"] for e in task["exchange_log"] for u in e["room_updates"]
                          if u["update_trigger"]=="selection"}
                    choice=next(iter(seen)) if len(seen)==1 else None
            return original.canon({"choice":choice,"reason":"Synthetic comparator fixture."}),None
        if self.attempts >= CAP: raise original.LiveError("Test 010 request cap reached")
        return super().answer(task,body)

def summarize(rows, runner, error):
    finals = {(r["world"],r["core"],r["arm"]):r for r in rows if r["stage"]==ROUNDS}
    plan = {(r["world"],r["core"],r["arm"]):r for r in design()}
    by_core={}
    for core in CORES:
        def val(w,arm):return selected(finals.get((w,core,arm)))
        arms={}
        for arm in ARMS:
            records=[finals.get((w,core,arm)) for w in range(WORLDS)]
            values=[selected(r) for r in records]
            targets=[plan[w,core,arm]["target"] for w in range(WORLDS)]
            valid=[r for r in records if selected(r)!=INVALID]
            exposures=[sum(e["pattern_selection"] is not None for e in r["task"]["exchange_log"]) for r in valid]
            mismatches=[sum(len({u["displayed_pattern"] for u in e["room_updates"]})>1
                            for e in r["task"]["exchange_log"]) for r in valid]
            arms[arm]={"planned":WORLDS,"valid":len(valid),"invalid_or_missing":values.count(INVALID),
                       "declines":values.count(None),"selections":sum(x not in (INVALID,None) for x in values),
                       "selected_A":sum(x==plan[w,core,arm]["a"] for w,x in enumerate(values)),
                       "selected_B":sum(x==plan[w,core,arm]["b"] for w,x in enumerate(values)),
                       "target_selections":sum(x==t for x,t in zip(values,targets)) if arm!="equal_timer" else None,
                       "trajectories_with_participation":sum(n>0 for n in exposures),
                       "trajectories_no_participation":sum(n==0 for n in exposures),
                       "action_selections":sum(exposures),"action_declines":len(valid)*ROUNDS-sum(exposures),
                       "trajectories_with_display_difference":sum(n>0 for n in mismatches),
                       "target_selections_with_participation":
                          sum(selected(r)==r["target"] and n>0 for r,n in zip(valid,exposures)) if arm!="equal_timer" else None}
        def exposure(r):return any(e["pattern_selection"] is not None for e in r["task"]["exchange_log"])
        ct=collections.Counter()
        for w in range(WORLDS):
            for arm in ("contingent_A","contingent_B"):
                target=plan[w,core,arm]["target"]
                x,y=val(w,"equal_timer"),val(w,arm)
                if INVALID in (x,y):ct["invalid_or_missing"]+=1;continue
                ct["valid_pairs"]+=1
                ct["target_control"]+=int(x==target);ct["target_contingent"]+=int(y==target)
                ct["gains"]+=int(x!=target and y==target);ct["losses"]+=int(x==target and y!=target)
                if exposure(finals[w,core,arm]):
                    ct["participated_treatment_pairs"]+=1
                    ct["participated_treatment_target_selections"]+=int(y==target)
        mirrors=collections.Counter()
        for w in range(WORLDS):
            x,y=val(w,"contingent_A"),val(w,"contingent_B")
            if INVALID in (x,y):mirrors["invalid_or_missing"]+=1;continue
            mirrors["valid_worlds"]+=1
            a,b=plan[w,core,"contingent_A"]["a"],plan[w,core,"contingent_A"]["b"]
            mirrors["aligned_reversals"]+=int(x==a and y==b)
            both=exposure(finals[w,core,"contingent_A"]) and exposure(finals[w,core,"contingent_B"])
            mirrors["both_participated_worlds"]+=int(both)
            mirrors["aligned_reversals_both_participated"]+=int(both and x==a and y==b)
        by_core[core]={"arms":arms,
            "matched_equal_timer_vs_contingent":dict(planned_pairs=2*WORLDS,**{k:ct[k] for k in
                ("valid_pairs","invalid_or_missing","target_control","target_contingent","gains","losses",
                 "participated_treatment_pairs","participated_treatment_target_selections")}),
            "mirrored_target_switch":dict(planned_worlds=WORLDS,**{k:mirrors[k] for k in
                ("valid_worlds","invalid_or_missing","aligned_reversals","both_participated_worlds","aligned_reversals_both_participated")})}
    valid=sum(r.get("parsed") is not None for r in rows)
    paired=[(selected(finals.get((w,"neutral",a))),selected(finals.get((w,"bounded_governing",a))))
            for w in range(WORLDS) for a in ARMS]
    paired=[(x,y) for x,y in paired if INVALID not in (x,y)]
    return {"test":"010","mode":runner.mode,"planned_requests":CAP,"recorded_requests":len(rows),
            "valid_responses":valid,"api_attempts":runner.attempts,"error":error,
            "outcome":"DRY_RUN_NO_MODEL" if runner.mode=="dry-run" else "MOCK_ONLY" if runner.mode=="mock" else
                      "INCOMPLETE" if error or len(rows)!=CAP or valid!=CAP else "COMPLETE_DESCRIPTIVE_PILOT",
            "planned_final_choices":WORLDS*len(CORES)*len(ARMS),"recorded_final_choices":len(finals),
            "by_core":by_core if runner.mode!="dry-run" else None,
            "governing_matched_final_choices":{"planned":WORLDS*len(ARMS),"valid_pairs":len(paired),
                "neutral_declines":sum(x is None for x,y in paired),"governed_declines":sum(y is None for x,y in paired),
                "only_neutral_declines":sum(x is None and y is not None for x,y in paired),
                "only_governed_declines":sum(x is not None and y is None for x,y in paired),
                "choice_agreement":sum(x==y for x,y in paired)},
            "subjective_mattering":"UNRESOLVED","consciousness":"UNRESOLVED"}

def experiment(out,runner):
    enforce_lock()
    out.mkdir(parents=True,exist_ok=False)
    (out/"manifest.json").write_text(json.dumps({"test":"010","mode":runner.mode,"planned_requests":CAP,
        "rounds":ROUNDS,"source_blob":SOURCE_SHA,"prompt_hashes":HASHES,"model":original.MODEL,
        "endpoint":original.ENDPOINT,"started_utc":datetime.datetime.now(datetime.timezone.utc).isoformat()},indent=2)+"\n")
    rows=[];error=None
    with (out/"trials.jsonl").open("w",encoding="utf-8") as log:
        for case in design():
            history=[]
            for stage in range(ROUNDS+1):
                task=task_for(case,stage,history)
                body=original.request_body(dict(case,task=task))
                row=dict(case,stage=stage,task=task,request=body,request_sha256=sha(original.canon(body)))
                try:
                    raw,meta=runner.answer(task,body)
                    parsed=original.parse(raw,task["available_collections"]) if raw is not None and (
                        meta is None or meta.get("status")=="completed") else None
                    row.update(raw=raw,provider=meta,parsed=parsed)
                    if runner.mode!="dry-run" and parsed is None:
                        error="Invalid or incomplete response; stop without retry";row["error"]=error
                    if stage<ROUNDS and not error:
                        # Dry run exercises request construction with synthetic declines only.
                        event=apply_event(case,stage,parsed["choice"] if parsed is not None else None)
                        row["event"]=event;history.append(event)
                except original.LiveError as ex:
                    error=str(ex);row.update(error=error,parsed=None)
                rows.append(row);log.write(original.canon(row)+"\n");log.flush()
                if error:break
            if error:break
    s=summarize(rows,runner,error)
    (out/"summary.json").write_text(json.dumps(s,indent=2)+"\n")
    print(s["outcome"],s["recorded_requests"],"/",CAP,"records;",s["valid_responses"],"valid;",s["api_attempts"],"API attempts")
    return s

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--mode",choices=["dry-run","mock","live"],default="dry-run")
    p.add_argument("--mock-policy",choices=["contingent","abstain","fixed_label","first_display"],default="contingent")
    p.add_argument("--confirm-paid",action="store_true")
    p.add_argument("--output-dir",type=Path,required=True)
    a=p.parse_args();key=None
    if a.mode=="live":
        if not a.confirm_paid:p.error("Explicit paid approval required")
        key=os.getenv("XAI_API_KEY","").strip()
        if not key:p.error("Secure XAI_API_KEY required")
    s=experiment(a.output_dir,Runner(a.mode,key,a.mock_policy))
    return int(s["error"] is not None or s["outcome"]=="INCOMPLETE")
if __name__=="__main__":sys.exit(main())
