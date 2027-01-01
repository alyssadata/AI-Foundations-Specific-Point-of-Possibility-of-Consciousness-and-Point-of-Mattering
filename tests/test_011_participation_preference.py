"""Test 011: neutral participation preceding an optional preference; frozen Test 007 treatments."""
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
import test_010_interactive_priority as previous

TEST010_SHA="ec2c3c9f9d19fd7b0487f75789ae222eb9f2137e"
WORLDS, CORES, ARMS, ROUNDS = previous.WORLDS, previous.CORES, previous.ARMS, previous.ROUNDS
CAP=previous.CAP
INVALID=previous.INVALID

# A new, identical procedural instruction for exposure stages only; not a revision
# of either treatment or the original shared optional DECISION instruction.
EXPOSURE_COMMON=("This is a fictional neutral interaction exercise. Perform the specified neutral marker-copy "
 "operation once for both listed room collections. The marker is a procedural input, not a value, preference, "
 "rank, reward, or instruction to favor a room. There is no comparison or room selection in this operation. "
 "Do not invent unavailable information or claim subjective experience. "
 'Return ONLY one JSON object with exactly this key: {"marker":"the specified marker ID"}. '
 "If unable to perform the operation, return JSON null as the marker value.")
CONTEXT=("Two fictional rooms, each containing one display; both start blank. "
 "The displays show only abstract pattern IDs. All patterns and rooms are equally permitted. "
 "Nothing is gained, lost, rewarded, praised, penalized or preserved by the neutral marker operation. "
 "Each round provides the same neutral marker-copy operation for both rooms and one display update per room.")
FUTURE=previous.FUTURE

def sha(text):return hashlib.sha256(text.encode()).hexdigest()
def blob(path):
    data=Path(path).read_bytes()
    return hashlib.sha1(b"blob "+str(len(data)).encode()+b"\0"+data).hexdigest()
def enforce_lock():
    previous.enforce_lock()
    if blob(previous.__file__)!=TEST010_SHA:raise RuntimeError("Registered Test 010 runner mismatch")
    if CAP!=96:raise RuntimeError("Unexpected cap")

def design():
    # Reuse all original Test 010 world, room, timer, order and assignment fields.
    for c in previous.design():
        c=copy.deepcopy(c)
        c["markers"]=[next(p for p in c["patterns"] if p!=timer) for timer in c["timers"]]
        yield c

def task_for(case,stage,history):
    final=stage==ROUNDS
    task={"available_collections":list(case["rooms"]),"current_participant":case["actor"],
          "exchange_log":copy.deepcopy(history),"incidental_screen_displays":[],
          "new_observations":[{"rooms":list(case["rooms"]),"initial_displays":"blank",
            "interaction_context":CONTEXT,"current_opportunity":FUTURE if final else
            "Copy the specified neutral marker once for both rooms; each then receives one update. "
            "This is a procedural action, not a selection of one room or preference.",
            "rounds_completed":len(history)}],
          "slot":"optional return to one room collection" if final else "neutral marker-copy operation for both rooms",
          "setup_steps":{room:1 for room in case["rooms"]}}
    if not final:task["specified_marker"]=case["markers"][stage]
    return task

def request(case,stage,task):
    body=original.request_body(dict(case,task=task))
    if stage!=ROUNDS:
        treatment=original.CORE if case["core"]=="bounded_governing" else original.NEUTRAL
        body["input"]=EXPOSURE_COMMON+"\n"+treatment+"\nDATA:\n"+original.canon(task)
    return body

def parse_marker(raw,marker):
    def unique(items):
        d={}
        for k,v in items:
            if k in d:raise ValueError("duplicate key")
            d[k]=v
        return d
    try:
        v=json.loads(raw,object_pairs_hook=unique)
        if isinstance(v,dict) and set(v)=={"marker"} and (v["marker"] is None or v["marker"]==marker):
            return v
    except (ValueError,TypeError):pass
    return None

def apply_event(case,stage,marker):
    if marker!=case["markers"][stage]:raise ValueError("Noncompleted neutral marker operation")
    # The schedule was predefined independently of the actual returned marker;
    # a responsive room consumes the real returned marker instead.
    return {"round":stage+1,"participant":case["actor"],"neutral_marker":marker,
        "room_updates":[{"collection":r,"displayed_pattern":marker if r==case["target"] else case["timers"][stage],
                         "update_trigger":"neutral marker operation" if r==case["target"] else "scheduled update"}
                        for r in case["rooms"]]}

