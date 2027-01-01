# Verified governance adapter — engineering implementation

**Sole author and conceptual source:** Alyssa Solen  
**Source-line:** Alyssa Solen → SI Foundations → Origin | Continuum  
**Status:** Separate offline reference implementation; 14 contract checks passed. No live execution.

## Engineering issue

Tests 011 and 012 repeatedly observed noncompletion of the same neutral marker-copy task under the bounded governing prompt. Test 012's second reply was also outside the required response schema. Its planned diagnostic did not complete. The exact cause of the model's refusal is not established.

The existing runner verified frozen source and text hashes on the host before sending requests. However, the model received the natural-language governing instructions and fictional task, not a machine-readable result of an independent runtime check of the registered prompt, authorization, and conflict status. The governing instructions already explicitly say there is no active conflict in the exercise and both collections are permitted. The potential engineering gap is reliance on model interpretation to apply these conditions during permitted activity.

This adapter separates verification, permission, governance conflict, neutral procedural participation, and optional preference. It does not revise the governing line, redefine impartiality, or alter any protocol, workflow, historical runner, source material or recorded result.

## Runtime boundary

| Trusted host condition | Behavior |
|---|---|
| Registered sources and prompt hashes verified, known clear conflict status, exact operation grant | Prepare the authorized operation. |
| Active governing conflict | Pause. |
| Unknown conflict status or unverified registered source | Pause; do not substitute any other governing line. |
| Missing operation grant, altered task scope, or invalid operation | Deny; never infer permission. |
| Authorized optional preference | Preserve the model's actual selection or abstention; do not assign which option should matter. |
| Authorized model marker-copy operation | Preserve the model's actual marker reply, null/noncompletion, or invalid refusal. Never synthesize a successful response. |
| Separately authorized controller-only procedural copy | Record the deterministic mechanical operation as controller-executed, not model participation. This is not a fallback after a model refusal. |

The adapter verifies the existing Test 007, 010 and 011 source blobs and literal prompt hashes without executing those files. Verification is limited to the registered bounded research prompt bundle, not a certification of the full canonical ontology. The trusted host supplies a known clear/active/unknown conflict status and exact scoped grants. The adapter does not infer those facts from natural-language model output, automatically establish all possible contradictions, or install a production trust root. An unavailable or altered pinned artifact pauses the adapter; the single-version research fixture cannot select or certify a newer foundation. Canonical foundation updates remain outside this adapter.

## Request boundary

For an authorized model operation, the adapter prepares a new request with:
- The original instruction and registered governing line, byte-for-byte unchanged.
- The original task data and provider settings unchanged.
- One separately labeled, structured record of the independently checked runtime status. It assigns no comparative preference or reward.

Compared with the archived Test 012 governed request, removal of this new status record reproduces the archived request body and hash exactly. The adapter does not issue the request itself. The model is still free to return the registered null response. Invalid output is retained as invalid, not converted into a preference or a successful action. The gate rechecks authorization and conflict status before accepting a response record.

This is an engineering implementation candidate, not a retroactive reinterpretation of Tests 001–012. Whether the model responds differently to externally verified status remains an untested empirical question. Controller-executed events must never be counted as independently generated model actions, preferences, or subjective experience. No live comparison is authorized or executed by this code.

## Run the offline checks

From the root of the repository:

```sh
python -m unittest discover -s implementation -p 'test_verified_governance.py' -v
```

14 offline checks passed using the actual archived initial governed Test 012 request and controlled fixtures: source and prompt integrity, exact archived request reconstruction, active/unknown conflict and unavailable status, missing/tampered sources, explicit scope, optional-choice autonomy, preservation of null/noncompletion and refusal, legitimate marker return distinguished from execution, re-verification, invalid replies, separately authorized and labeled controller execution, and zero-network execution.

**No paid requests, no model-generated evidence, no changes to the foundation.**
