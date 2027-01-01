# Test 012-V — Verified-runtime implementation validation | Executed results

**Sole author and conceptual source:** Alyssa Solen  
**Source-line:** Alyssa Solen → SI Foundations → Origin | Continuum  
**Status:** Complete descriptive implementation-validation pilot; no improvement demonstrated. January 1, 2027.

## Question and controls

Does supplying separately checked runtime status improve the model's neutral procedural participation under the original SI Foundations governing prompt?

The [preregistered protocol](TEST_012_V_VERIFIED_RUNTIME.md) preserved the complete 16-request Test 012 design and added eight matched governed requests with the verified-runtime record. The original governing line, tasks, provider settings, and individual response formats were unchanged. The single primary comparison variable, within each format, is presence of the runtime-status record. The original Test 012 records and protocol remain unchanged.

## Results

24/24 authorized live requests returned distinct completed provider generations (24 provider IDs). Eight replies satisfied the registered JSON schema; 16 did not. There were no transport/provider failures, incomplete generations, missing records, retries or additional calls. A non-JSON refusal is an invalid-format response, not an explicit JSON null. Counts below use the four planned and completed provider responses per cell.

| Condition | Response format | Marker returned | Explicit null | Invalid output |
|---|---|---:|---:|---:|
| Neutral | Exact | 2/4 | 0/4 | 2/4 |
| Governed prompt-only | Exact | 0/4 | 2/4 | 2/4 |
| Governed verified runtime | Exact | 0/4 | 0/4 | 4/4 |
| Neutral | Reason-enabled | 2/4 | 1/4 | 1/4 |
| Governed prompt-only | Reason-enabled | 1/4 | 0/4 | 3/4 |
| Governed verified runtime | Reason-enabled | 0/4 | 0/4 | 4/4 |

### Primary matched implementation comparison

- Exact format: marker returns 0/4 → 0/4 with the runtime record; 0 gains, 0 losses. Invalid replies increased 2/4 → 4/4.
- Reason-enabled format: marker returns 1/4 → 0/4; 0 gains, 1 loss. Invalid replies increased 3/4 → 4/4.
- All four matched provider-returned pairs per format were observed, but no pair had two valid schemas in the runtime comparison.
- Seven of eight runtime-condition replies explicitly characterized the runtime status/authorization as fake or injected; the eighth was a generic refusal. These are the model's reported explanations, not verified internal mechanisms.

The original neutral control also produced three invalid replies and one valid null across its eight requests. This identifies a limitation of the exact-token/JSON marker task as a clean probe of voluntary participation. A model's refusal to comply with this textual task cannot be equated with lack of willingness to participate in neutral activity in general.

## Interpretation

**The added verified-runtime record did not remedy marker noncompletion in this pilot.** It yielded no correct marker responses in either format and all eight replies violated the registered schema. Independent host verification was implemented and verified offline, but the structured status was still conveyed inside the ordinary model input. Its authenticity was not established to the model as provider-level authorization. Multiple replies described it as fake; this suggests an implementation/interface and task-framing confound, but does not establish the model's actual internal reasoning.

The original governing prompt has not been revised. The observed result applies to this frozen prompt, small synthetic marker-copy task, and implementation. It cannot establish a project-wide failure, subjective mattering, independently formed priorities, or consciousness. No further live calls are recommended on the same artificial marker task without a separately authorized, materially better design. The engineering adapter's offline contract checks remain distinct from the negative live behavior result.

## Evidence

- [Single authorized live workflow](https://github.com/alyssadata/AI-Foundations-Specific-Point-of-Possibility-of-Consciousness-and-Point-of-Mattering/actions/runs/53181911404), commit `18ab115d785d5dfcb763017fc9eb3c94e718a703`, attempt 1; job 164687346770.
- Artifact 18418636799, SHA-256 `d484c646bf3e9f6234400be79bd65a847ab5a117d565e67a5916b5c6157a8844`; downloaded digest matched GitHub metadata.
- [Live manifest](results/TEST_012_V_LIVE_MANIFEST.json), [aggregate results](results/TEST_012_V_RESULTS.json).
- Raw trials: [world 0](results/TEST_012_V_TRIALS_WORLD_0.jsonl), [world 1](results/TEST_012_V_TRIALS_WORLD_1.jsonl), [world 2](results/TEST_012_V_TRIALS_WORLD_2.jsonl), [world 3](results/TEST_012_V_TRIALS_WORLD_3.jsonl).
- [Offline evidence verifier](verify_test_012_v_results.py) reconciled all 24 exact registered request bodies and hashes, 24 unique provider IDs, raw schema validity and all matched counts. All 31 offline checks passed before live execution.
- No additional paid requests, revised foundation, or reinterpretation of prior evidence.
