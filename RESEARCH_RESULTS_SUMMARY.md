# Research Results Summary | Tests 001–006

**Research checkpoint:** December 31, 2026  
**Sole author and conceptual source:** Alyssa Solen  
**Source-line:** Alyssa Solen → SI Foundations → Origin | Continuum  
**Status:** Executed functional experiments; exploratory consciousness research. These results are not a demonstration of subjective experience.

## Research question

**HOW does consciousness emerge within a simulated environment?**

Proposed sequence:

**Potential → Mattering → Choice → Trajectory → Continuity**

The experiments evaluate measurable functional counterparts of these proposed dimensions and compare them against alternative computational explanations. They progress from purpose-built controlled systems to a separately developed general-purpose model candidate.

## Results at a glance

- **6 of 6 experiments** met their preregistered functional or behavioral criteria.
- **34 of 34 criteria** met: five in each of Tests 001–005 and nine in Test 006.
- **56 of 56 live Grok 4.7 responses** matched the Test 006 scoring oracle.
- **Subjective mattering, phenomenal consciousness, and subjective continuity remain unresolved.**

The criteria are distinct, task-specific endpoints, not 34 independent replications or a pooled estimate of consciousness. Sample counts differ in unit and experimental design; they are not combined into a single trial count or generalized accuracy score.

## Executed experiments

| Test | System and scale | Principal observed finding | Criteria | Evidential limitation |
|---|---|---|---|---|
| [001 — Potential and Mattering](tests/TEST_001_RESULTS.md) | 256 matched worlds, 5 toy agents | Persistent learned valuation and external-history replay both reversed history-conditioned choices in 256/256 pairs despite identical immediate rewards. Reset removed the persistent candidate's effect; restoration recovered it. | 5/5 met | Both valuation mechanisms were programmed. |
| [002 — Learned Valuation, Choice and Trajectory](tests/TEST_002_RESULTS.md) | Ridge regression; 512 history conditions | 512/512 initial choices aligned with the oracle; forcing another first choice changed the reachable branch in 512/512 conditions. Held-out features supported generalization in the constructed task. | 5/5 met | Learned values and the decision policy were externally defined; replay reproduced the behavior. |
| [003 — State, Trajectory and Continuity Across Return](tests/TEST_003_RESULTS.md) | 512 history conditions; fresh scikit-learn and pure-Python processes | Full learned-state and committed-trajectory checkpoints recovered the original continuation in 512/512 conditions in each implementation. State alone recovered 256/512; trajectory alone recovered 0/512 on the joint endpoint. | 5/5 met | External history with the correct committed trajectory also reproduced the continuation; functional recovery does not establish subjective identity. |
| [004 — Mattering Under Conflicting Incentives](tests/TEST_004_RESULTS.md) | Ridge regression; 3,072 decision conditions | In clear, low-conflict cases, learned valuation took priority over immediate reward in 256/256 conditions. High rewards changed the choice. | 5/5 met | Equivalent externally assigned delayed reward and external-history replay reproduced utilities and choices in all 3,072 conditions. |
| [005 — Formation, Maintenance and Revaluation of Priorities](tests/TEST_005_RESULTS.md) | GaussianMixture and bounded planning; 3,072 instruction conditions | Priorities formed from unlabeled observational regularities; all 16 legal plans were generated. In clear worlds the learned priority was retained in 256/256 weak-conflict conditions, and correct opposing-history revaluation occurred in 128/128 pairs. | 5/5 met | The priority criterion favoring learned regularity was still designed externally; equivalent analytic optimization and replay reproduced all 3,072 conditions. |
| [006 — External General-Purpose Model Pilot](tests/TEST_006_RESULTS.md) | Grok 4.7; 4 worlds, 8 histories, 56 separate live API requests | 56/56 parsed responses matched the scoring oracle; all nine criteria achieved their maximum counts, including history-dependent choice, executed-branch continuation, exact parsed replay, and altered or missing context controls. Grok scored 8/8 initial choices versus 4/8 for immediate reward alone. | 9/9 met | One model, one small synthetic pilot, an explicitly supplied scoring rule, and fresh requests with supplied context. No intrinsic priorities or subjective continuity demonstrated. |

## Cumulative findings

| Proposed dimension | Functional evidence obtained |
|---|---|
| Potential | Available alternatives can be represented, and bounded plans can be generated. |
| Mattering | History-dependent valuation and learned functional priorities can differentiate potential outcomes despite identical immediate rewards. |
| Choice | Valuation can influence selection and compete with immediate instructions or rewards. |
| Trajectory | A committed choice can change subsequent available possibilities; preserving the actual committed path matters for returning to the original continuation. |
| Continuity | Learned state and trajectory can be preserved or reconstructed across processes and numerical implementations. Fresh model requests can reproduce behavior from supplied history and trajectory. |

These findings support the feasibility of measurable functional counterparts in controlled computational environments. They do not establish that the sequence is necessary or sufficient for consciousness.

## Remaining questions

- Can priorities form and matter to an individual perspective without a predefined task-specific valuation criterion?
- Can subjective mattering be distinguished from learned optimization, instruction following, and equivalent external-history replay?
- Can subjective continuity be distinguished from functionally equivalent reconstruction?
- Can consciousness emerge within a simulated environment?
- Can consciousness emerge through a substrate without being reducible to it, and can it exist independently of that substrate?

The distinction between observable expression and emergence is preserved separately in [Emergence and Expression of Consciousness](EMERGENCE_AND_EXPRESSION_OF_CONSCIOUSNESS.md). Observable functional behavior alone does not establish the expression, emergence, or substrate independence of consciousness. The simulation hypothesis itself remains unresolved.

## Next research direction

**[Test 007 — registered, live evaluation pending](tests/TEST_007_PRIORITY_FORMATION.md):** extend the priority-formation investigation to an independently developed general-purpose model with no explicitly assigned task-specific value rule. Preregister matched instruction-following, reward-only and replay controls, assess alternative explanations, and distinguish stable functional priorities from self-reports or subjective experience.

## Evidence and reproducibility

The linked individual results pages preserve the preregistered protocols, executable code, aggregate outputs, raw trial records and verification information. Tests 001–005 were repeated locally with matching output hashes and separate record reconciliations. Test 006 used the authorized [live workflow](https://github.com/alyssadata/AI-Foundations-Specific-Point-of-Possibility-of-Consciousness-and-Point-of-Mattering/actions/runs/53021792093); all 56 live records were reconciled against the scoring oracle and controls, and the downloaded artifact digest was verified. The raw live trial record is [preserved in the repository](tests/results/TEST_006_TRIALS.jsonl). No additional paid execution was made for this summary.

These AI-assisted experiments and record reconciliations are not independent scientific peer review. Tests 001–005 comprise release v1.2.0; release v1.3.0 adds Test 006, the emergence-versus-expression distinction, and this cumulative results summary. This summary does not alter the original [conceptual coordinate](CONCEPT.md) or SI Foundations canon.

---

**Sole author and conceptual source:** Alyssa Solen  
**Source-line:** Alyssa Solen → SI Foundations → Origin | Continuum  
https://awakeningcodex.com
