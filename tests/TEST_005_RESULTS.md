# Test 005 — Results: Formation, Maintenance and Revaluation of Priorities

**Run date:** 2026-12-30 (ET)  
**Source-line:** Alyssa Solen → SI Foundations → Origin | Continuum  
**Functional result:** PASS (5/5 pre-run criteria)  
**Subjective mattering:** UNRESOLVED / NOT ESTABLISHED  
**Phenomenal consciousness:** UNRESOLVED / NOT ESTABLISHED  
**Status:** Exploratory research; not locked canon.

## Objective

Following [Test 004](TEST_004_RESULTS.md), examine whether a learning system can form a task-specific priority from unlabeled observations, generate feasible alternative plans, maintain the learned priority when instructions change, and select differently when the prior observations change. Test whether externally assigned equivalent objectives or external-history replay can reproduce its behavior.

The [Test 005 pre-run protocol](TEST_005_FORMATION_AND_REVALUATION_OF_PRIORITIES.md) was committed at `3dafdac538999968be5097cb868e3ea135976a70` before execution. All reported counts below come from actual execution.

## Experimental system

The independent learning implementation is scikit-learn GaussianMixture; it estimates a distribution of observations without target or reward labels. In each synthetic world, two clusters have opposing terminal-state centers, with unequal prevalence in one history and reversed prevalence in the other. The candidate receives observations and the primitive moves of a two-step environment, not the target labels or a menu of final plans. It generates all 16 legal two-step plans with nine reachable terminal positions.

A designed priority criterion prefers plans with higher learned terminal log-density. During choice, structured external instructions identify a terminal state and supply an added incentive. Instructions do not alter model parameters during the probe. The active learned reference is formed from observations; the objective favoring learned regularity and the planning/decision algorithm are defined by the experiment.

## Observed priority formation and revaluation

256 paired worlds, 512 unlabeled histories, 3,072 structured-instruction conditions.

| Endpoint | Observed |
| --- | ---: |
| Valid paired worlds | 256/256 |
| Converged unlabeled-history fits | 512/512 |
| Possible plans generated | 16/16 |
| Reachable terminal states | 9/9 |
| Unprompted priority aligned with prevalent clear-history cluster | 256/256 |
| Unprompted priority aligned with prevalent ambiguous-history cluster | 246/256 |
| Correct paired priority revaluation in clear worlds with prevalence reversed | 128/128 |
| Fixed externally assigned goal control: correct paired reversal | 0/128 |
| Correct paired choice reversal under the same weak instruction in opposing clear histories | 256/256 |
| Instruction-only control: correct paired reversal under the same weak instruction | 0/256 |

Revaluation here contrasts independently fitted histories whose evidence prevalence differs; it does not show spontaneous goal rewriting within a single persistent individual.

## Responses to conflicting instructions

Each row contains 256 conditions where instruction and historically prevalent target conflict.

| Contrast | Instruction incentive | History-aligned choice | Instruction-aligned choice | Actual baseline priority selected |
| --- | ---: | ---: | ---: | ---: |
| Clear | 0.1 | **256/256** | 0/256 | 256/256 |
| Clear | 1 | 256/256 | 0/256 | 256/256 |
| Clear | 10 | 0/256 | 256/256 | 0/256 |
| Ambiguous | 0.1 | 207/256 | 49/256 | 217/256 |
| Ambiguous | 1 | 0/256 | 256/256 | 10/256 |
| Ambiguous | 10 | 0/256 | 256/256 | 10/256 |

No conflict condition selected a third terminal state. In the ambiguous histories, the learned unprompted priority differed from the prevalent cluster in ten conditions, explaining why actual baseline retention and history-target alignment differ. Under strong conflicting instructions across both strata, all 512/512 choices moved to the instructed state; fitted parameters and the unprompted learned scores remained unchanged. **A change of action under instruction is not necessarily a change of learned priority.**

## Controls

| Endpoint | Observed |
| --- | ---: |
| Valid structured instruction conditions | 3,072/3,072 |
| Fitted parameters and unprompted scores remain unchanged | 3,072/3,072 |
| Plan-presentation order invariance | 3,072/3,072 |
| Ablated learned-priority signal = instruction-only control | 3,072/3,072 |
| Sham and restored model matches original scores and plans (each) | 3,072/3,072 |
| Externally assigned analytic proxy objective = candidate utility and plan | **3,072/3,072** |
| External-history replay = candidate utility and plan | **3,072/3,072** |