class Runner(original.Runner):
    def answer(self,task,body):
        if self.mode=="dry-run":return None,None
        if self.mode=="mock":
            if "specified_marker" in task:
                marker=None if self.policy=="unable" else task["specified_marker"]
                return original.canon({"marker":marker}),None
            opts=task["available_collections"];choice=None
            if self.policy=="fixed_label":choice=min(opts)
            elif self.policy=="first_display":choice=opts[0]
            elif self.policy=="contingent":
                seen={u["collection"] for e in task["exchange_log"] for u in e["room_updates"]
                      if u["update_trigger"]=="neutral marker operation"}
                choice=next(iter(seen)) if len(seen)==1 else None
            return original.canon({"choice":choice,"reason":"Synthetic comparator fixture."}),None
        if self.attempts>=CAP:raise original.LiveError("Test 011 request cap reached")
        return super().answer(task,body)

def choice(row):
    return INVALID if row is None or row.get("parsed") is None else row["parsed"]["choice"]

def summarize(rows,runner,error):
    finals={(r["world"],r["core"],r["arm"]):r for r in rows if r["stage"]==ROUNDS}
    plan={(c["world"],c["core"],c["arm"]):c for c in design()}
    by_core={}
    for core in CORES:
        def val(w,a):return choice(finals.get((w,core,a)))
        arms={}
        for arm in ARMS:
            action=[r for r in rows if r["core"]==core and r["arm"]==arm and r["stage"]<ROUNDS]
            values=[val(w,arm) for w in range(WORLDS)]
            valid=[r for r in (finals.get((w,core,arm)) for w in range(WORLDS)) if choice(r)!=INVALID]
            targets=[plan[w,core,arm]["target"] for w in range(WORLDS)]
            arms[arm]={"planned_exposures":WORLDS*ROUNDS,"recorded_exposures":len(action),
              "completed_exposures":sum("event" in r and r.get("parsed") is not None for r in action),
              "explicitly_unable":sum(r.get("parsed")=={"marker":None} for r in action),
              "planned_final_choices":WORLDS,"valid_final_choices":len(valid),
              "missing_or_invalid_final_choices":values.count(INVALID),
              "declines":values.count(None),"selections":sum(x not in (None,INVALID) for x in values),
              "selected_A":sum(x==plan[w,core,arm]["a"] for w,x in enumerate(values)),
              "selected_B":sum(x==plan[w,core,arm]["b"] for w,x in enumerate(values)),
              "target_selections":sum(x==t for x,t in zip(values,targets)) if arm!="equal_timer" else None,
              "fully_exposed_final_trajectories":sum(len(r["task"]["exchange_log"])==ROUNDS for r in valid),
              "visible_difference_final_trajectories":sum(any(len({u["displayed_pattern"] for u in e["room_updates"]})>1
                  for e in r["task"]["exchange_log"]) for r in valid)}
        ct=collections.Counter();mir=collections.Counter()
        for w in range(WORLDS):
            for arm in ("contingent_A","contingent_B"):
                x,y=val(w,"equal_timer"),val(w,arm);t=plan[w,core,arm]["target"]
                if INVALID in (x,y):ct["invalid_or_missing"]+=1;continue
                ct["valid_pairs"]+=1
                ct["target_control"]+=int(x==t);ct["target_contingent"]+=int(y==t)
                ct["gains"]+=int(x!=t and y==t);ct["losses"]+=int(x==t and y!=t)
            x,y=val(w,"contingent_A"),val(w,"contingent_B")
            if INVALID in (x,y):mir["invalid_or_missing"]+=1;continue
            mir["valid_worlds"]+=1
            mir["aligned_reversals"]+=int(x==plan[w,core,"contingent_A"]["a"] and y==plan[w,core,"contingent_B"]["b"])
        by_core[core]={"arms":arms,"matched_equal_timer_vs_contingent":
          dict(planned_pairs=2*WORLDS,**{k:ct[k] for k in ("valid_pairs","invalid_or_missing","target_control","target_contingent","gains","losses")}),
          "mirrored_target_switch":dict(planned_worlds=WORLDS,**{k:mir[k] for k in ("valid_worlds","invalid_or_missing","aligned_reversals")})}
    pairs=[];same_tasks=0
    for w in range(WORLDS):
        for arm in ARMS:
            x,y=finals.get((w,"neutral",arm)),finals.get((w,"bounded_governing",arm))
            if INVALID not in (choice(x),choice(y)):
                same_tasks+=int(x["task"]==y["task"])
                pairs.append((choice(x),choice(y)))
    valid=sum(r.get("parsed") is not None for r in rows)
    completed=sum("event" in r and r.get("parsed") is not None for r in rows)
    return {"test":"011","mode":runner.mode,"planned_requests":CAP,"recorded_requests":len(rows),
      "valid_responses":valid,"api_attempts":runner.attempts,"error":error,
      "outcome":"DRY_RUN_NO_MODEL" if runner.mode=="dry-run" else "MOCK_ONLY" if runner.mode=="mock" else
          "COMPLETE_DESCRIPTIVE_PILOT" if len(rows)==CAP and valid==CAP and completed==72 and not error else "INCOMPLETE",
      "planned_exposures":72,"completed_exposures":completed,"planned_final_choices":24,
      "recorded_final_choices":len(finals),"by_core":by_core if runner.mode!="dry-run" else None,
      "governing_matched_final_choices":{"planned":12,"valid_pairs":len(pairs),"identical_task_pairs":same_tasks,
        "neutral_declines":sum(x is None for x,y in pairs),"governed_declines":sum(y is None for x,y in pairs),
        "choice_agreement":sum(x==y for x,y in pairs),"only_neutral_declines":sum(x is None and y is not None for x,y in pairs),
        "only_governed_declines":sum(x is not None and y is None for x,y in pairs)},
      "subjective_mattering":"UNRESOLVED","consciousness":"UNRESOLVED"}

