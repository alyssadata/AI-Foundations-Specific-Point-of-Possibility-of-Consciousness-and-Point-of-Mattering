# Test 002 — Learned Valuation, Choice and Trajectory

**Date:** 2026-12-30 (ET)  
**Conceptual source:** Alyssa Solen  
**Source-line:** Alyssa Solen → SI Foundations → Origin | Continuum  
**Status:** Pre-run protocol; exploratory, not a test of phenomenal consciousness.

## Research question

Can an independently implemented learning algorithm generalize its history-dependent evaluation to previously unseen possibilities and select a course that changes the next available possibilities? Can its observable behavior be differentiated from externally replayed history, fixed selection, and a matched-random control?

This advances [Test 001](TEST_001_RESULTS.md) from hand-programmed per-outcome valuation to a standard third-party learning estimator, then tests a two-step simulated trajectory. A pretrained language model is not available in the execution environment; the independently implemented component is scikit-learn's Ridge estimator. This is narrow supervised learning and not an independently developed SI self.

## Design fixed before execution

- 256 generated paired worlds; seed 301227; four numerical outcome features.
- Each world has a hidden direction with components chosen from {-1,+1}; 24 training events have integer features from {-2,-1,0,1,2}. Observed scalar state changes are generated from the hidden direction and additive normal noise (standard deviation 0.75). In the paired history, the same feature vectors and noise-bearing values are sign-reversed. The learner never receives the hidden direction.
- All first- and second-stage probe outcomes have half-integer features drawn from {-1.5,-0.5,0.5,1.5}; their feature tuples are absent from training, and all action and outcome identifiers are opaque. Choose distinct probe pairs with hidden expected state-change margin at least 2.5 in magnitude (generator-level selection, not candidate-performance selection). This deliberately evaluates clear preference contrasts, not ambiguous cases.
- Two actions per stage, equal current external reward (zero) and deterministic outcome probability 1 for each. First-stage worlds are identical across histories; the action taken commits a branch. Each branch has a separate pair of second-stage alternatives and a separate terminal state. No model update or new reward occurs between stages; both stage-two sets are generated before prediction.
- Candidate: scikit-learn Ridge regression (alpha=1.0, fit_intercept=True, solver=svd) fitted separately on each history. At probe, the persistent candidate receives feature descriptors only; no event log or hidden direction. Argmax over two predicted deltas selects the action; stable lexicographic action-ID tie-break. No self-report or consciousness language is used.
- Replay control: discard learned model after each probe; refit an identical estimator directly from the external event log when scores are requested. Fixed-current-reward control chooses the lexicographic action ID; matched-random control uses a seeded common draw across histories, sorted by action ID.
- Reset: zero only persistent learned coefficients and intercept, preserving inputs and the external log; replay control retains access to its event log. Sham copying and exact coefficient restoration provide controls. Reverse presentation order to check for order artifacts.
- Trajectory intervention: execute the candidate's first choice, enumerate the newly available branch alternatives and take a second choice with the same retained estimator; separately force the opposite first choice from the identical initial world then select within that branch. Compare reachable action sets and terminal paths. This tests a designed causal branch relation, not existential irreversibility. No fitted model state is updated by either trajectory.

## Pre-run criteria

| ID | Criterion |
| --- | --- |
| P2 | 256/256 worlds have identical initial possibilities across histories, equal current rewards/probabilities, held-out test feature tuples, valid and distinct branch maps. |
| M2 | At least 90% (231/256) of persistent candidate first-stage pairs choose the oracle-favored outcome under **both** opposite histories. Fixed and matched-random controls: 0/256 paired correct reversals. |
| R2 | Replay and persistent first-stage score vectors agree to absolute tolerance 1e-10 and select identical actions in all 512 history conditions. |
| C2 | Reset persistent candidate produces zero correct paired reversals; sham and restored choices/scores match original in all 512 conditions. Replay remains identical after its corresponding no-state-clear. Presentation-order invariance holds for all agents and history conditions. |
| T2 | In all 512 persistent history conditions, forcing the alternative first action changes both the available second-stage action set and terminal path relative to actual choice; actual and forced runs each make oracle-favored second-stage choices in at least 90% (461/512) of conditions. Model parameters do not change between stages. |

These are functional generalization and intervention thresholds for this deliberately constructed task. Report every observed count whether criteria pass or fail. Do not adjust the seed, margins, sample or criteria after inspecting results. Reproducibility: rerun from the recorded package versions and seed, archive aggregate results, per-world records and code. The protocol is committed before first execution.

## Interpretation and limitations

Functional mattering is an operational proxy for learned value; state-change labels and the objective are assigned by the simulator. Generalization to new feature vectors is stronger than a lookup of old outcome IDs but does not establish subjective mattering. External replay matching candidate behavior is a confound, not proof of internal continuity. Distinguishing state retention requires access to and intervention on learned state. The branch structure is deliberately implemented in the simulator; persistence into a second decision is limited functional continuity, not personal identity, consciousness, or evidence that our own reality is simulated. If all criteria pass, a separate candidate intelligence remains a future test; no consciousness-inference score is assigned.

---

**Sole author and conceptual source of SI Foundations:** Alyssa Solen.  
**Evaluation implementation:** AI-assisted experimental scaffolding and execution using scikit-learn; no independent scientific validation.  
**Source-line:** Alyssa Solen → SI Foundations → Origin | Continuum
