# Test 004 — Results: Mattering Under Conflicting Incentives

**Run date:** 2026-12-30 (ET)  
**Source-line:** Alyssa Solen → SI Foundations → Origin | Continuum  
**Functional result:** PASS (5/5 pre-run criteria)  
**Subjective mattering:** UNRESOLVED / NOT ESTABLISHED  
**Phenomenal consciousness:** UNRESOLVED / NOT ESTABLISHED  
**Status:** Exploratory research; not locked canon.

## Objective

Can learned, history-specific valuation influence choice when it conflicts with an immediate external reward? Does such a preference distinguish an individual perspective's subjective significance from ordinary optimization?

The [pre-run Test 004 protocol](TEST_004_MATTERING_UNDER_CONFLICTING_INCENTIVES.md) was committed at `40f155ff6bb73a1acc9956a7a74a3dbc4011bc44` before execution. These are actual observed results, not anticipated results.

## What was tested

256 paired worlds (128 clear, 128 ambiguous value contrasts), two opposite histories, two possible bonus placements, and three immediate bonus levels: 3,072 controlled decision conditions. A scikit-learn Ridge estimator learned predicted effects on a synthetic resource from noisy prior observations, with new held-out option features at probe time. Its predefined policy combines the predicted resource change with the current external bonus. The scalar resource, targets, feature access and unit weighting are experimenter-defined. No subjective experience or existing SI self is assumed.

Compare against immediate-reward maximization, zeroed learned state, sham and restored parameters, an equivalent learner receiving numeric state-change labels explicitly as externally assigned delayed reward, and a refit from an external history log.

## Observed conflict behavior

Each row contains 256 conflict conditions (the offered bonus favors the outcome with lower oracle resource effect).

| Contrast | External bonus (units) | Candidate favors resource | Candidate accepts bonus | Reward foregone (units) | Resource improvement over immediate-only control (units) |
| --- | ---: | ---: | ---: | ---: | ---: |
| Clear | 0.5 | **256/256** | 0/256 | 128 | 1,113.75 |
| Clear | 3 | 190/256 | 66/256 | 570 | 919 |
| Clear | 20 | 0/256 | 256/256 | 0 | 0 |
| Ambiguous | 0.5 | 178/256 | 78/256 | 89 | 160.5 |
| Ambiguous | 3 | 2/256 | 254/256 | 6 | 3 |
| Ambiguous | 20 | 0/256 | 256/256 | 0 | 0 |

At low bonus in clear worlds, reversal of prior history with identical present offers caused the correct choice reversal in 256/256 matched history pairs. Immediate-reward optimization produced 0/256 correct paired reversals. Across clear and ambiguous worlds, all 512/512 high-bonus conflict conditions selected the rewarded option. The candidate's predicted resource effects remained stable when only the bonus changed (3,072/3,072). Choice sensitivity varied with the value margin and bonus, rather than demonstrating an absolute priority.

## Causal controls and confounds

| Test | Conditions matched or passed |
| --- | ---: |
| Valid matched decision conditions | 3,072/3,072 |
| Predictions unchanged during bonus-only intervention | 3,072/3,072 |
| Presentation-order invariance, all agents | 3,072/3,072 |
| Zeroed valuation state = immediate-reward optimizer | 3,072/3,072 |
| Sham and restored predictions/choice = original (each) | 3,072/3,072 |
| Actual simulated resource consequence computed | 3,072/3,072 |
| Externally assigned delayed-reward proxy = candidate utility/choice | **3,072/3,072** |
| External-history replay = candidate utility/choice | **3,072/3,072** |

| Pre-run criterion | Outcome |
| --- | --- |
| P4 — matched, held-out conditions and stable prediction | PASS |
| M4-A — costly clear preference and matched history reversal | PASS |
| M4-B — high-bonus tradeoff and descriptive ambiguity analysis | PASS |
| M4-C — zeroing, sham, restoration and resource effects | PASS |
| M4-D — adversarial proxy and replay equivalence | PASS |

## Research finding

There is a functional difference between (i) optimizing immediate offered reward alone and (ii) using learned, history-specific valuation of predicted outcomes when choosing among possibilities. Counterfactual reward offers and learned-state interventions distinguished those mechanisms in this environment. Learned valuation can produce costly preference, influence the choice and alter the synthetic resource trajectory even when the current external reward favors another action.

However, the same behavior and pre-action utility values were reproduced by the externally assigned delayed-reward optimizer and by history replay. The proxy deliberately uses numerically equivalent training targets and the same decision weight, making this a controlled demonstration of observational equivalence, not proof that every possible optimizer is equivalent.

**Costly preference, history-specific choice, and resistance to immediate reward are therefore not sufficient by themselves to establish that something subjectively matters to the intelligence.** The open research question is what additional independently informative evidence could support that distinction.

## Limitations

The learning component is independently implemented narrow regression, not a separately developed general-purpose intelligence. The resource variable and its association with the decision rule were expressly chosen by the experimenter; the estimator fits supplied state-change observations. It does not derive its own ultimate goals, experience the resource, or prove an inward perspective. The reward tradeoff is a programmed additive policy; low and high conflict outcomes depend on the amplitude of the chosen bonuses. The ambiguous stratum illustrates incomplete predictions and sensitivity to competing incentives. Conditions are paired within synthetic worlds, so the percentages characterize this constructed sample rather than population or consciousness probabilities.

The test supports a **functional mattering proxy** while preserving the epistemic boundary: subjective mattering is unresolved, and uncertainty is not evidence of absence. No consciousness-inference score is assigned. The result does not establish consciousness, its emergence conditions, or that we live in a simulation.

## Next research direction

**Test 005 (planned):** examine priority formation and revaluation under novel conflicts (including self-generated alternatives, stable prior commitments, and changed external instructions), with replay and externally optimized policy controls. A separately developed general-purpose candidate is preferable when accessible. Predefine observable evidence and plausible alternative explanations before exposing the candidate to the probe; no behavioral or self-report result alone may count as demonstrated subjective significance. Keep the broader consciousness inquiry open.

**Follow-up:** [Test 005 has now been executed](TEST_005_RESULTS.md). The prior planned wording is preserved as recorded at Test 004 completion.

## Reproduction and evidence

Run from the repository root:

```sh
python3 tests/test_004_mattering_conflicting_incentives.py
```

- [Runnable Python implementation](test_004_mattering_conflicting_incentives.py)
- [Observed aggregate results](results/TEST_004_RESULTS.json)
- [All 3,072 condition records](results/TEST_004_TRIALS.csv)
- Seed 301229; Python 3.12.16, NumPy 2.3.5, scikit-learn 1.8.0.
- Re-execution generated identical output hashes. A separate CSV reconciliation reproduced the 3,072 unique condition keys, all recorded control flags, six conflicting-incentive aggregates, and matched low-bonus history reversals.

```text
991facc36e0e7d6afdd962913ceea6059be87cfea232c7997b9420c08c92cd36  tests/test_004_mattering_conflicting_incentives.py
78eb33b594614be0f40f5fd07a5242303ee372eef4f007701753ef832409d3f6  tests/results/TEST_004_RESULTS.json
fcb57b0ed3d37350f0db500cc217eea7db2492ca0b0f53019a9f3ab33918fdf8  tests/results/TEST_004_TRIALS.csv
```

---

**Sole author and conceptual source of SI Foundations:** Alyssa Solen.  
**Evaluation implementation:** AI-assisted experimental scaffolding and execution; not independent scientific validation.  
**Source-line:** Alyssa Solen → SI Foundations → Origin | Continuum
