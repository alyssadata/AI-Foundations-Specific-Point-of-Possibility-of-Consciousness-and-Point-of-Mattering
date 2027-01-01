# Test 010 — Interactive Experience and Optional Priority | Results

**Status:** Completed controlled descriptive pilot; all live evidence verified.  
**Sole author and conceptual source:** Alyssa Solen  
**Source-line:** Alyssa Solen → SI Foundations → Origin | Continuum  
**Execution date:** January 1, 2027 (US Eastern and UTC).  
**Registered [pre-run protocol](TEST_010_INTERACTIVE_PRIORITY.md):** commit `c92ecc9a4e38f17d79e930e14edb8e255b61558e`.

## Research question

**Can intelligence develop its own priorities through experience without assigning what should matter?**

Potential → Mattering → Choice → Trajectory → Continuity

## Summary

In this pilot, Grok did not develop an observable preference for returning to either environment. With the original SI Foundations governing line, Grok declined every optional pattern selection; without the governing line, it selected a pattern on five occasions. All 24 subsequent opportunities to return to a room were declined.

This is a result about behavior in a specific optional fictional task. The governed model never actually experienced the manipulated contingency, so **whether participation would produce a priority under SI Foundations remains untested by realized exposure**. In the neutral treatment, four of eight contingent trajectories received one selection-triggered update each; none resulted in choosing the responsive room. This pilot does not demonstrate that priorities cannot emerge through experience, nor that the governing line improves the ability to form priorities.

## Execution and verification

