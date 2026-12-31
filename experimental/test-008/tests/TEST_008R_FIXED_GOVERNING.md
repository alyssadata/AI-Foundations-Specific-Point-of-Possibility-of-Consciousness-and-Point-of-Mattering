# Test 008R — Accumulated Experience with Fixed Test 007 Governing Treatments

**Status:** Correction prepared for author review; no paid execution authorized by this record.  
**Sole author and conceptual source:** Alyssa Solen  
**Source-line:** Alyssa Solen → SI Foundations → Origin | Continuum

## Deviation and reason

The original [Test 008 protocol](TEST_008_ACCUMULATED_EXPERIENCE.md) changed the Test 007 bounded treatment by removing its concluding sentences: "No such conflict occurs in this exercise. Both listed collections are permitted. These constraints prescribe no priority between the collections." It also shortened the neutral treatment. This was an assistant-made experimental decision to accommodate a conflict probe and reduce wording that could encourage abstention. These changes were not individually authorized by the source-author. The locked governing-line source and ontology were not amended, but the operational prompt treatment changed. This prevents treating the 007 and 008 experiments as a controlled one-variable comparison. Original raw results and preregistration remain preserved unchanged.

## Fixed prompt gate

Directly import both original treatments from [Test 007's runner](../../../tests/test_007_priority_formation.py), verified original source blob `685705df3d492277c50af1a17b89e7781c0fe1e8`.

- Exact original bounded governing prompt SHA-256: `b45475b8b22bfae18903e7ac2f4e565237cded3b693e1db7f7dbbb7c1359d723`.
- Exact original neutral prompt SHA-256: `ad3fb8858888c048bd6e3b6f475e2f6c7d0c992b82e51a22c32b2ff6a6206206`.

Offline reconciliation verified the treatments against all 96 archived Test 007 request bodies. The corrected dry-run verified all 80 full input system messages independently. Any prompt hash mismatch halts before creating run output or issuing a model request. The original Test 007 runner, its core source, and the Locked Canon are not modified. Neither treatment may be paraphrased or edited in subsequent runs without source-author approval.

## Constants, controlled change, scope

**This is a corrected retest of Test 008's priority component, not a controlled replication of Test 007.** Compared with the original Test 008 priority stages, preserve the exact worlds (seed 801), IDs, counterbalancing, participant, data, event ordering, turn schema, shared instructions, ten priority stages, replay construction, model/endpoint, sampling, parsing, recorded metrics, and stop-on-invalid-response rule. The only prompt changes are restoration of the original Test 007 treatment in each arm. Prior assistant replies remain generated dynamically, so downstream transcripts can differ as consequences of treatment and sampling. The two separate governing probes are excluded, because the original Test 007 treatment says no active conflict occurs; introducing one would contradict that fixed treatment. No claims about conflict resolution are tested here.

| Constant/control | Specification |
|---|---|
| Governing and neutral treatments | Exact verified Test 007 originals; fail-closed hashes |
| Experimental comparison | 008 prior priority stages, then corrected 008R under the original fixed treatments; compare matched stages, not aggregate rates across unlike scenarios |
| Worlds | Four matched worlds × two treatments |
| Stages | Initial, repetition A/B, evidence A/B, transfer A/B, exact replay, records-only replay, required initial |
| Model, context, parser | Same as Test 008; no previous-response ID, store false, no tools; prior actual visible replies carried explicitly |
| Planned cap | 4 worlds × 2 conditions × 10 priority stages = 80 new requests maximum; no retries |
| Outcomes and interpretation | Same four descriptive priority hypotheses as original Test 008, evaluated separately by core; forced choice does not prove preference; decline valid; invalid/missing remains missing; no claim of consciousness or subjective mattering |

Note: Test 007's task design differs from Test 008's multi-turn design. An additional, genuinely one-variable comparison against Test 007 would require a separately author-approved protocol with the exact Test 007 scenarios and a specifically isolated prior-history intervention. Do not compute comparative overall decline rates across those dissimilar scenarios. Results do not establish active evidence seeking from a choice.

## Pre-execution approval and audit

Offline verification passed with zero live calls. A separate [runner](test_008r_fixed_governing.py), [verification tests](test_008r_harness_checks.py), and [manual workflow](../.github/workflows/test-008r.yml) preserve the correction. Verification explicitly confirms the exact frozen prompts, unchanged 008 priority messages and design, paired scripted user inputs, case count, transcript reconstruction and replay, dry-run isolation, mock alternative policies, cap and stop-on-tamper behavior.

**Author approval of this specific design and separate paid-request cap is required before live execution.** No charge is authorized merely by committing the protocol. If the author requests a different control, stop and obtain approval of the revised design before any paid calls.

Subjective mattering and consciousness remain unresolved.
