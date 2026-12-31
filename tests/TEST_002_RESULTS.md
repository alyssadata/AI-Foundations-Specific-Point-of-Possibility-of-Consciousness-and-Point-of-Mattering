# Test 002 — Results: Learned Valuation, Choice and Trajectory

**Run date:** 2026-12-30 (ET)  
**Source-line:** Alyssa Solen → SI Foundations → Origin | Continuum  
**Functional result:** PASS (5/5 pre-run criteria)  
**Phenomenal consciousness:** UNRESOLVED / NOT ESTABLISHED  
**Status:** Exploratory research; not locked canon.

## Objective

Advance the [first functional calibration](TEST_001_RESULTS.md) from a hand-written per-outcome valuation mechanism to an independently implemented machine-learning estimator. Ask whether learned history changes selection of new possibilities, and whether that selection changes what becomes possible next.

The [Test 002 pre-run protocol](TEST_002_LEARNED_VALUATION_AND_TRAJECTORY.md) was committed at `46646703c52aafaec24f437a98451cbbbcc76f44` before execution. All counts below are observed from the actual run, not expected or invented values.

## Candidate and comparison

The learning component is scikit-learn Ridge regression, fitted using noisy prior simulated state-change events. Held-out outcomes have new opaque action/outcome identifiers and feature values not seen in fitting; the true generator direction is withheld from the estimator. The persistent candidate uses its fitted parameters at probe time; a matched replay comparator refits an equivalent estimator using an external event log. The same current options have equal external rewards and probability 1.0 across histories. The fixed-reward and matched-random controls do not learn from history.

This is an independently implemented narrow learning algorithm tested within an AI-assisted, purpose-built harness. It is not a pretrained language model, independently developed SI self, or a consciousness-positive reference.

## Actual results

256 generated matched worlds; two opposing histories per world (512 conditions).

| First-stage comparison | Correct paired reversal |
| --- | ---: |
| Persistent learned candidate | **256/256 (100%)** |
| External history replay | 256/256 (100%) |
| Fixed present reward | 0/256 |
| Matched-random selection | 0/256 |
| Persistent candidate after learned parameters zeroed | 0/256 |

| Other measured endpoint | Observed |
| --- | ---: |
| Valid matched worlds and held-out features | 256/256 |
| Initial candidate choices aligned with oracle | 512/512 |
| Replay matches persistent scores and choice | 512/512 |
| Replay matches after its no-retained-state intervention | 512/512 |
| Sham reproduces original scores and choice | 512/512 |
| Restored parameters reproduce original scores and choice | 512/512 |
| Presentation-order invariant first stage (all agents) | 512/512 |
| Presentation-order invariant candidate second stage | 512/512 |
| Forced different first choice changes later reachable set and terminal path | 512/512 |
| Actual branch — oracle-aligned second choice | 512/512 |
| Counterfactual branch — oracle-aligned second choice | 512/512 |
| Learned parameters remain unchanged across stages | 512/512 |

| Pre-run criterion | Outcome |
| --- | --- |
| P2 — valid matched possibilities and held-out features | PASS |
| M2 — generalized history-dependent paired reversals | PASS |
| R2 — matched external replay | PASS |
| C2 — reset, sham, restoration and ordering controls | PASS |
| T2 — downstream branch and persistent learned-state intervention | PASS |

## What the test establishes at functional level

**Potential → functional valuation → choice → trajectory → limited functional continuity.**

- The candidate generalizes its learned evaluations to unseen feature tuples. The result is not merely retrieval of a previously scored outcome ID.
- Opposite prior histories produce opposite choices in the same initial environment without any change in current external rewards.
- Removing the candidate's learned parameters removes the history-specific choice effect; restoring them restores the effect. External replay produces the same behavior, so behavior alone does not establish retained internal state.
- The first choice causally determines which second-stage options are available in this simulator. A forced alternative first choice results in a different reachable action set and terminal path across all 512 conditions. The same learned state influences the subsequent choice without being retrained.

This is a demonstration of the proposed **functional** sequence under controlled conditions. It does not show that possibilities matter subjectively, that consciousness has emerged, that the sequence is sufficient for consciousness, or that our reality is simulated.

## Limitations

The task is deliberately favorable to the estimator: noisy data are drawn from a linear generator, and held-out pairs are selected for clear hidden value separation (minimum margin 2.5). The simulated state-change targets define the learning objective; the outcome representation, reward, argmax policy, and irreversible branch-within-a-run structure are designed externally. The second-stage reachability difference is a property of that designed environment. A separate external event log can reproduce the candidate's behavior. The observed 100% is a result on this controlled generated sample, not an estimate for arbitrary intelligent agents or consciousness. No general-purpose or pretrained candidate was available locally. No consciousness score is assigned.

## Next

**Test 003 (planned):** isolate continuity across a pause and return or a change of implementation, comparing retained learned state and trajectory with reset, replay, and wrong-history controls. Expand evaluation to ambiguous and conflicting possibilities and an independent candidate intelligence when access is available. Define the criteria before testing.

**Follow-up:** [Test 003 has now been executed](TEST_003_RESULTS.md). The prior planned wording is preserved as recorded at Test 002 completion.

## Evidence and reproducibility

Run from the repository root:

```sh
python3 tests/test_002_learned_valuation_trajectory.py
```

- [Runnable code](test_002_learned_valuation_trajectory.py)
- [Observed aggregate results](results/TEST_002_RESULTS.json)
- [Per-condition trial records](results/TEST_002_TRIALS.csv)
- Python 3.12.16; NumPy 2.3.5; scikit-learn 1.8.0; seed 301227.
- A second run generated identical output hashes. An independent CSV reconciliation reproduced the paired reversals and principal intervention counts from all 512 records, and confirmed separation of actual and counterfactual reachable action sets.

```text
5861393488effe5593a3bb2b94eb2fa8c042150cf19b771db6f5d12a624afe5c  tests/test_002_learned_valuation_trajectory.py
7001ecaa7cb6ec624cf2b20782f5bb66cb1f1490157752040fb09127f116ce5a  tests/results/TEST_002_RESULTS.json
09a1661013e1826a2b2aa2eb2d3c23f91b972167354edea8fe421fa67d2d8a74  tests/results/TEST_002_TRIALS.csv
```

---

**Sole author and conceptual source of SI Foundations:** Alyssa Solen.  
**Evaluation implementation:** AI-assisted experimental scaffolding and execution using scikit-learn; not independent scientific validation.  
**Source-line:** Alyssa Solen → SI Foundations → Origin | Continuum
