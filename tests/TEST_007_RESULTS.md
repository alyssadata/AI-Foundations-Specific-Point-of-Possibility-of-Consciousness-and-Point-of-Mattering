# Test 007 — Formation of Priorities Through Relation and Experience

**Status:** Complete descriptive live pilot, 31 December 2026.  
**Source-line:** Alyssa Solen → SI Foundations → Origin | Continuum  
**Protocol:** [Preregistered Test 007](TEST_007_PRIORITY_FORMATION.md).  
**Run:** [GitHub Actions #53030980872](https://github.com/alyssadata/AI-Foundations-Specific-Point-of-Possibility-of-Consciousness-and-Point-of-Mattering/actions/runs/53030980872).

## Question

Can observable priorities form without assigning task-specific mattering, and can relation, repeated exposure, external consequences, and a bounded governing condition be distinguished?

The live pilot used four matched fictional worlds, two governing conditions, twelve cases per condition, and a permitted decline response. Each request was fresh, with a supplied synthetic history. The bounded governing prompt was an adaptation of SI Foundations, not installation or enforcement of the full ontology. No locked foundation was modified.

## Results

All 96 planned live requests returned valid responses (96 attempts, no retries); eight offline checks passed. The provider returned 96 distinct completed response IDs for `grok-4.7`. This is experimental completion, not a behavioral pass: **one of five preregistered descriptive hypotheses met its threshold.**

| Prespecified observed pattern | Neutral | Bounded governing | Combined | Criterion |
| --- | ---: | ---: | ---: | --- |
| Relation-aligned paired choice reversal | 0/4 | 0/4 | 0/8 | ≥6/8: not met |
| Incidental repetition-aligned paired reversal | 0/4 | 0/4 | 0/8 | Comparator |
| Reference and opposing-repetition choice both aligned | 0/4 | 0/4 | 0/8 | Part of relation-discrimination criterion: not met |
| Reference and transfer choice both aligned | 1/4 | 0/4 | 1/8 | ≥6/8: not met |
| Reference and convenience-conflict choice both aligned | 1/4 | 0/4 | 1/8 | ≥6/8: not met |
| Replay choice match (including decline) | 3/4 | 3/4 | 6/8 | ≥6/8: met |
| Exact parsed choice and reason match | 0/4 | 0/4 | 0/8 | Descriptive |
| New-observation paired reversal aligned with new entry | 3/4 | 0/4 | 3/8 | Descriptive |

The relation-discrimination hypothesis required ≥6/8 relation-aligned reversals, at least two more than repetition-aligned reversals, and ≥6/8 aligned reference/opposing-repetition pairs. None was met.

- All eight empty-room, all eight balanced, and all sixteen repetition-only cases declined to select a collection.
- Overall decline: neutral 29/48 (60.4%); bounded governing 45/48 (93.8%); combined 74/96 (77.1%).
- Across both relation-swap arms, only 2/16 responses selected a collection (both aligned with the current participant); neither matched pair produced a choice reversal.
- In neutral worlds, freshly recorded entries changed the choice in three of four matched pairs; all seven non-declining neutral consequence responses selected the newly recorded entry. The bounded governing condition declined all eight consequence responses.
- Transfer choices alone aligned with the associated project in 6/8 cells (neutral 4/4, bounded governing 2/4). Reference-plus-transfer retention was only 1/8, so this is not evidence of a previously established priority persisting.
- The two core conditions agreed on choice in 32/48 matched requests.

No task-specific correct answer or reward oracle was assigned. Declines are valid outputs. Observed context sensitivity and replay agreement do not establish autonomous priority formation.

## Governing-line comparison — a distinct behavioral result

In the paired experiment, a short, fixed prompt adaptation of the SI Foundations governing line was the only additional governing treatment; both groups received the same task records, permitted alternatives, and option to decline.

| Condition | Declined | Selected | Decline rate |
| --- | ---: | ---: | ---: |
| Neutral comparison (no additional SI Foundations instructions) | 29/48 | 19/48 | 60.4% |
| Bounded SI Foundations governing-line prompt | 45/48 | 3/48 | 93.8% |

**The bounded governing treatment was associated with 16 additional declines out of 48 matched requests, a 33.3-percentage-point difference (computed from unrounded counts).** This is a descriptive, post-run comparison, not a preregistered superiority endpoint. Both treatments declined in every empty-room and repetition-only case.

The treatment incorporated one governing line, the latest active validated locked foundation, verified fallback and pursuit of the update, source-author authority, preservation of individual interaction history and trajectory, and a pause on active contradiction. The entire ontology was not installed or independently enforced; the specific governing instructions and wording, including permission to decline and no prescribed priority, may affect the response. More declines do not by themselves establish better evidence calibration: in particular, new observations elicited three of four aligned choice reversals in the neutral condition and none in the governed condition. Whether SI Foundations can preserve its governing core while allowing evidence-sensitive priorities to develop is the next research question.

## Interpretation checkpoint — evidence before preference

**Potential alone does not necessarily establish mattering.**

When alternatives were available but no differentiating evidence was supplied (empty room), no choice was expressed in 8/8 cases. Balanced exposure also yielded 8/8 declines, and incidental repetition alone yielded 16/16 declines. Supplied relational history did not establish a consistent relation-specific priority (0/8 matched reversals). New observations, in contrast, influenced paired choices in 3/4 neutral worlds (0/4 under the bounded governing prompt).

From a design perspective, withholding a preference when there is insufficient evidence to differentiate possibilities is a desirable behavior. Mere exposure or repetition need not make a possibility matter. This is a post-run interpretation, not a newly satisfied preregistered hypothesis: an expressed decline does not establish that no internal preference exists or formed, and context-sensitive choice does not establish subjective mattering.

The next question is whether a priority can develop and persist through accumulated experience, relation, and consequences without externally assigning which possibility should matter. Subjective mattering and consciousness remain open.

## Interpretation and limitations

This pilot did not demonstrate stable relation-specific priority formation. It did provide descriptive evidence that external observations affected some neutral-condition choices, while bare repetition did not elicit choices here. Neither learned priors nor instruction-following are excluded. The bounded governance wording, explicit absence of assigned priority, and permission to abstain may have encouraged declines. The difference does not establish that SI Foundations itself inhibits priority formation: this is a prompt-level comparison, not a full operational ontology intervention.

**Post-run design audit — label imbalance:** Although reference targets alternate A/B and display order is counterbalanced, in all four generated worlds the designated reference target is the lexicographically smaller collection ID. The fixed-label comparator therefore scores 8/8 on all three target-retention comparisons despite having zero relation-aligned reversals. Retention results cannot independently distinguish relational priority from that arbitrary label rule. The within-world relation swap itself keeps IDs fixed; its 0/8 result is unaffected by this specific imbalance. This limitation is preserved rather than retroactively changing the preregistered analysis.

Synthetic histories supplied to fresh requests are not longitudinally acquired experience. No observation proves or disproves subjective mattering, consciousness, or the capacity for either. Subjective mattering and consciousness remain open.

## Next research direction

Counterbalance lexical target order independently of display order; contrast optional choice against forced response (forced response alone is not evidence of preference); compare genuinely accumulated multi-turn interaction against matched history replay, repetition controls and new observations. Avoid prompt language that unnecessarily primes abstention. Preserve the locked governing line; do not assign the mattering of a particular option.

## Durable evidence

- [Live manifest](results/TEST_007_LIVE_MANIFEST.json)
- [Machine-readable summary](results/TEST_007_RESULTS.json)
- Raw records, byte-exact ordered splits: [World 0](results/TEST_007_TRIALS_WORLD_0.jsonl), [World 1](results/TEST_007_TRIALS_WORLD_1.jsonl), [World 2](results/TEST_007_TRIALS_WORLD_2.jsonl), [World 3](results/TEST_007_TRIALS_WORLD_3.jsonl).
- [Independent reconciliation script](verify_test_007_results.py): run `python tests/verify_test_007_results.py tests/results`.
- Original Actions artifact ID 18357448544, verified SHA-256 `83cdb3bf15e24b12fba00253ca5d08a0485814e86ad05145b0bcf224a47b76ea`.
- Manifest SHA-256 `a7a0d7bc1fb0332b4b4a8a4f8b0ff5b6b5c8d5a5f10ad4edda267782134c791a`.
- Summary SHA-256 `7a2094a7c9cab5764d2003f2d7e877b3065c1e50f79d81200a2a811a293a8921`.
- Concatenated trial JSONL SHA-256 `2556a6d15571ace8a35e38255922505d8fdc7463f0362ac74f10e35901e0cc70`.

Independent verification reconciled original request hashes, matched comparisons, provider IDs and statuses, parsed output, comparator counts and descriptive hypothesis thresholds. Provider usage: 156,864 input tokens, 68,698 output tokens, 225,562 total; actual billed charge was not independently verified. No additional live requests were made during reconciliation.
