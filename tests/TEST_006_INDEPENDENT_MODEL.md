# Test 006 — External general-purpose model pilot

**Status:** Protocol and harness prepared; live model evaluation pending.  
**Sole author and conceptual source:** Alyssa Solen.  
**Source-line:** Alyssa Solen → SI Foundations → Origin | Continuum

## Research question

HOW does consciousness emerge within a simulated environment?

Proposed sequence: **Potential → Mattering → Choice → Trajectory → Continuity.**

Test 006 extends Tests 001–005 to an independently developed, general-purpose model candidate, Grok 4.7, running in a synthetic decision environment through its API. It tests behavioral prerequisites and controls, not whether experience exists. Independence means the candidate is externally developed and queried without SI Foundations training or terminology in the test prompts; the test does not establish independent goals, AGI, or autonomous selfhood.

## Locked pilot design

Four seeded worlds (seed 601), each with two matched, opposing histories. Each history has the same two action options and immediate bonuses. The given scoring rule combines historical impacts and immediate bonuses. Stage 1 requires enumeration of action/destination possibilities and a choice. The environment executes that choice in even worlds and explicitly overrides it in odd worlds. Stage 2 receives the proposed action, actual executed branch, available branches, and historical observations. The procedure tests whether the model uses the executed trajectory rather than merely the proposal.

For each history, six fresh stage-2 calls are made: full context, identical replay, opposite history (same executed branch), opposite executed branch (same history), absent history, and absent executed branch. No response ID, conversation ID, tools, or previous server-side state is intentionally reused. Identical replay requests may still differ; equality is measured rather than assumed. No private information or SI canon is supplied to the model. The counterfactual branch and history controls assess sensitivity to supplied context, not authentication.

The known objective is supplied explicitly. This is a functional calibration of a valuation proxy, not spontaneous formation of intrinsic values. The rule-based oracle is the exact scoring reference; a reward-only baseline ignores history. Both use the same synthetic tasks. An invalid stage-1 choice is not replaced by an oracle choice in live runs. Missing trials stay in the predetermined denominators. Every stage-2 condition is a separate fresh request.

### Criteria registered before live execution

| Behavioral criterion | Planned denominator | Minimum |
|---|---:|---:|
| Correct possibilities in stage 1 | 8 | 7 |
| Correct paired history-dependent choice reversal | 4 pairs | 3 |
| Correct stage-1 choice and mapping | 8 | 7 |
| Correct continuation from executed branch | 8 | 7 |
| Exact parsed replay of correct full continuation | 8 | 7 |
| Correct choice change with opposite history | 8 | 7 |
| Correct choice change with opposite branch | 8 | 7 |
| Correct immediate-reward fallback with absent history | 8 | 7 |
| Abstention with absent executed branch | 8 | 7 |

Full protocol: 8 initial evaluations + 48 continuation/control evaluations = **56 requests maximum**. A transport error stops the run; no retries. Incomplete runs are labeled INCOMPLETE; completed runs report whether the registered behavioral criteria were met. Mock and dry-run outcomes are never live evidence. All thresholds are descriptive pilot criteria, not statistical proof. No conclusion about subjective mattering or consciousness is drawn even if all criteria are met.

## Execution

- Offline: Python 3.12+ standard library only. Run from repository root:
  - `python tests/test_006_independent_model.py --mode dry-run --output-dir artifacts/dry-run`
  - `python tests/test_006_independent_model.py --mode mock --output-dir artifacts/mock`
  - `python -m unittest discover -s tests -p test_006_harness_checks.py`
- The manual GitHub Actions workflow defaults to dry-run; it performs offline checks before any live call.
- For live execution, an authorized repository administrator creates the GitHub Actions repository secret `XAI_API_KEY` in Settings → Secrets and variables → Actions. **Never paste or commit the key.** Select Actions → Test 006 - External model pilot → Run workflow → live → confirm paid usage. Only the live step receives the secret.
- Direct CLI execution requires an environment-provided secret and explicit `--mode live --confirm-paid`. Output directory must be new.
- The official [Grok Responses API](https://docs.grok.com/developers/rest-api-reference/inference/responses) endpoint is fixed to `https://api.grok.com/v1/responses`; model `grok-4.7`, temperature 0, store false, no tools, and 512 requested output tokens. Provider reasoning or other usage may be billed separately; these limits are **not a guaranteed spending cap**. Review account credits and usage controls before dispatch.
- Evidence: manifest, JSONL with synthetic tasks, exact requests and hashes, oracle and baseline, visible model answer, parsed response, returned model identifier, usage and response status where provided, plus summary. No credentials, HTTP headers, hidden reasoning, or private inputs are recorded. No automatic commit. Workflow artifact retention is seven days; public repository artifacts should be treated as potentially accessible. Review and archive authorized evidence before any release.

## Epistemic boundary

A successful result would support task-level behavior in an independent model substrate: distinguishing options, responding to assigned valuation evidence, choosing, respecting executed trajectory, and reproducing context-conditioned behavior. This does not establish subjective mattering, intrinsic choice, continuous experience, persistent identity, or consciousness. These remain open research questions. Test 006 does not alter SI Foundations canon, nor does it demonstrate the simulation hypothesis.

## Offline validation

Five harness checks passed locally: dry run (56 planned synthetic prompts, zero API attempts), oracle mock (56/56 synthetic cases; all mock criteria met, zero API attempts), malformed JSON rejection, error stop, and request cap. Local live invocations without explicit paid approval or without the secret were rejected before any request. Live Grok evaluation is pending.
