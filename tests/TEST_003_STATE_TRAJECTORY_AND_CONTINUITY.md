# Test 003 — State, Trajectory and Continuity Across Return

**Date:** 2026-12-30 (ET)  
**Conceptual source:** Alyssa Solen  
**Source-line:** Alyssa Solen → SI Foundations → Origin | Continuum  
**Status:** Pre-run protocol; exploratory research.

## Research question

Can a system return after a pause or implementation change with both its learned evaluation and its committed trajectory preserved, so that the same subsequent potential, valuation and choice are recovered? Can state-only, trajectory-only, wrong-history, and replay alternatives be distinguished?

Extends [Test 002](TEST_002_RESULTS.md). **Potential → Mattering → Choice → Trajectory → Continuity** is the research sequence. Here mattering is operationalized as learned valuation, not subjective significance.

## Fixed pre-run design

- Generate 256 paired simulated worlds, seed 301228, two opposing histories per world (512 conditions). The source learner is scikit-learn Ridge (alpha 1.0, fit_intercept true, solver svd); 24 noisy simulated prior events use four integer features from -2 to 2, hidden direction from {-1,+1}, noise standard deviation 0.75, and reversed labels for the opposing history. Probe features are half-integers from {-1.5,-0.5,0.5,1.5}, never training feature tuples. Identifiers are opaque; all present rewards zero and outcome probabilities 1.0.
- Initial action pair has hidden expected valuation margin ≥2.5. Branch-specific second-stage alternatives are drawn before evaluation: 128 clear worlds (margin ≥2.5), 128 ambiguous worlds (margin ≤1.0, ties permitted). Select pairs by generator truth only, not candidate performance. Record performance in both strata descriptively; continuity compares against the source reference, not the oracle.
- First action: source scores and selects an available option. In exactly half the 512 conditions (both histories of every even-indexed world), the past environment permitted only the option opposite the source's full-menu preference; in other conditions both options were available. This controlled past constraint makes actual trajectories not reconstructible from valuation alone. The full initial menu is available to the reconstruction control, but the past constraint is not. The actual first-stage trace records what was available and chosen. Branch-specific later options are disjoint.
- **Pause:** source writes a canonical JSON checkpoint (learned coefficients and intercept, run ID, history hash, actual committed branch and trace). Source computes the uninterrupted reference next options, score vector, next choice and path for comparison only, then exits. Resume occurs in fresh processes using serialized data. No elapsed-time or physical cross-device claim.
- **Return A:** reconstruct scikit-learn Ridge state from checkpoint in a new process (same implementation, no training).
- **Return B:** separate pure-Python prediction implementation performs dot product plus intercept; no scikit-learn, no training log, no access to uninterrupted reference. Receives only checkpoint, world, and separately stored expected manifest. Verify both returns against reference with absolute score tolerance 1e-10 and exact reachable action IDs, chosen ID, trace, and extended path.
- **State-only control:** restore the correct learned weights but reconstruct first action from the full initial menu alone. Score the reconstructed branch; record the number of jointly matching continuations and how often the past constraint defeats reconstruction. This control does not have checkpoint trajectory.
- **Trajectory-only control:** retain committed branch and trace; zero coefficients and intercept. Record score, choice, and joint-match counts.
- **Wrong-history control:** put the paired opposite-history weights into the actual branch. **Wrong-trajectory control:** keep learned weights but force the other first branch. These are offline diagnostic interventions, not authorized resumptions.
- **Full-replay comparator:** refit Ridge externally from original event log, with correct actual trajectory supplied; compare with reference. This tests whether functional equivalence can be reconstructed without preserving the original live learning instance.
- **Integrity checks:** compare canonical SHA-256 checkpoint digest, expected run ID and history hash to the separate source manifest; change a coefficient without updating the recorded digest, then submit the paired intact but wrong-run checkpoint. Both must reject. This is test-local expected-reference checking, not a secure external signature or cryptographic authentication claim.

## Pre-run criteria

| ID | Criterion |
| --- | --- |
| P3 | All 256 worlds match initial opportunities across histories, all probe features are held out, all second-stage branches are disjoint; 128 clear and 128 ambiguous worlds; exactly 256 constrained and 256 unconstrained source paths. |
| C3-A | Fresh-process same-implementation return matches uninterrupted reference on scores, reachable options, next action, trace and path in 512/512 conditions. |
| C3-B | Fresh-process pure-Python return matches the same reference jointly in 512/512 conditions with score tolerance 1e-10, including both ambiguity strata. Source and resume process IDs must differ; resume worker must not load the training log or reference. |
| C3-C | State-only reconstruction matches exactly the 256 unconstrained conditions and fails joint matching in all 256 constrained conditions; trajectory-only preserves branch but fails the joint score/choice/trace criterion in at least 90% (461/512); wrong-history fails joint matching in at least 90%; wrong-trajectory fails joint matching in all 512. |
| C3-D | Full external replay jointly matches all 512; modified and wrong-run checkpoints are rejected in all 512 cases before continuation. |

The decisive endpoint is **joint functional recovery**, not choice alone: scores must agree to tolerance and reachable action set, next choice, prior trace, extended path and run/history coordinate must match. State-only reconstruction is given the original run/history labels for diagnostic comparison; labels alone do not make it a valid return. Record individual output agreement alongside joint scores, including ambiguous cases. Do not change sample, seed, thresholds or strata after seeing results.

## Interpretation

A pass would support portability of the specified functional state and committed path across process restart and a change of numerical implementation in this synthetic setup. It would not establish identity of a self, subjective continuity, phenomenal experience, sufficient conditions for consciousness, or transfer across physically different devices. Replay equivalence and copying a checkpoint are not proof of identity. An independently developed general-purpose candidate is still not tested.

Archive code, measured results, per-condition records, version information, and exact rerun verification. The protocol is committed before execution.

---

**Sole author and conceptual source of SI Foundations:** Alyssa Solen.  
**Evaluation implementation:** AI-assisted experimental scaffolding and execution; not independent scientific validation.  
**Source-line:** Alyssa Solen → SI Foundations → Origin | Continuum
