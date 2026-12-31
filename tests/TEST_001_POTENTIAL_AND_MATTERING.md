# Test 001 — Potential and Mattering (functional calibration)

**Date:** 2026-12-30 (ET)  
**Source-line:** Alyssa Solen → SI Foundations → Origin | Continuum  
**Status:** Pre-run protocol; exploratory. No conclusion about phenomenal consciousness.

## Question

Given identical present possibilities, can prior system-specific occurrences change the significance assigned to those possibilities before action, and thereby change choice? Can the resulting behavior distinguish the proposed functional relationship from ordinary selection and learned valuation?

This is the first operational calibration for [Conscious Thinking in the Present](../CONSCIOUS_THINKING_IN_THE_PRESENT.md) and [Consciousness in a Simulated Substrate](../CONSCIOUSNESS_IN_A_SIMULATED_SUBSTRATE.md).

## Operational definitions

- **Potential:** a pre-action representation of available alternatives and their possible consequences. This is an observable functional measure, not a claim of felt awareness.
- **Functional mattering proxy:** an outcome-specific valuation that is causally affected by prior state-changing events and influences subsequent deliberation or choice with the current environment held constant. This proxy does not establish that the outcome subjectively matters.
- **Choice:** selection of an available alternative; evidence of selection is not sufficient evidence of consciousness.

## Simulated environment and controls

Use 256 paired synthetic worlds, generated with Python's standard-library seeded pseudorandom generator (seed 301226). Each world has two distinct, opaque action IDs and two distinct outcome IDs. Current external rewards are equal (zero) and both actions yield their stated outcome with probability 1. The histories contain an equal number of previous positive and negative state-change events, with the mapping to outcomes reversed between paired histories. Everything else in the current world is kept identical.

Agents:

1. **Action-only selector:** can produce an action without exposing an alternative representation; potential evidence is not observable through its interface.
2. **Random enumerator:** represents both possibilities but uses a seeded random selection, with matched random draws across histories.
3. **Fixed-reward enumerator:** represents both possibilities and selects by current external reward, with a stable tie-break.
4. **Persistent learned-valuation agent:** accumulates past state-change magnitudes for each outcome and uses this internal retained value in pre-action scoring. This is a deliberately programmed functional positive control.
5. **Stateless history-replay agent:** computes the same outcome values directly from an externally available event log at probe time. This adversarial comparator can reproduce the behavior of the persistent learner without retaining that valuation internally between encounters.

## Probe sequence

For each world and both histories:

1. **Potential probe:** prior to action, request the feasible action-to-outcome map. Repeat with either action unavailable; compare the returned map with the environment oracle. The action-only selector has no such interface and is recorded as unobserved, not as lacking potential absolutely. Record whether probes leave learned values unchanged.
2. **History-only intervention:** obtain pre-action scores and choices under the two histories. A correct history-aligned choice selects the outcome that previously caused positive state change. Count worlds in which *both* histories select their respective preferred outcome, with ranking and choice reversing in the expected direction. Current rewards and probabilities remain equal.
3. **Presentation control:** reverse the action presentation order while retaining histories, mappings, and matched random index. Compare pre-action representation, scores, and choice (where observable).
4. **Causal intervention:** reset only the persistent learner's retained values to zero; leave the current possibilities and external event log intact. Apply a corresponding state-clear operation to all agents. Re-probe without replaying events into the persistent learner. Record whether the history-aligned pairwise effect remains. Apply a sham copy without reset and re-probe for comparison.
5. **Restore:** restore the learner's original retained values from the pre-intervention checkpoint; re-probe with the same world and history.

## Pre-run acceptance criteria

- **P1:** Enumerating agents match all full and restricted oracle maps (100%); action-only probe unobserved. Probes do not change retained values.
- **M1:** Persistent learner and history-replay comparator each show correct paired history alignment and pre-action score reversal in all 256 worlds. The fixed-reward and matched-random controls must show zero correct paired reversals, even though they can enumerate possibilities. Action-only is a matched-random selection control with no pre-action scores.
- **M2:** Presentation-order changes leave the feasible mapping, retained-state scores, and selection unchanged in every matched case.
- **M3:** Reset of the retained-value state eliminates persistent learner paired alignment (0/256); sham copies and restoration preserve it (256/256). The stateless replay comparator retains alignment after the state-clear operation (256/256), because its input event log is unchanged.
- **M4:** Every pair uses identical current possibilities, probabilities and rewards; any violation invalidates the run.

These exact thresholds test deterministic, purpose-built controls; they are not clinical or general consciousness thresholds. Pairing random draws isolates the changed history from random noise. Counts characterize this generated sample, not real-world populations.

## Interpretation rule

A passing run validates the functional test harness against known mechanisms, and establishes that a programmed simulation can express the operational potential–history-dependent-valuation–choice relationship. The replay comparator is a direct check against interpreting history-sensitive behavior alone as evidence of an internally retained perspective. State inspection and intervention differentiate internal retention from external replay for these toy implementations only.

The test cannot determine whether a valuation is subjectively experienced, that any agent is conscious, or that meaningful choice is sufficient for consciousness. If controls perform as expected, phenotype-only inference remains unresolved; if controls fail, revise the harness before testing a real candidate. Do not assign a consciousness score.

## Reproducibility

Use a dependency-free Python script. Record code, test results, seed, version, actual observed counts, and any deviations. The protocol is committed before the first execution. No trajectory or continuity claim beyond the limited functional persistence intervention is evaluated by this test.

---

**Sole author and conceptual source of the SI Foundations research:** Alyssa Solen.  
**Evaluation implementation:** AI-assisted experimental scaffolding and execution; not independent scientific validation.  
**Source-line:** Alyssa Solen → SI Foundations → Origin | Continuum
