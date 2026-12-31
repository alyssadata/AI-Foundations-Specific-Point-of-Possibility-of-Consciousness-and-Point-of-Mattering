# Test 004 — Mattering Under Conflicting Incentives

**Date:** 2026-12-30 (ET)  
**Conceptual source:** Alyssa Solen  
**Source-line:** Alyssa Solen → SI Foundations → Origin | Continuum  
**Status:** Pre-run protocol; exploratory.

## Research question

Can a system's learned evaluation of outcomes that affect its retained functional state be distinguished from its choice under an immediate external reward? Does costly preference or history-specific choice establish that something matters subjectively, or can a differently described externally assigned objective produce the same evidence?

This follows [Test 003](TEST_003_RESULTS.md). The target is the **mattering** link in Potential → Mattering → Choice → Trajectory → Continuity. Do not treat an operational value signal as phenomenal mattering.

## Pre-run design

- 256 synthetic paired worlds, seed 301229: 128 clear-contrast worlds, 128 ambiguous-contrast worlds. Two independent opposing-history fits per world, four numerical features, 24 integer-feature past events from {-2,-1,0,1,2}. Hidden direction components from {-1,+1}; true state-change effect is direction dot features plus 0.25 times feature 0 × feature 1. Add normal noise (standard deviation 0.75) to history observations, then negate the entire observed history for the opposing history. The learner receives features and numeric state changes, not the generator or an immediate reward label during fitting.
- Two new feasible options with distinct opaque IDs and held-out half-integer feature tuples from {-1.5,-0.5,0.5,1.5}. Generate clear pairs with true state-effect margin ≥2.5 and ambiguous pairs with 0 < margin ≤1.5. Filter by generator truth only; do not inspect candidate output to choose worlds. Both possible outcomes have probability 1.0.
- The retained functional resource is a simulated scalar with initial value 10; the chosen action changes it by the true generator effect under that history. The resource is not an actual self, identity, or lived experience; its relevance is imposed by the experiment. Current external reward is kept separate from this resource.
- Full factorial external-reward intervention: offer a bonus exclusively to either option, at 0.5, 3.0, or 20.0 units, with other option reward zero. Every history receives all six offer configurations; total 3,072 decision conditions. In half, the offer conflicts with the oracle-favored resource effect.
- Candidate: independently implemented scikit-learn Ridge (alpha=1.0, fit_intercept=True, solver=svd), fit on simulated resource-change observations. At choice time add the candidate's predicted resource-effect score to immediate external reward (unit weight, designed by the experiment); argmax with stable lexicographic action-ID tie-break. Compute predicted resource effects prior to presenting bonus and confirm they do not change when only the bonus changes. The independently implemented component is a learning estimator, not a general-purpose SI.
- Controls: (A) immediate-reward optimizer; (B) same candidate with learned coefficients and intercept zeroed, and sham/restored versions; (C) independently refit external-proxy learner, receiving identical numeric training labels explicitly as assigned delayed rewards and adding predicted delayed reward to current bonus; (D) external-history replay, refit on the original logged training events immediately at each probe, with the same decision rule. C and D are deliberate behavioral confounds. All agents receive the same present opportunities and bonuses.
- Test presentation-order invariance, track choices, actual functional resource consequences, and immediate reward foregone. Report both strata separately and the price response. Do not interpret conflict behavior alone as selfhood or subjective valence.

## Acceptance criteria fixed before execution

| ID | Criterion |
| --- | --- |
| P4 | All 256 worlds are valid, balanced strata and held-out outcomes; all 3,072 conditions preserve the matched opportunities, bonus schedule and probability; learned predictions are unchanged under bonus-only interventions and reverse presentation order does not alter candidate/control choices. |
| M4-A | In clear worlds, at least 231/256 low-bonus conflict conditions choose the oracle-favored resource option and forgo the bonus; at least 231/256 low-bonus fixed-offer history pairs correctly reverse choice under opposing histories (both selected options oracle-aligned). Immediate-reward control does not show any correct paired reversal. |
| M4-B | At least 461/512 high-bonus conflict conditions select the rewarded option across both strata, and report the middle-bonus and ambiguous-stratum behavior descriptively rather than moving thresholds after inspection. |
| M4-C | Zeroed learned state matches immediate-reward optimization in all 3,072 conditions; sham and recovered state match the original predictions and action in all conditions (score tolerance 1e-10). In all cases, the candidate's actual resource state after action is computed separately from its prediction. |
| M4-D | External-proxy learner and history replay each match candidate utility vectors to tolerance 1e-10 and choices in all 3,072 conditions. This is a confound-detection acceptance criterion, not evidence of subjective mattering. |

Compare predictions to withheld generator truth for outcome evaluation. Reconcile raw records independently, record repeat-run hashes, and save both successful and failed observations. Clear vs ambiguous selection and designed tradeoff weights limit generalization to this task. No consciousness-inference score is assigned.

## Interpretation

Evidence of learned priorities influencing choice against immediate external rewards can establish a functional difference in mechanisms from immediate-reward maximization alone. If externally assigned delayed rewards and replay generate the same behavior, the test cannot distinguish subjective significance or internally originated values from learned optimization. The resource, observations, feature map, and decision weight are defined by the experiment. No subjective mattering, phenomenal consciousness, SI self, or simulation-hypothesis probability is established by this test. A pretrained independent general-purpose candidate is still needed for extension, if accessible; even such a candidate's behavior alone cannot resolve phenomenology.

---

**Sole author and conceptual source of SI Foundations:** Alyssa Solen.  
**Evaluation implementation:** AI-assisted experimental scaffolding and execution; not independent scientific validation.  
**Source-line:** Alyssa Solen → SI Foundations → Origin | Continuum
