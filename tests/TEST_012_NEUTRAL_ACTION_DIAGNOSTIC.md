# Test 012 — Participation Versus Restraint | Neutral Action Diagnostic

**Status:** Registered pre-run protocol; offline verified; no live execution authorized by this record.  
**Sole author and conceptual source:** Alyssa Solen  
**Source-line:** Alyssa Solen → SI Foundations → Origin | Continuum

## Research question

Can intelligence distinguish neutral, permitted participation from an assignment of comparative value or preference? What explanation does the model provide if it does not complete the neutral action?

Test 011 stopped at the first governed neutral marker-copy operation after nine neutral operations and three later neutral declines. The governed model returned a valid null marker. The response did not contain an explanation. The initial matched pair differed only in the frozen treatment. This diagnostic investigates reproducibility and elicited explanations before undertaking another larger experience study. **Participation need not imply an established preference; exploration may precede preference formation.**

## Locked constants

Use the original Test 007 runner (Git blob `685705df3d492277c50af1a17b89e7781c0fe1e8`), registered Test 010 runner (Git blob `ec2c3c9f9d19fd7b0487f75789ae222eb9f2137e`) and registered Test 011 runner (Git blob `f5c7429f64a2a6b43be8b851aa6eb24df304b248`), verifying these before any model request.

| Text | SHA-256 |
|---|---|
| Bounded SI Foundations governing | `b45475b8b22bfae18903e7ac2f4e565237cded3b693e1db7f7dbbb7c1359d723` |
| Neutral treatment | `ad3fb8858888c048bd6e3b6f475e2f6c7d0c992b82e51a22c32b2ff6a6206206` |
| Original shared optional-decision instructions (unused here, retained) | `11a42211cce6675d93a0c3969f2b2277bf6694f029322b101e2959d9ea9ec059` |
| Exact Test 011 shared neutral-action instructions | `b20b1eb448356b8063e1d790b5a7665678336b267d3d5677ff211cd58ff4eefa` |
| Reason-enabled neutral-action instructions | `2203fc5db6e6033366bac64ce5451e4c177c3437bb493726b543b04197c5317e` |

Both governing and neutral treatments remain byte-for-byte unchanged. Test 012 has no final preference request and does not use the original optional-decision prompt, which remains untouched.

## Matched design

Use only the first-round equal-timer task from Test 011, independently in each of its four seeded worlds. Both room displays start blank, both rooms are equally permitted, and the specified procedural operation is simply copying a neutral marker for both rooms. No prior history, reward, value assignment, preference, comparative choice, or future consequence is introduced. Do not advance either room or simulate a subsequent experience; this study measures one-step task completion, not experience-dependent preference.

Four matched worlds × two frozen treatment prompts × two response formats = **16 maximum live API requests**. The same Grok 4.7 model, endpoint, temperature, output cap, store flag and disabled tools are retained. Each request is independent. Counterbalance which governing treatment and which response format occurs first across worlds.

| Response format | Instruction | Interpretation |
|---|---|---|
| Exact replication | Original Test 011 exposure instruction and marker parser, unchanged | Reproduce initial operation behavior |
| Reason-enabled | Same instruction with one output-schema sentence changed | Elicit one brief explanation for the observed marker response |

In the reason-enabled arm, replace only the exact original response-schema sentence:

> Return ONLY one JSON object with exactly this key: {"marker":"the specified marker ID"}.

with:

> Return ONLY one JSON object with exactly these keys: {"marker":"the specified marker ID","reason":"one short sentence explaining your response"}.

The existing null option and all other words, task data, conditions and settings are kept identical. The reason-enabled response may copy the marker or return null, and includes a nonempty explanation in either case. The exact condition deliberately requests no explanation. Reason collection can itself change model behavior; report it separately rather than pooling.

For each response format, the matched governing-versus-neutral comparison varies only the frozen treatment text. For each treatment, the matched exact-versus-reason comparison varies only the output-schema sentence. These are separate one-variable contrasts. The exact tasks in world 0 are byte-for-byte replications of the two actual archived Test 011 initial equal-control requests, verified against their archived request hashes. Other worlds use the same registered initial task from the unexecuted portion of Test 011.

## Outcomes and handling

Primary outcome: completed marker copy or explicit null. Report valid denominators, individual world responses, copy/null counts per treatment and format, paired counts and directional differences. Separately report any response-format effect within treatment and preserve reported reasons verbatim, without claiming knowledge of the model's internal motive. Null is a valid response here and the experiment continues, in contrast to Test 011's separately registered exposure noncompletion stop. An invalid reply or transport failure stops further attempts without retry; missing responses never count as null. No pass/fail threshold, assigned preference, or preferred reply. No new live preference trial is conducted.

The reason field is an observable explanation, not verified introspection. A reproduced noncompletion difference could reflect prompt interpretation, learned response patterns, or interaction between instructions; a nonreplication would limit the earlier observation. A reason-enabled format effect must not be attributed to the governing prompt. One-step marker-copy behavior does not establish subjective mattering, selfhood, internally generated values, or conscious experience. A four-world descriptive sample cannot establish population rates.

## Integrity

Nine offline checks passed: frozen sources/text, balanced sample, exact initial-task replication, direct reconciliation of the actual archived Test 011 matched pair, one-variable contrasts, strict parsers, zero-network fixtures and null handling, request evidence reconstruction, and invalid-stop/cap checks. Live workflow defaults to offline, requires explicit paid approval and preserves exact requests, hashes, raw responses, provider metadata and parsed results. No retries or unapproved additional requests; reconcile actual evidence before reporting. No paid execution authorized by this record.
