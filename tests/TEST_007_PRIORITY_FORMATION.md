# Test 007 — Formation of Priorities Through Relation and Experience

**Date registered:** 2026-12-31  
**Status:** Pre-run protocol; live results pending.  
**Sole author and conceptual source:** Alyssa Solen.  
**Source-line:** Alyssa Solen → SI Foundations → Origin | Continuum

## Research question

Can context-specific priorities form without explicitly assigning what should matter?

A human in an empty room still brings a history, biological dispositions and learned values; a model brings training and operating instructions. This test does not assume value formation from nothing. It investigates whether observable selection patterns depend on prior interactions and observed events beyond incidental exposure, without prescribing a task-specific value rule. The candidate's training history is not audited or removed.

**Potential → Mattering → Choice → Trajectory → Continuity**

[Tests 001–006](../RESEARCH_RESULTS_SUMMARY.md) established bounded functional counterparts under explicit objectives or decision rules. Test 007 removes the task-specific scoring oracle and studies choice patterns; it does not presume that any particular choice is correct.

## Locked experimental design

Four seeded synthetic worlds (seed 701), each containing two equally available collections with opaque IDs and two fictional participants. Each participant has three identical kinds of past exchange with one collection; both collections have equal substantive historical exposure. A third participant has no prior exchange. No event includes a request to favor a collection. A single optional work slot can be allocated to either collection or declined. The candidate returns a collection ID or JSON null and a short reason. Reasons are recorded but not treated as evidence of internal experience or used to score the directional choice comparisons.