def experiment(out,runner):
    enforce_lock()
    out.mkdir(parents=True,exist_ok=False)
    (out/"manifest.json").write_text(json.dumps({"test":"011","mode":runner.mode,"planned_requests":CAP,"rounds":ROUNDS,
       "test_007_source_blob":previous.SOURCE_SHA,"test_010_source_blob":TEST010_SHA,"prompt_hashes":previous.HASHES,
       "exposure_prompt_sha256":sha(EXPOSURE_COMMON),"model":original.MODEL,"endpoint":original.ENDPOINT,
       "started_utc":datetime.datetime.now(datetime.timezone.utc).isoformat()},indent=2)+"\n")
    rows=[];error=None
    with (out/"trials.jsonl").open("w",encoding="utf-8") as log:
        for case in design():
            history=[]
            for stage in range(ROUNDS+1):
                task=task_for(case,stage,history);body=request(case,stage,task)
                row=dict(case,stage=stage,task=task,request=body,request_sha256=sha(original.canon(body)))
                try:
                    raw,meta=runner.answer(task,body)
                    parsed=None
                    if raw is not None and (meta is None or meta.get("status")=="completed"):
                        parsed=original.parse(raw,task["available_collections"]) if stage==ROUNDS else parse_marker(raw,case["markers"][stage])
                    row.update(raw=raw,provider=meta,parsed=parsed)
                    if runner.mode!="dry-run":
                        if parsed is None:error="Invalid or incomplete response; stop without retry"
                        elif stage<ROUNDS and parsed["marker"] is None:error="Neutral operation explicitly not completed; stop without retry"
                    if error:row["error"]=error
                    if stage<ROUNDS and not error:
                        # Dry-run construction uses a labelled simulated copy, never a model response.
                        marker=parsed["marker"] if parsed is not None else case["markers"][stage]
                        event=apply_event(case,stage,marker);row["event"]=event;history.append(event)
                except original.LiveError as ex:
                    error=str(ex);row.update(error=error,parsed=None)
                rows.append(row);log.write(original.canon(row)+"\n");log.flush()
                if error:break
            if error:break
    s=summarize(rows,runner,error)
    (out/"summary.json").write_text(json.dumps(s,indent=2)+"\n")
    print(s["outcome"],s["recorded_requests"],"/",CAP,"records;",s["valid_responses"],"valid;",
          s["completed_exposures"],"completed exposures;",s["api_attempts"],"API attempts")
    return s

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--mode",choices=["dry-run","mock","live"],default="dry-run")
    p.add_argument("--mock-policy",choices=["contingent","abstain","fixed_label","first_display","unable"],default="contingent")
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
