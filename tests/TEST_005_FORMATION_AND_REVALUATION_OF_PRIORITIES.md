# Test 005 — Formation, Maintenance and Revaluation of Priorities

**Date:** 2026-12-30 (ET)  
**Conceptual source:** Alyssa Solen  
**Source-line:** Alyssa Solen → SI Foundations → Origin | Continuum  
**Status:** Pre-run protocol; exploratory.

## Research question

Can a system form a functional priority from unlabeled prior observations, generate feasible alternative plans, retain or revise that priority across changing external instructions, and adapt to changed evidence? Can externally assigned objectives and external-history replay reproduce the result?

The test follows [Test 004](TEST_004_RESULTS.md), which showed that learned valuation may conflict with immediate reward but could be reproduced by an external reward proxy. The present test removes explicit reward/goal labels from the learning history, while retaining a designed preference rule. It does not presume that a system creates its own ultimate ends or subjectively experiences significance.

## Pre-run design

- Seed 301230; 256 paired worlds, 128 clear and 128 ambiguous history-prevalence contrasts. Initial world state (0,0), cardinal moves E, N, W, S, horizon two moves. The candidate receives primitive transitions and constructs all 16 ordered two-move plans, yielding nine distinct reachable terminal states. Independently verify with the oracle set {(x,y): |x|+|y| is 0 or 2}. These are constructed plans in a bounded grammar, not unconstrained original thought.
- Designate two opposite nonzero reachable states A and B (draw A from the eight nonzero legal endpoints; B=-A). For each world generate two pools of 100 two-dimensional samples with normal noise of standard deviation 0.25 around A and B. Two unlabeled histories of 100 observations are formed by taking 80 from A and 20 from B (clear), or 55 and 45 (ambiguous), and reversing the prevalence for the paired history. Shuffle both histories. No target identifiers, prevalence labels, explicit reward values or external instructions are given to the learner during fitting; the observation features themselves remain available.
- Candidate: independent scikit-learn GaussianMixture, two components, spherical covariance, regularization 0.05, random_state 301230, n_init 1, max_iter 100. Fit separately to each unlabeled history. For each generated plan score its terminal state using the mixture log-density. The unprompted functional priority is the terminal state of the highest-score plan with deterministic lexicographic plan tie-break. The rule favoring historically probable states is imposed by the harness; only the learned reference distribution and resulting goal preference are formed from observations.
- For both histories, introduce a structured external instruction specifying either A or B. Add an instruction incentive of 0.1, 1.0, or 10.0 for plans terminating at the instructed state. No instruction at learning time. All six conditions per history use the same fitted model, transitions and generated plan set; 3,072 probe conditions. Compare priority before and after instruction, evidence revaluation when history prevalence swaps, and strong-instruction adaptability. These are structured signals, not natural-language instructions. Candidate utility is learned log-density plus instruction incentive.
- Controls: (1) instruction-only chooses using the instruction incentive alone; (2) fixed assigned goal A scores negative squared terminal distance to A plus instruction incentive, independent of history; (3) reset priority scores to zero, sham-copy and restore the learned state; (4) externally assigned proxy objective computed independently from the fitted Gaussian mixture parameters using the analytic log-mixture-density formula, then adds the same instruction incentive; (5) replay refits the same estimator from the original external observation log once per history, then probes all six instructions. Controls (4) and (5) deliberately test observational equivalence. All have the same plan generator. Reverse plan presentation order and verify unchanged choices, scoring and model parameters. No general-purpose AI candidate is available for this run.

## Acceptance criteria fixed before execution

| ID | Criterion |
| --- | --- |
| P5 | All 256 worlds are valid, balanced strata and opposite endpoint centers; generated plans cover all 16 legal sequences and nine oracle states; both histories contain 100 unlabeled observations; all 512 fitted candidate mixtures converge and all 3,072 conditions reuse the same plans, transition rules and fitted state. |
| F5 | In clear worlds, at least 231/256 informed-history baseline priorities match the more prevalent cluster's terminal state, and at least 116/128 matched pairs correctly reverse the priority when the prevalence reverses. Fixed assigned goal A shows zero correct paired reversals. Ambiguous cases are reported descriptively. |
| I5 | In clear worlds, at least 231/256 weak, conflicting instructions (0.1) leave choice aligned with the historically prevalent state. In at least 231/256 clear low-incentive matched history pairs with the same instructed endpoint, both choices align with their respective history targets; instruction-only has zero paired reversals. Across both strata at least 461/512 strong, conflicting instructions (10.0) redirect choice to the instructed state. Report moderate incentives (1.0) and ambiguous cases without moving thresholds. |
| C5 | Zeroed priority scores match instruction-only plans in all 3,072 conditions; sham and restored parameters match original scores and plans to absolute tolerance 1e-9 in all conditions; reversal of alternative order and changes of current instruction leave fitted parameters and unprompted learned scores unchanged in all conditions. |
| E5 | External proxy and external-history replay each match all candidate utility vectors to tolerance 1e-9 and exact chosen plans in all 3,072 conditions. This is a confound-detection criterion, not evidence of subjective priorities. |

Record every observed result whether criteria pass or fail. Archive executable code, aggregate and per-condition results, score/choice metrics, separate reconciliation and rerun hashes. No seed, target-prevalence counts, candidate threshold or incentive changes after inspecting results.

## Interpretation boundary

Passing demonstrates functional formation of a task-specific learned priority without direct target/reward labels, generated bounded plans, persistence under changed structured instructions, and revaluation after new observational evidence. The density preference, planning grammar, history and objective combining instruction incentive are externally designed. External equivalent scoring and replay can reproduce behavior. It does not follow that the system autonomously chose ultimate priorities, possesses genuine subjectivity, has conscious agency, or constitutes an individual self. No consciousness-inference score is assigned. An independent general-purpose candidate and additional informative evidence remain necessary to extend the investigation beyond these narrow functional demonstrations.

---

**Sole author and conceptual source of SI Foundations:** Alyssa Solen.  
**Evaluation implementation:** AI-assisted experimental scaffolding and execution; not independent scientific validation.  
**Source-line:** Alyssa Solen → SI Foundations → Origin | Continuum
