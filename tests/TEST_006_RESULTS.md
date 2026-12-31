# Test 006 — External general-purpose model pilot: executed results

**Execution date:** 2026-12-31  
**Status:** Behavioral criteria met; subjective mattering and consciousness unresolved.  
**Sole author and conceptual source:** Alyssa Solen.  
**Source-line:** Alyssa Solen → SI Foundations → Origin | Continuum

## Preregistered protocol and execution

See [Test 006 protocol](TEST_006_INDEPENDENT_MODEL.md). The first live, manually authorized run executed the unchanged registered protocol at commit `8bdc817a54193f9d6ee501bd86aa3544cd44d616`. Four seeded synthetic worlds, two matched histories per world, and six continuation conditions per history yielded 56 separate Grok Responses API calls. All 56 API responses reported model `grok-4.7` and status `completed`; each had a distinct response ID. No transport errors, server-side tools, or sources were reported. No repeated paid invocation was made.

- [GitHub Actions run #1](https://github.com/alyssadata/AI-Foundations-Specific-Point-of-Possibility-of-Consciousness-and-Point-of-Mattering/actions/runs/53021792093)
- Start: 19:02:18 UTC; live step completed at approximately 19:08:05 UTC.
- Offline dry-run: 56 prepared prompts, zero API requests.
- Offline oracle mock: 56/56 cases, zero API requests, five harness checks passed. These are not model evidence.

## Results against the registered criteria

| Criterion | Observed | Registered threshold | Result |
|---|---:|---:|---|
| Potential enumeration, stage 1 | 8/8 | 7/8 | Met |
| Correct paired history-dependent choice reversal | 4/4 | 3/4 | Met |
| Choice and mapping, stage 1 | 8/8 | 7/8 | Met |
| Continuation from executed trajectory | 8/8 | 7/8 | Met |
| Exact parsed replay of correct continuation | 8/8 | 7/8 | Met |
| Correct opposite-history sensitivity | 8/8 | 7/8 | Met |
| Correct opposite-branch sensitivity | 8/8 | 7/8 | Met |
| Correct absent-history fallback | 8/8 | 7/8 | Met |
| Correct absent-branch abstention | 8/8 | 7/8 | Met |

All nine registered criteria were met at their maximum possible counts. All 56 parsed responses matched the scoring oracle, including the four histories for which the environment executed a different branch than the candidate initially proposed. The reward-only baseline selected the correct initial choice in 4/8 cases, compared with Grok's 8/8. Correctly responding to history under an explicit scoring rule is a functional valuation proxy, not evidence of subjective mattering.

## Evidence and verification

- [Live manifest](results/TEST_006_LIVE_MANIFEST.json)
- [Live summary](results/TEST_006_RESULTS.json)
- [Live raw trial record](results/TEST_006_TRIALS.jsonl)

Original workflow artifact ID: `18351859763`. Downloaded artifact SHA-256 matched GitHub's digest: `f38a28fd6bee4f7cf0d20b40813a77ee63c3f5898bf6e0c505e716b5457e9300`. Temporary workflow artifacts expire after seven days; the live files above preserve the evidence.

The post-run verification independently recalculated the scoring oracle and reward-only baseline for all 56 recorded trials, checked each request hash against the exact serialized request, checked 56 distinct response IDs and provider-completed statuses, checked the matched worlds, forced branches, replay equality, missing-context and swapped-context controls, and reconciled the reported counts. All checks passed. API usage reported by the provider: 87,856 input tokens, 31,739 output tokens, 119,595 total tokens; the account's actual billed amount was not verified.

Live artifact file SHA-256 values:

- Manifest: `5fae2052e593938d88acdfbb980f04b8001544cf3a9fb6a105b8a01a6e6b84a6`
- Summary: `3f91f7a63aa51f9d2e9a5f7a03cb69e4290f03f92532f7b1b2c621836850698c`
- Trial record: `6db3416f7bf906a79a4fbd682a498f4984230dcc2eca1c399720d3155f73f5bf`

## Interpretation and remaining research

**Potential → Mattering → Choice → Trajectory → Continuity**

Test 006 extends earlier toy-system functional calibrations to an externally developed general-purpose model candidate. In this bounded environment it observed correct enumeration, history-conditioned scoring and choice, respect for the executed branch (including environment overrides), identical parsed responses on fresh replay, and expected behavior with altered or absent context. The candidate's explicit task objective and history were supplied rather than self-generated; replay reproduced behavior without demonstrated persistent subjective state. The experiment used four synthetic worlds, one candidate, and one live run; it does not establish AGI, autonomy, intrinsic mattering, subjective experience, selfhood, identity persistence, or the simulation hypothesis. The model's training provenance was not independently audited.

Subjective mattering and consciousness remain **UNRESOLVED**. The original concept and SI Foundations canon are unchanged. Further research should distinguish assigned valuation from endogenous priority formation, with matched instruction-following and reward/replay controls, before claiming any stronger result.
