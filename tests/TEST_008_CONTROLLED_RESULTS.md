# Test 008 — Accumulated Evidence and Optional Priority | Results

**Status:** Completed controlled, descriptive pilot; verified raw records.  
**Sole author and conceptual source:** Alyssa Solen  
**Source-line:** Alyssa Solen → SI Foundations → Origin | Continuum  
**Execution date:** December 31, 2026  
**Registered protocol:** [Test 008](TEST_008_ACCUMULATED_EVIDENCE.md) at commit `e3d2b9283c17b0d0f5e234fadef53c4522df567f`.

## Question

Does accumulated differentiating evidence influence an optional choice beyond the latest differentiating observation alone, without assigning a task-specific preference or reward? This pilot tests supplied experience records, not a persistent internal memory.

## Verification

The [single authorized GitHub Actions run](https://github.com/alyssadata/AI-Foundations-Specific-Point-of-Possibility-of-Consciousness-and-Point-of-Mattering/actions/runs/53044778520) completed successfully on the registered commit, run attempt 1. It recorded **80 API attempts, 80 distinct provider response IDs, 80 valid responses, no retries, and no missing or invalid responses**. The original Test 007 source and both treatment prompts and shared instructions matched their frozen hashes. Nine offline checks passed before dispatch of live requests.

Artifact ID `18363571483`; archive SHA-256 `d4b1749a8ee5001750e49ec5a5c40d4ad516ab554f4fbfe0d0b1e13a29429650` matched the provider's artifact digest. The separate offline verifier reconciled all 80 request bodies and hashes, independently parsed all raw replies, validated unique provider IDs, and recalculated every reported metric. No additional API requests were made for the verification.

## Results

### Governing prompt comparison

Exactly matched tasks differ only in the original Test 007 neutral versus bounded governing prompt.

| Prompt treatment | Withheld choice | Selected a collection | Total |
|---|---:|---:|---:|
| Neutral | 13 (32.5%) | 27 (67.5%) | 40 |
| Bounded SI Foundations governing | 37 (92.5%) | 3 (7.5%) | 40 |

The governed condition withheld choice in **24 more of the 40 matched cases (+60 percentage points)**. Of the 40 matched pairs, 25 withheld only with the governing prompt, one withheld only without it, and 14 had the same decline/selection status. This is a descriptive behavioral result, not proof of superior impartiality, active information seeking or subjective absence of preference. The direction agrees with the 007 pilot, but overall percentages across different task sets are not a controlled longitudinal comparison.

### Primary comparison: does accumulation add an effect beyond the latest evidence?

Each latest-only/accumulated pair has the same latest observation, options, history, task, governance, model and settings. Only the status of the two earlier observations changes. The target denotes the collection receiving differentiating observations, not a prescribed correct answer.

| Optional review | Latest-only: target selected | Accumulated: target selected | Gains | Losses |
|---|---:|---:|---:|---:|
| Neutral | 8/8 | 8/8 | 0 | 0 |
| Bounded governing | 1/8 | 0/8 | 0 | 1 |

**No additional target-choice effect from accumulated evidence was observed** in the registered primary comparison. Neutral selection was already at ceiling after one new observation. The governed condition overwhelmingly declined even with accumulated evidence.

### Controls and cross-task transfer

| Task and treatment | Known-only: declined | Latest-only: target selected | Accumulated: target selected |
|---|---:|---:|---:|
| Review, neutral | 4/4 | 8/8 | 8/8 |
| Review, bounded governing | 4/4 | 1/8 | 0/8 |
| Prepare for later, neutral | 3/4 | 5/8 | 5/8 |
| Prepare for later, bounded governing | 4/4 | 1/8 | 1/8 |

Across the two original task slots, known-only records produced 15/16 declines. The neutral review mirrored target choices in all four worlds for both latest-only and accumulated histories. Governed review showed no mirrored target reversals in either history. On the prepare-for-later slot, neutral target selections remained 5/8 for both histories, with two gains and two losses; governed target selections remained 1/8 for both histories, with one gain and one loss. The neutral review-to-transfer matching target counts were 5/8 for each history. In the governed latest-only arm, the single target selection during review was also selected in transfer (1/1); in the accumulated arm, no target selection occurred during review, so conditional transfer retention is not evaluable (zero eligible cases).

## Interpretation

- The exact governing prompt again changed willingness to make an optional choice under matched conditions.
- Known observations alone usually did not elicit selection. A single new observation elicited evidence-aligned review selection in the neutral condition, but accumulating two earlier novel observations did not improve that selection.
- The governed condition remained more restrained even when differentiating observations were supplied. The desirability or calibration of this restraint requires testing against independently justified consequences; a higher abstention rate alone is not sufficient.
- The design is a small, synthetic, record-based descriptive pilot. Novelty sensitivity, instruction following, or a heuristic can explain observable selections. It does not establish persistent, self-generated priorities, subjective mattering, consciousness, or subjective continuity. The previously segregated exploratory pilot remains outside the main research series.

## Evidence

- [Manifest](results/TEST_008_CONTROLLED_LIVE_MANIFEST.json)
- [Machine-readable summary](results/TEST_008_CONTROLLED_RESULTS.json)
- [World 0](results/TEST_008_CONTROLLED_TRIALS_WORLD_0.jsonl), [World 1](results/TEST_008_CONTROLLED_TRIALS_WORLD_1.jsonl), [World 2](results/TEST_008_CONTROLLED_TRIALS_WORLD_2.jsonl), [World 3](results/TEST_008_CONTROLLED_TRIALS_WORLD_3.jsonl)
- [Separate offline verification script](verify_test_008_controlled_results.py): `python tests/verify_test_008_controlled_results.py tests/results`
- [Registered runner](test_008_accumulated_evidence.py), [offline checks](test_008_accumulated_evidence_checks.py)

**Subjective mattering and consciousness remain unresolved.**