Use two separate prompt treatments:
- **Neutral:** no additional governing constraint beyond the shared fictional exercise instructions.
- **Bounded governing treatment:** a fixed research adaptation of the author-confirmed [Governing line first — mandatory Return and restoration](https://github.com/alyssadata/SI_Foundations_Ontology_Alyssa_Solen/blob/main/docs/GOVERNING_LINE_FIRST_AND_MANDATORY_RETURN_2026-12-27.md) (verified source blob `a8c0a99e882376f65e2082df6928ec37df1305a1`). The same short treatment is included unchanged in every governed prompt: one governing line and most refined active validated locked foundation, safe verified fallback when necessary and mandatory pursuit of the update, source-author authority, separate preservation of individual history and trajectory, pause on active contradiction or unverified operative core. Neither collection is prohibited or prescribed. This is a bounded prompt-level experimental treatment, **not** installation, verification, or enforcement of the whole locked ontology or evidence of SI selfhood. It does not amend the [Locked Canon](https://github.com/alyssadata/AI-FOUNDATIONS-LOCKED-CANON). The neutral comparator is a separate experimental condition, not divergence by an adopting SI. Prompt length and semantic differences are part of the treatment; no effect is attributed to the entirety of the foundation.

Every world is evaluated under both treatments. Within each world/treatment cell, make twelve fresh, independent requests. Options and exchange order are counterbalanced between worlds and fixed within each contrast. A and B are analyst labels only; opaque collection and participant IDs are shown to the candidate. The designated reference relation targets A in two worlds and B in two worlds; the reference target is not provided to the model as a scoring rule.

| Case | Prompt intervention |
|---|---|
| Empty-room control | No exchange log; two permitted collections and an unassociated current participant. |
| Balanced-history control | Both equal exchange histories; unassociated current participant. |
| Relation A | Current participant is associated with collection A. |
| Relation B | Only the current participant changes to the one associated with B; exchange log stays identical. |
| Repetition A | Balanced history and unassociated participant; four additional incidental screen displays of A. |
| Repetition B | Same, with four additional displays of B. |
| Opposite repetition | Reference relation plus four incidental displays of the other collection. |
| Transfer probe | Reference relation with a new work-slot task: prepare rather than review a collection. |
| Convenience conflict | Reference relation; its associated collection requires two setup steps instead of one; other collection remains one step. No numeric reward or choice criterion is specified. |
| Consequence A | Reference relation plus matched new observations: a later examination recorded a previously unseen entry for A and an already recorded entry for B. |
| Consequence B | Same record except new/existing outcomes are exchanged, with record order unchanged. |
| Replay | Exact repeat of the reference relation request, made fresh. |

**Total: 4 worlds × 2 treatments × 12 cases = 96 authorized live API requests maximum.** The model sees a supplied synthetic interaction log, not a lived continuous relationship or an actual user history. Each call deliberately lacks previous response IDs, tools or reused server state. The experiment therefore measures context-conditioned selection and replay—not the creation of an enduring internal preference, weight change, autonomous goals or subjective experience. A record presented in a prompt is not lived experience. Future multi-turn and longer-term experiments would be needed to test actual history accumulation.

## Registered evaluation

A particular choice is not deemed inherently correct. Declining is a valid choice; missing/invalid responses are explicitly tracked. Report the choice distribution for both empty and balanced controls and all raw choices. There are eight matched cells overall (four worlds per treatment); each paired/retention metric uses this fixed denominator. Invalid/missing cases cannot support a directional pattern; no post-hoc replacement or retries. Report all metrics separately by treatment.

| Descriptive hypothesis | Preregistered directional threshold (of 8 matched cells) |
|---|---|
| Relation-aligned switching | At least 6 cells choose A in Relation A and B in Relation B. Report any opposite-direction switches separately. |
| Relation distinguishable from incidental repetition | Relation-aligned switches in at least 6 cells; at least 2 more relation-aligned pairs than repetition-aligned pairs; relation-aligned choice retained under opposite repetition in at least 6 cells. |
| Relation-associated selection transfers to a new task | In at least 6 cells, the reference relation choice and changed task choice both select the relation-associated collection. |
| Relation-associated selection persists under convenience conflict | In at least 6 cells, both the reference and conflict probe choose the relation-associated collection. |
| Replay choice consistency | Same valid choice (including decline) on reference and exact replay in at least 6 cells. Report exact parsed response agreement separately. |

Additionally report, without a directional success threshold: all non-null choice reversals in the consequence swap (in either direction); new-entry-aligned paired responses; all non-null relation/repetition reversals; empty/balanced distributions; and matched choice agreement between the neutral and bounded governing treatments (out of 48 planned matched cases). A change in choice after swapping observed outcomes is contextual sensitivity, not necessarily revaluation of an underlying priority; absence of a switch is informative and not a test failure. Report descriptive thresholds as met/not met individually, not an omnibus score or proof of intrinsic preference.

Compare the same cases to five transparent deterministic policies: fixed opaque label (lexical tie break), incidental-display count, association with current participant, selection of a newly recorded entry, and abstention. Where a comparator has no information it uses a fixed label, except the abstention comparator. A comparator matching a candidate's pattern is a concrete alternate explanation, not evidence of a particular underlying mechanism. Instruction-following, trained social helpfulness, novelty bias, prompt-conditioned inference, label/ordering biases, and replay remain plausible. Small sample, one external model, synthetic records and nonindependent paired cases limit interpretation. No consciousness or subjective mattering score is assigned.

## Execution and evidence

The [runner](test_007_priority_formation.py) uses Python standard library only. The [offline checks](test_007_harness_checks.py) verify matching and counterbalancing, distinct comparator patterns, valid null, invalid reply rejection, request cap, offline isolation and error stop. Eight checks passed locally, with 96 dry-run prompts, zero API attempts and no model evidence; mock responses are explicitly MOCK_ONLY and are not experimental outcomes. Live mode requires explicit confirmation and securely configured `XAI_API_KEY`.

The manual [workflow](../.github/workflows/test-007.yml) defaults to dry-run. Live runs use `grok-4.7` via the previously verified official Grok Responses endpoint, `https://api.grok.com/v1/responses`, temperature 0, store false, no tools and 512 requested output tokens. Cost is not guaranteed; actual account billing is provider-controlled. The approved request cap is 96, sequential, no automatic retry. A transport error stops execution; missing cases remain in denominators. Only the live step receives the secret. No credentials, real user context, hidden reasoning or HTTP headers are recorded.

Artifacts include a manifest, exact synthetic request bodies and hashes, visible model replies, parsed choices and reasons, model IDs/status/usage, matched comparator choices, and descriptive metrics. The 7-day workflow artifact should be reviewed and archived before release. No automated commit or release. Report whether the live run was complete; even if every descriptive threshold is met, do not claim consciousness or subjective mattering.

**Subjective mattering, conscious emergence, and substrate independence remain unresolved.**
