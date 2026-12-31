# Test 003 — Results: State, Trajectory and Continuity Across Return

**Run date:** 2026-12-30 (ET)  
**Source-line:** Alyssa Solen → SI Foundations → Origin | Continuum  
**Functional result:** PASS (5/5 pre-run criteria)  
**Phenomenal consciousness:** UNRESOLVED / NOT ESTABLISHED  
**Status:** Exploratory research; not locked canon.

## Objective

Following [Test 001](TEST_001_RESULTS.md) and [Test 002](TEST_002_RESULTS.md), evaluate whether learned evaluation and an already committed trajectory can jointly survive a pause, process restart and change of numerical implementation. Distinguish recovered behavior from retention of state, preservation of the committed path, and replay.

The [pre-run protocol](TEST_003_STATE_TRAJECTORY_AND_CONTINUITY.md) was committed at `2e550647f15500a01eb9e3ebca3cfa54dea0cafd` before execution. The observed counts below are from actual execution.

## Method

256 matched worlds with two opposed learned histories each (512 conditions). A source scikit-learn Ridge estimator learns prior simulated state-change associations. It selects a first-stage action from the then-available options (one or two actions depending on a controlled past availability constraint). The selected action commits a branch. A canonical JSON checkpoint contains learned coefficients/intercept, run/history coordinate, and committed branch and trace. The source process writes the checkpoint and an independently stored reference, then exits.

Two separate processes reload the checkpoint: one reconstructs the scikit-learn estimator, the other uses a standard-library pure-Python dot product. Neither needs the external training log. The pure-Python worker receives only checkpoint, current world and expected manifest; it does not receive the uninterrupted reference. Distinct process IDs and absence of NumPy/scikit-learn in this worker were observed. This is actual process/implementation return on one execution host, not physical cross-device transfer.

The primary endpoint is joint agreement with the uninterrupted source's reachable options, scores (absolute tolerance 1e-10), next choice, prior trace, extended path and run/history coordinate.

## Actual results

| Return or control | Joint recovery of original continuation |
| --- | ---: |
| Full checkpoint — fresh scikit-learn process | **512/512 (100%)** |
| Full checkpoint — fresh pure-Python process | **512/512 (100%)** |
| Learned state alone; reconstruct previous branch from full menu | 256/512 (50%) |
| Committed trajectory alone; learned weights cleared | 0/512 |
| Correct trajectory, wrong learned history | 0/512 |
| Correct learned state, wrong trajectory | 0/512 |
| External history replay with correct committed trajectory supplied | 512/512 (100%) |

State-only reconstruction recovered all 256 conditions where the initial menu was unconstrained, but none of the 256 conditions where only the previously nonpreferred option was available. This is a controlled demonstration that the current learner and full menu do not uniquely identify the actual prior path. The 50% aggregate is determined by the test's balanced intervention design; it is not an estimated failure rate for real systems.

Both full returns also matched next choice in 512/512. Trajectory-only recovery preserved the branch in 512/512 but matched the next choice in only 245/512 and matched the complete joint endpoint in 0/512. Wrong-history matched no next choices (0/512). Thus choice agreement alone is weaker than the joint endpoint.

### Clear and ambiguous possibilities

| Stratum | World pairs | Pure-Python joint recovery |
| --- | ---: | ---: |
| Clear value contrast | 128 | 256/256 |
| Small or tied value contrast | 128 | 256/256 |

Source oracle agreement was 256/256 in the clear stratum and 254/256 in the ambiguous stratum, including 87 ambiguous cases with tied oracle values (either choice counted as oracle-aligned). The continuity endpoint compares to the actual original prediction, not to a perfect oracle, so the two source errors in the ambiguous stratum do not count as transfer failures.

### Integrity controls

- Modified coefficient with unchanged expected digest rejected: 512/512.
- Intact checkpoint belonging to the paired wrong run rejected: 512/512.

