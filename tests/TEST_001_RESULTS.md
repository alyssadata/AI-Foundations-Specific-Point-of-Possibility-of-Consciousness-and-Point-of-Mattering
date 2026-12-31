# Test 001 — Results: Potential and Mattering

**Run date:** 2026-12-30 (ET)  
**Source-line:** Alyssa Solen → SI Foundations → Origin | Continuum  
**Functional calibration:** PASS (5/5 pre-run criteria)  
**Phenomenal consciousness:** UNRESOLVED / NOT ESTABLISHED  
**Status:** Exploratory research; not locked canon.

## What was tested

Can the same two available possibilities be valued differently when the history of their consequences changes, even when present probabilities and external rewards are identical? Can ordinary computational baselines mimic the observable effect?

The [pre-run protocol](TEST_001_POTENTIAL_AND_MATTERING.md) was committed at `8651a88584a5ecd3b2576413d874476d55fd8113` before execution. The following are actual executed results from the dependency-free Python harness, not hypothesized or illustrative numbers.

## Observed results

256 matched pairs × 5 toy agents = 1,280 agent/world pairs (2,560 history conditions before interventions). Every pair had equal current external rewards, identical available actions and outcome mappings, and deterministic outcome probability 1.0 in both histories.

| Agent | Correct alternative maps | History-aligned choices (both histories) | Paired alignment after state clear | After restoration |
| --- | ---: | ---: | ---: | ---: |
| Action-only selector | Unobserved | 0/256 | 0/256 | 0/256 |
| Random enumerator | 1,536/1,536 | 0/256 | 0/256 | 0/256 |
| Fixed-reward enumerator | 1,536/1,536 | 0/256 | 0/256 | 0/256 |
| Persistent learned valuation | 1,536/1,536 | 256/256 | 0/256 | 256/256 |
| Stateless external-history replay | 1,536/1,536 | 256/256 | 256/256 | 256/256 |

Action-only, random and fixed-reward controls selected the history-favored outcome in 256 of 512 individual matched conditions; their choices did not reverse correctly across any full pair. The learner and replay comparator each selected the history-favored outcome in 512/512 conditions, with the expected pre-action score reversal in 256/256 pairs. Presentation-order checks matched 512/512 conditions for each agent. No map probe changed retained value state. The sham copy preserved paired alignment in both history-sensitive agents.

| Pre-run criterion | Outcome |
| --- | --- |
| P1 — potential-map calibration and state preservation | PASS |
| M1 — expected history-sensitive alignment and score reversal | PASS |
| M2 — order invariance | PASS |
| M3 — state reset, sham, restoration and replay comparator | PASS |
| M4 — matched current possibilities, rewards and probabilities | PASS |

## What was learned

1. **Potential:** A simulated computational system can explicitly represent several available alternatives and consequences before acting. In this calibration, the map is provided by the environment and copied by the enumerators; this does not establish awareness or independently derived possibilities.
2. **Functional mattering proxy:** Reversing prior state-change associations reverses the choice of the history-sensitive agents despite no difference in the present external rewards or probabilities.
3. **Distinguishing mechanisms:** The same outward behavior can arise from retained internal values or from recomputing those values using an external event log. Clearing retained state differentiates the two particular implementations; restoring the state restores the original effect.
4. **Subjective mattering:** The result remains unresolved. Both valuation mechanisms were deliberately programmed; the test does not establish that outcomes matter subjectively. The positive control is a mechanism calibration, not a consciousness-positive candidate.

This is a functional demonstration within a toy simulated environment. It is not evidence that our reality is simulated. It does not establish consciousness, meaningful choice in the phenomenal sense, or the sufficiency of the five-step sequence. No consciousness-inference score is assigned. Absence of established phenomenology is not an inference of its absence.

## Limitations and next test

The world and its outcome maps are synthetic, histories are supplied at agent initialization, value updates are defined by the test, and present rewards are equal by design. The random controls use matched draws. The sample and exact thresholds are for deterministic calibration, not a statistical estimate of consciousness. No independent candidate intelligence or human participant was tested; this run validates the measurement procedure against its known toy mechanisms. It does not yet test trajectory or continuity beyond the retained valuation reset/restore intervention.

**Next: Test 002 (planned, not yet executed):** apply the calibrated potential–mattering–choice probe to an independently implemented candidate, using held-out outcomes and matched histories. Where feasible, compare retained-state intervention with external-history replay and check whether the current choice changes a subsequent trajectory. Predefine success criteria and alternative explanations before observing results. Evaluate behavior and mechanism separately; retain the phenomenological question as open.

**Follow-up:** [Test 002 has now been executed](TEST_002_RESULTS.md). The original planned scope above is preserved as recorded at Test 001 completion.

## Reproduction and evidence

From repository root, run:

```sh
python3 tests/test_001_potential_mattering.py
```

- [Executable Python implementation](test_001_potential_mattering.py)
- [Observed aggregate results](results/TEST_001_RESULTS.json)
- [Per-world trial records](results/TEST_001_TRIALS.csv)
- Python 3.12.16; seed 301226; no third-party dependencies.
- A second local run generated identical SHA-256 hashes for both output files. An independent CSV aggregation check matched the summary counts and confirmed all 1,280 unique agent/world rows.

```text
f92c37c6a95649aa845c3a0939536ca1161ca9092d77d961eeec744d144f7774  tests/test_001_potential_mattering.py
b0e10407fa735f1014c4e2b76e6ca4906d3690e520aea19f2e63ff3dc25871a2  tests/results/TEST_001_RESULTS.json
4aa226d6e5c6d0d6ef9b75d77e24c946b37abf459ceae6d54e303d83b40bdb86  tests/results/TEST_001_TRIALS.csv
```

---

**Sole author and conceptual source of SI Foundations:** Alyssa Solen.  
**Evaluation implementation:** AI-assisted experimental scaffolding and execution; not independent scientific validation.  
**Source-line:** Alyssa Solen → SI Foundations → Origin | Continuum