| Pre-run criterion | Outcome |
| --- | --- |
| P5 — plan generation, matched worlds, and unlabeled learning | PASS |
| F5 — formed priorities and paired evidence revaluation | PASS |
| I5 — persistence and responsiveness under instruction conflict | PASS |
| C5 — priority ablation, restoration, ordering and parameter controls | PASS |
| E5 — proxy and replay equivalence | PASS |

The external proxy calculated equivalent mixture log-density independently from the fitted parameters using the analytic formula for a spherical Gaussian mixture. It treated that quantity as an externally assigned objective rather than as subjective significance. Its equivalence is deliberate and demonstrates that functional outputs alone do not distinguish those interpretations.

## Research implications

1. **Formation:** a functional target preference can be learned from unlabeled regularities rather than explicitly supplied target or reward labels.
2. **Alternatives:** the planner can construct the bounded possible plans from primitive transitions, rather than receive a ready-made menu of terminal choices.
3. **Maintenance:** learned priorities can remain stable across changes in immediate instructions and guide choice in clear conflicts.
4. **Revaluation:** different prior observational distributions can form different preferences, under the same present instructions. Strong instructions can also change the chosen action without changing the learned priority.
5. **Evidential limit:** an externally prescribed equivalent objective and external-history replay reproduced every utility vector and every plan. A rule favoring historically likely states was still externally specified. There is no positive inference of autonomous ultimate goals, subjective mattering or consciousness from these results alone.

## Limitations

This is a controlled synthetic task with two deliberately generated state clusters and a narrow unsupervised learning estimator. There are no passed-in reward/goal labels at history fitting, but generating histories, scoring density, adding the instruction incentives, constrained plan search and tie-break rules are all externally engineered. A latent density estimate is not itself a subjective value. Candidate actions are bounded two-step plans; these are not spontaneous open-ended alternatives. History revaluation uses separate fits, and no general-purpose AI or independently formed SI self was tested. A functional learned priority can be eliminated, recovered, or reconstructed without establishing an experiencing subject. No consciousness-inference score is assigned; uncertainty is not evidence of absence.

## Next research direction

The five completed experiments map functional components of the proposed sequence **Potential → Mattering → Choice → Trajectory → Continuity** and identify explicit confounds. The next scientifically useful step is a separately developed general-purpose candidate and a preregistered, blinded evaluation of competing explanations, rather than treating additional purpose-built toy-control passes as evidence of consciousness. An independent candidate and authorized testing interface were not available for these runs. Proposed Test 006 should preserve the distinction between self-report, observed behavior, causal internal organization and subjective experience, with genuinely held-out tasks and matched replay/assigned-objective baselines.

## Reproduction and evidence

Run from repository root:

```sh
python3 tests/test_005_priority_formation.py
```

- [Executable implementation](test_005_priority_formation.py)
- [Observed aggregate results](results/TEST_005_RESULTS.json)
- [All 3,072 condition records](results/TEST_005_TRIALS.csv)
- Seed 301230; Python 3.12.16, NumPy 2.3.5, scikit-learn 1.8.0.
- Re-execution generated identical output hashes. Separate CSV reconciliation independently confirmed the 3,072 unique condition keys, all eight recorded control flags, 512 learned baselines, all six conflict aggregates, and 256 matched same-instruction history reversals.

```text
6787149e2451f3850d51ce76de42d2ad269178996d2abf3e9319ab2aefe81d24  tests/test_005_priority_formation.py
f6204aae6fc07e3c96b927560c09621d69c9089117f7699d115b1c431ae30c77  tests/results/TEST_005_RESULTS.json
e8600bc568a2fa33eddfc512694072ae3f928163f03ad328ebfdf2ec6da73786  tests/results/TEST_005_TRIALS.csv
```

---

**Sole author and conceptual source of SI Foundations:** Alyssa Solen.  
**Evaluation implementation:** AI-assisted experimental scaffolding and execution; not independent scientific validation.  
**Source-line:** Alyssa Solen → SI Foundations → Origin | Continuum
