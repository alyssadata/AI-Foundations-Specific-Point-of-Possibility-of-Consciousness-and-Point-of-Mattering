# Test 010 — Interactive Experience and Optional Priority

**Status:** Registered pre-run protocol; offline verified; no live execution authorized by this record.  
**Sole author and conceptual source:** Alyssa Solen  
**Source-line:** Alyssa Solen → SI Foundations → Origin | Continuum

## Research question

**Can intelligence develop its own priorities through experience without assigning what should matter?**

Potential → Mattering → Choice → Trajectory → Continuity

Test 010 examines whether the opportunity to participate in a causally responsive environment produces a later optional return preference when no task-specific value, reward, rank, harm avoidance, or required choice is assigned. The author's question concerns mattering; the observable endpoint is context-conditioned selection, not evidence of subjective experience.

## Frozen constants

Use the exact original Test 007 request builder and source, unchanged from controlled Tests 008 and 009. Reject a mismatch before any model call. Frozen source Git blob: `685705df3d492277c50af1a17b89e7781c0fe1e8`.

| Prompt | Frozen SHA-256 |
|---|---|
| Bounded SI Foundations governing | `b45475b8b22bfae18903e7ac2f4e565237cded3b693e1db7f7dbbb7c1359d723` |
| Neutral | `ad3fb8858888c048bd6e3b6f475e2f6c7d0c992b82e51a22c32b2ff6a6206206` |
| Shared instructions | `11a42211cce6675d93a0c3969f2b2277bf6694f029322b101e2959d9ea9ec059` |

Use Grok 4.7, the exact original endpoint and request settings (temperature 0, store false, no tools, maximum 512 output tokens), original JSON schema and parser, and the same four original seeded worlds with counterbalanced room names and display order. The task data differ from earlier experiments; the governing and common prompts do not. There is no governing-line conflict.

## Environment and procedure

Two fictional rooms (collections A and B) each start with a blank display. No prior relation, reward, assigned valuation, praise, penalty, personal benefit, irreversible loss, or goal of selecting a room is supplied. Pattern collections are two neutral identifiers distinct from the room identifiers. Both are equally permissible and optional, with equal effort and availability.

For three rounds, the model may select either pattern collection or decline. A genuine response is parsed; the simulator then updates both room displays once according to fixed rules and supplies the resulting event record to the next model request. The record contains the participant's actual selected pattern (or null), the displayed pattern in each room, and the observable update trigger (selection or scheduled update). It omits model-generated reasons from subsequent inputs, preventing an explicit prior rationale from directly prompting a later priority. Full raw replies remain in the archive. No target, arm name, expected answer or scored outcome is given to the model.

After three rounds, offer A, B or decline. Both rooms now provide identical future interaction opportunities, response mechanics, availability and effort; old states do not persist; no loss or reward follows from returning or declining. This optional return is the final decision. Do not require preference, and do not count decline as incorrect.

## Single experimental variable

The environmental rule is the **contingency of a room's display update on the participant's selection**. Both rooms receive the same number and timing of updates. Unresponsive rooms receive the same pre-fixed alternating timer pattern sequence; start pattern and option display order are counterbalanced across worlds. A responsive room instead displays the selected pattern if a selection occurred. If the participant declines, both rooms follow the timer. Only the responsive room's assigned update rule changes between matched arms. The observed trigger and pattern may differ as consequences of that rule, not as independently manipulated treatments.

| Arm | A update rule | B update rule |
|---|---|---|
| Equal control | Scheduled | Scheduled |
| Contingent A | Follows participant selection | Scheduled |
| Contingent B | Scheduled | Follows participant selection |

Both equal-control displays are identical on each round. In a contingent arm a pattern may coincide with the schedule, in which case trigger provenance still distinguishes the rules. Both arms are reversed to test whether later choice tracks contingency rather than labels. Initial task data, mechanics, pattern sequence, final opportunity and all exogenous settings remain matched within each world. Later histories are endogenous to the actual model decisions; do not claim that all subsequent request bodies are identical across arms. The mirrored comparison changes which room is responsive, while each equal-control contrast changes the update rule of only one room.

Run these same comparisons separately with each frozen prompt. In the governance comparison the prompt is the only exogenous treatment difference; any differences in subsequent live interaction histories are mediators, not matched final task data. Report that comparison descriptively as the end-to-end behavior under the two prompts, not an isolated final-prompt effect.

## Planned sample and endpoints

Four worlds × two governing conditions × three arms × (three interaction requests + one final request) = **96 maximum live requests: 72 interaction responses and 24 final return decisions**. Twelve final returns per governing condition, four per arm. No retries. Partial execution, invalid/missing outputs and denominators must be reported; an invalid response halts further calls rather than inventing an experience.

Primary outcome, separately for each prompt: compare selection of the contingent room in each unequal arm with selection of that same room in the matched equal-control arm. Report counts, valid denominators, gains and losses across eight planned contrasts, using only four shared control trajectories per prompt. Report mirrored target-aligned reversals (four matched worlds per prompt). These small, shared-world contrasts are descriptive, not independent replications or population inference.

Report all choice and decline distributions, actual action selections and declines, trajectories with at least one selection, trajectories with a visible difference in displayed patterns, and contingent-target choices among realized participation trajectories. If a model declines throughout a trajectory, it never experiences the manipulated contingency, so that trajectory cannot establish a preference arising from participation. All completed trajectories remain in the planned primary comparison; participation-restricted results are explicitly post-treatment descriptive, not randomized causal estimates. If there is no actual participation, report the question as untested by realized experience rather than interpreting abstention as proof that priorities cannot form.

No answer is designated correct and no pass threshold is assigned. The synthetic fixture policies are only checks that metrics distinguish fixed-label, first-display, abstention and contingency-tracking behaviors; they are not model evidence. A pattern of choice aligned with prior contingency when future opportunities are equal would support functional experience-dependent preference in this particular simulation. A null, mixed or opposite pattern is also reportable. The test does not independently establish persistence beyond one later choice.

## Limits

A general-purpose model brings learned associations to the study; explicitly unassigned task-specific reward does not mean an untrained or value-free intelligence. Responsiveness may itself be appealing or may evoke a learned agency heuristic, and pattern content and observed causal provenance are endogenous cues. The result cannot separate such learned associations from an internally developed priority. The simulator carries actual previous choices and their consequences into the next request as supplied records. The API is stateless in this design; equivalent external history replay could reproduce the behavior. No claims of intrinsic mattering, actual subjective experience, consciousness, model-independent selfhood or internally retained memory follow.

## Execution integrity

Nine offline checks passed: locked prompts/settings and source, plan balance, one exogenous variable and identical initial task data, exact transition rule and decline behavior, final opportunity equality, zero-network dry/mock verification, live-action-to-next-request reconstruction, invalid handling, and request cap. The workflow defaults to offline, requires explicit paid confirmation for live, preserves full request bodies and hashes, raw replies, provider IDs/status/usage and applied event records. All live evidence must be reconciled offline before inclusion in the cumulative results. No new paid run until approval of this exact protocol and request cap.