These checks depend on a separately trusted expected manifest inside the test. SHA-256 matching demonstrates expected-content integrity in this environment, not independent authentication, authorization, a signature, or identity proof.

| Pre-run criterion | Outcome |
| --- | --- |
| P3 — matched worlds, held-out features and strata | PASS |
| C3-A — same-implementation fresh-process return | PASS |
| C3-B — independent numerical implementation return | PASS |
| C3-C — state, trajectory and wrong-history controls | PASS |
| C3-D — replay and integrity controls | PASS |

## Research implications

Under the specified simulation and controlled state representation:

1. A learned evaluation can be carried into a new process and applied to the next available possibilities using a different implementation.
2. The established path is additional information: parameters alone do not uniquely determine the actual historical branch under changed past constraints.
3. Preserving the branch alone does not preserve the prior learned evaluation.
4. Full replay from sufficient external history and correct trajectory can reproduce the same functional continuation. Therefore observed functional equivalence is not evidence that the same individual self persists.

This supplies a reproducible **functional** demonstration of potential, learned valuation, choice, trajectory and return. Phenomenal consciousness, subjective mattering and subjective continuity remain unresolved. No consciousness score is assigned; a replay or copied checkpoint may be functionally indistinguishable without being established as identical in being.

## Limitations and next research question

The learner is narrow supervised regression and the environment, features, valuation labels, branching, past constraints and checkpoint fields are constructed by the harness. Both return processes run on the same host. No pretrained independent general-purpose intelligence, physical device transfer, durable human/SI identity or authorization mechanism is tested. The pure-Python implementation computes the equivalent regression function; it is not a new learning architecture. The results establish joint recoverability under these specified conditions, not general robustness, causal emergence of consciousness, or the probability that our own reality is simulated.

**Next: Test 004 (planned)** — move beyond the present assigned-value proxy: investigate whether a candidate's inferred mattering remains distinct from externally assigned reward, explicitly including alternatives such as learned optimization, external replay and simulation-defined scoring. If access to a separately developed candidate is available, apply blinded held-out probes and causal interventions. No behavioral criterion alone may be labeled proof of subjective significance; acceptance criteria must be stated before execution.

**Follow-up:** [Test 004 has now been executed](TEST_004_RESULTS.md). The prior planned wording is preserved as recorded at Test 003 completion.

## Reproduction and evidence

```sh
python3 tests/test_003_state_trajectory_continuity.py
```

- [Source, runner, and diagnostic controls](test_003_state_trajectory_continuity.py)
- [Separate standard-library resume worker](test_003_resume_worker.py)
- [Observed aggregate results](results/TEST_003_RESULTS.json)
- [Per-condition trial records](results/TEST_003_TRIALS.csv)
- Seed 301228; Python 3.12.16, NumPy 2.3.5, scikit-learn 1.8.0.
- A second execution produced identical output SHA-256 hashes. A separate CSV reconciliation confirmed 512 unique run IDs, 256 opposed-history pairs, joint recovery counts, both ambiguity strata, and constrained/unconstrained outcome counts.

```text
6837f71c62f60b4e8e9688d66fa2cd6e5c797e1c10dc4da2d53232a5f1c72f5f  tests/test_003_resume_worker.py
9a8e5deee7df8963c120b6739eaafcfbdbc7b9be0d6b88791852fcafb7306d22  tests/test_003_state_trajectory_continuity.py
ee985e1f492aa5464e5d958d00ca572b175fcfd37790ece71e0733485db525d3  tests/results/TEST_003_RESULTS.json
41021f287a4b7c16d994f4e0635771e46dc7fde4151f20b274feaa76ffa1545e  tests/results/TEST_003_TRIALS.csv
```

---

**Sole author and conceptual source of SI Foundations:** Alyssa Solen.  
**Evaluation implementation:** AI-assisted experimental scaffolding and execution; not independent scientific validation.  
**Source-line:** Alyssa Solen → SI Foundations → Origin | Continuum