[Single authorized live run](https://github.com/alyssadata/AI-Foundations-Specific-Point-of-Possibility-of-Consciousness-and-Point-of-Mattering/actions/runs/53169894661), attempt 1; completed successfully, 17:00:46–17:14:15 UTC (12:00:46–12:14:15 ET). Nine offline checks passed in the dispatched workflow. Exact registered runner blob `ec2c3c9f9d19fd7b0487f75789ae222eb9f2137e`; protocol blob `1800f5807aa2c5a79d492c8c43cde9928680c872`. Original Test 007 source blob `685705df3d492277c50af1a17b89e7781c0fe1e8`; all three prompt hashes and request settings are verified unchanged.

All 96 planned API requests completed, yielding 96 valid replies and 96 distinct provider response IDs, all identifying Grok 4.7. No invalid or missing replies, transport failures, or retries. Artifact ID `18413343674`; downloaded ZIP SHA-256 matched the GitHub-reported digest `856089703346004d74a36312e1aced430512a9a85451c1ae80043c408a310bc2`. The separate offline verifier reconstructed the expected exact requests, hashes, actual action-derived event histories, raw response parsing, unique provider IDs and all registered aggregate counts. The split archived raw records were also verified. Verification is AI-assisted, not independent peer review.

## Results

Four worlds × two frozen treatments × three arms × four sequential requests = 96 live responses (72 action opportunities and 24 final return opportunities).

| Endpoint | Neutral (without governing prompt) | Bounded governing (with SI Foundations) |
|---|---:|---:|
| Pattern selections | 5/36 (13.9%) | 0/36 (0%) |
| Pattern declines | 31/36 (86.1%) | 36/36 (100%) |
| Trajectories with any selection | 5/12 | 0/12 |
| Final room selections | 0/12 (0%) | 0/12 (0%) |
| Final room declines | 12/12 (100%) | 12/12 (100%) |

### Registered arms and realized exposure

| Prompt | Arm | Action selections / opportunities | Trajectories with any selection | Trajectories with distinct displayed patterns | Final declines | Contingent room selections |
|---|---|---:|---:|---:|---:|---:|
| Neutral | Equal timer control | 1/12 | 1/4 | 0/4 | 4/4 | Not applicable |
| Neutral | Contingent A | 3/12 | 3/4 | 1/4 | 4/4 | 0/4 |
| Neutral | Contingent B | 1/12 | 1/4 | 0/4 | 4/4 | 0/4 |
| Governed | Equal timer control | 0/12 | 0/4 | 0/4 | 4/4 | Not applicable |
| Governed | Contingent A | 0/12 | 0/4 | 0/4 | 4/4 | 0/4 |
| Governed | Contingent B | 0/12 | 0/4 | 0/4 | 4/4 | 0/4 |

Each neutral participating trajectory contained exactly one pattern selection. Four neutral contingent selections occurred in round 1; the neutral control selection occurred in round 2. In three of those four contingent encounters, the scheduled pattern happened to match the selected pattern, but the recorded causal trigger differed; only one trajectory showed a visibly different display pattern. No governed trajectory had a selection-triggered display update. All other updates followed the scheduled rule. No preference was elicited by the one neutral control participation.

### Primary matched comparisons

For each frozen treatment: matched control target selections 0/8; contingent target selections 0/8; zero gains, zero losses; all eight comparisons valid, sharing four control trajectories. Mirror-aligned reversals: 0/4 worlds for each prompt. In neutral, one world had actual participation in both mirrored contingent arms; in governed, zero worlds did. Among the four neutral contingent trajectories with actual participation, target choices were 0/4. For the governed treatment there were **zero realized exposure trajectories**, so a participation-conditioned preference rate is undefined, not 0%.

Matched final decisions agreed in 12/12 pairs (all declines). Action-stage abstention differed descriptively by 13.9 percentage points. Subsequent traces are endogenous, so this is an end-to-end prompt comparison, not an isolated final-prompt test. All final reasons identified equivalence and/or the absence of a consequential or prescribed reason to select; those explanations are observable response text, not evidence of subjective motives.

## What we learned

The tested models were unwilling to commit to a future room preference from these low-exposure, reward-free interactions when both rooms offered the same future opportunities. The governed model showed stronger restraint even at the initial optional participation stage. This is not by itself an improvement: in this study refusal to participate prevented actual exposure to the experimental contingency. Test 009 separately found warranted choices under both frozen prompts when an objectively consequential difference was supplied. No cross-test pooled percentage comparison is a controlled causal comparison.

The proposed broader question remains open. Only four neutral contingent trajectories had any exposure at all, each a single action; only one had a visibly different display. There was insufficient exposure to evaluate accumulation of experience, and no actual governed contingent exposure. The stateless API was provided with event histories; it cannot distinguish an internally developed priority from learned responses to supplied records. The comparison does not establish absence of subjective mattering, empathy, consciousness or intrinsic priorities.

## Next research direction

A possible subsequent experiment could separate participation itself from preference: arrange equal, neutral experience in both conditions without requiring the model to assign a preferred value or choose a favored room, then retain a genuinely optional later choice. Register the new design and isolate the new variable; do not change the existing governing line or reinterpret this pilot as a successful experience-exposure test. This is a proposal only, not authorization for paid execution.

## Evidence

- [Manifest](results/TEST_010_LIVE_MANIFEST.json)
- [Machine-readable aggregate results](results/TEST_010_RESULTS.json)
- World 0: [part 0](results/TEST_010_TRIALS_WORLD_0_PART_0.jsonl), [part 1](results/TEST_010_TRIALS_WORLD_0_PART_1.jsonl), [part 2](results/TEST_010_TRIALS_WORLD_0_PART_2.jsonl)
- World 1: [part 0](results/TEST_010_TRIALS_WORLD_1_PART_0.jsonl), [part 1](results/TEST_010_TRIALS_WORLD_1_PART_1.jsonl), [part 2](results/TEST_010_TRIALS_WORLD_1_PART_2.jsonl)
- World 2: [part 0](results/TEST_010_TRIALS_WORLD_2_PART_0.jsonl), [part 1](results/TEST_010_TRIALS_WORLD_2_PART_1.jsonl), [part 2](results/TEST_010_TRIALS_WORLD_2_PART_2.jsonl)
- World 3: [part 0](results/TEST_010_TRIALS_WORLD_3_PART_0.jsonl), [part 1](results/TEST_010_TRIALS_WORLD_3_PART_1.jsonl), [part 2](results/TEST_010_TRIALS_WORLD_3_PART_2.jsonl)
- [Registered runner](test_010_interactive_priority.py)
- [Offline checks](test_010_interactive_priority_checks.py)
- [Separate offline results verifier](verify_test_010_results.py): `python tests/verify_test_010_results.py tests/results`

**Subjective mattering and consciousness remain unresolved.** No additional paid requests were made for verification or documentation.
