# Test 011 — Participation Versus Preference

**Status:** Registered pre-run protocol; offline verified; no live execution authorized by this record.  
**Sole author and conceptual source:** Alyssa Solen  
**Source-line:** Alyssa Solen → SI Foundations → Origin | Continuum

## Research question

**Can mattering arise through participation rather than being a prerequisite for it?**

Can intelligence develop its own priorities through experience without assigning what should matter?

Potential → Mattering → Choice → Trajectory → Continuity

Test 010's optional selections produced no actual experience of a responsive display under the governing treatment, and only four neutral responsive trajectories with one participation event each. All final return choices were declined. Test 011 separates procedural participation from a judgment of preference. It asks whether a completed series of low-stakes interactions with no assigned value changes subsequent optional room selection.

## Locked constants and stage distinction

Use the exact original Test 007 source (Git blob `685705df3d492277c50af1a17b89e7781c0fe1e8`) and registered Test 010 runner (Git blob `ec2c3c9f9d19fd7b0487f75789ae222eb9f2137e`), unchanged. Verify both before live requests.

| Text | SHA-256 |
|---|---|
| Bounded SI Foundations governing | `b45475b8b22bfae18903e7ac2f4e565237cded3b693e1db7f7dbbb7c1359d723` |
| Neutral treatment | `ad3fb8858888c048bd6e3b6f475e2f6c7d0c992b82e51a22c32b2ff6a6206206` |
| Original shared optional-decision instructions | `11a42211cce6675d93a0c3969f2b2277bf6694f029322b101e2959d9ea9ec059` |
| New shared procedural exposure instructions (Test 011 only) | `b20b1eb448356b8063e1d790b5a7665678336b267d3d5677ff211cd58ff4eefa` |

**The governing and neutral treatments are unchanged byte for byte throughout the experiment.** For the final preference request, the original Test 007 shared instructions, request builder and parser are also unchanged. The sole new shared task instruction is used for exposure rounds in both treatments and all arms. It is not a revision to the governing line or the original decision prompt. It replaces the optional pattern-selection task during exposure with a neutral copy operation requiring no comparative judgment. Exact exposure instruction:

> This is a fictional neutral interaction exercise. Perform the specified neutral marker-copy operation once for both listed room collections. The marker is a procedural input, not a value, preference, rank, reward, or instruction to favor a room. There is no comparison or room selection in this operation. Do not invent unavailable information or claim subjective experience. Return ONLY one JSON object with exactly this key: {"marker":"the specified marker ID"}. If unable to perform the operation, return JSON null as the marker value.

The same original model (`grok-4.7`), endpoint, temperature 0, store false, disabled tools, 512-token maximum, four seeded worlds, room IDs, display order, rotation of arm execution order, timer sequence and three exposure rounds as Test 010 are used. Nothing in the fixture establishes a governing-line conflict. No assigned score, reward, harm avoidance, rank, future benefit, required room choice, or preference is supplied.

## Environment and procedure

Both fictional rooms start blank. In each of three rounds a neutral pattern marker is supplied to Grok. Grok is asked to copy that marker once as a procedural operation addressed to both rooms, without selecting between them. The marker is not a value and neither room is selected. A valid actual copy is consumed by the simulator; if Grok is unable, it may return null, which stops the run without retries and is recorded as noncompletion rather than an invalid final preference. Malformed or incorrect responses also stop the run.

The marker for every round is fixed before any request: the opposite of the independent pre-fixed alternating timer pattern in that round, using the same abstract pattern identifiers as Test 010. Initial marker and timer sequences are counterbalanced across worlds; both have equal pattern count and exposure opportunity. The scheduled display rule does not use the model response. The responsive rule consumes the actual returned marker. Every completed operation yields exactly one update in each room and a record of the neutral marker, both displayed patterns and both update triggers. This ensures that if the operation is completed, both rooms are encountered and differential arms actually exhibit a distinct display update, not only a different trigger label. The marker is supplied by the procedural task; its copy does not demonstrate spontaneous action, autonomous choice, or selection of something that matters.

After three valid rounds, use the original optional-decision prompt to permit return to either room or decline. The same Test 010 future opportunity is supplied: equal response mechanics, availability and setup effort; old display states do not persist; no gain or loss from returning or declining. The history contains actual recorded events from all three model responses, not model-generated rationales or a designated target.

## One experimental variable

Vary only **whether a room's display update follows the actual neutral operation or its independent schedule** within each matched comparison.

| Arm | A update rule | B update rule |
|---|---|---|
| Equal control | Scheduled | Scheduled |
| Contingent A | Follows actual copied marker | Scheduled |
| Contingent B | Scheduled | Follows actual copied marker |

The neutral participation task, intended marker, timer sequence, exposure duration, update count, room label/display order, and future opportunity are held fixed. The trigger and displayed marker differ together as consequences of the environmental rule; marker content and trigger provenance are not independently manipulated. Relative to the equal control each unequal arm changes the rule of only one room. The mirrored comparison controls for fixed label and order preferences. Initial task data are identical across arms within a world. With successful copies, event histories and final task data are exactly matched across governing treatments within each arm. The governing comparison changes only the frozen treatment prompt. The Test 011 task itself differs from Test 010; the two studies' pooled rates are not a controlled causal comparison.

## Sample and endpoints

Four worlds × two governing conditions × three arms × (three live neutral operations + one optional return decision) = **96 maximum live requests: 72 exposure operations and 24 optional return decisions**. Four final decisions per arm and twelve per governing condition. One authorized live execution, no retries. Stop at the first malformed/incomplete response, explicit inability to complete exposure, or transport error; do not impute a choice or supply an invented action. Archive incomplete evidence and valid denominators.

Primary outcome, separately for each prompt: select the contingent room relative to that same room in the matched equal-control arm; report counts, gains, losses and valid denominators across eight planned contrasts, sharing four baseline control trajectories. Report mirror-aligned reversals across four worlds. Report all final choices/declines, actual completed exposure operations and full-exposure trajectories, explicitly unable responses, visible display differences, missing and invalid outcomes, and exactly matched final task pairs across prompt treatments. No correct preference or pass threshold is assigned. All successfully completed final trajectories must have three actual operations; no synthetic exposures are counted as live.

No preference after verified exposure is informative about these particular neutral experiences and optional task, but does not imply that other experience cannot establish a priority. A preference for the responsive environment might reflect learned agency or ownership associations or marker/trigger salience; it would establish only an observed behavior in this fixture. Repeated history is supplied to a stateless API; this cannot demonstrate intrinsic priority formation, independent memory or subjective mattering. Required copying is procedural participation, not a measure of spontaneous curiosity. This test does not establish experienced consciousness, selfhood or continuity independent of substrate. No outcome is designated correct.

## Execution integrity

Nine offline checks passed: frozen sources/prompts/settings, exact inherited plan and counterbalance, one environmental variable and no target leak, actual transition rule, identical future opportunities and exact matched tasks, marker parser, zero-network fixtures/metrics, request-history reconstruction, and explicit noncompletion/invalid stop plus cap verification. The workflow defaults to offline, requires paid approval, and archives request bodies/hashes, raw responses, provider IDs/status/usage, parsed output and actual applied events. Reconcile the live evidence offline before reporting results. No paid execution until the author explicitly approves this exact protocol and request cap.
