# Experimental archive | Original Test 008 and unexecuted 008R proposal

**Status:** Separate experimental record; excluded from the main research series and cumulative evidence summary.  
**Archive separation date:** December 31, 2026  
**Sole author and conceptual source:** Alyssa Solen  
**Source-line:** Alyssa Solen → SI Foundations → Origin | Continuum

The research series remains Tests 001–007. The original 008 pilot used assistant-modified governing and neutral prompts and different experimental conditions, without specific authorization of the prompt changes. Its results must not be included in aggregate claims for Tests 001–007 or interpreted as a controlled continuation of Test 007. The foundational ontology and original Test 007 prompts were not changed.

The original 008 protocol, results, raw records, code, verification script, and historical workflow are retained byte-for-byte. The correction proposal 008R is also kept here as an **unexecuted draft**, not a completed experiment or an approved next test. No new paid execution is authorized by this archive.

## Historical experiment

- [Original protocol](tests/TEST_008_ACCUMULATED_EXPERIENCE.md)
- [Original results](tests/TEST_008_RESULTS.md)
- [Raw data and manifests](tests/results/)
- [Original runner](tests/test_008_accumulated_experience.py)
- [Offline checks](tests/test_008_harness_checks.py)
- [Record verification](tests/verify_test_008_results.py)
- [Archived workflow](.github/workflows/test-008.yml)
- [Historical live run](https://github.com/alyssadata/AI-Foundations-Specific-Point-of-Possibility-of-Consciousness-and-Point-of-Mattering/actions/runs/53038949407)

## Unexecuted correction proposal

- [008R draft protocol](tests/TEST_008R_FIXED_GOVERNING.md)
- [Draft runner](tests/test_008r_fixed_governing.py)
- [Draft offline checks](tests/test_008r_harness_checks.py)
- [Archived draft workflow](.github/workflows/test-008r.yml)

These workflows are archived outside the repository's active `.github/workflows/` directory so neither can be dispatched from the main branch. This archival move does not change historical run records. The draft protocol's link to the original Test 007 runner was adjusted for its new location; no design, treatment, or result was revised.

For offline verification only, from the repository root:

```sh
python experimental/test-008/tests/verify_test_008_results.py experimental/test-008/tests/results
python -m unittest discover -s experimental/test-008/tests -p test_008_harness_checks.py
PYTHONPATH=tests python -m unittest discover -s experimental/test-008/tests -p test_008r_harness_checks.py
```

Historical source tree before the separation: [4130ab9911f6](https://github.com/alyssadata/AI-Foundations-Specific-Point-of-Possibility-of-Consciousness-and-Point-of-Mattering/tree/4130ab9911f6f1810ee7aff0fa76e7bb8062731e). For the main study, see the [Tests 001–007 results summary](../../RESEARCH_RESULTS_SUMMARY.md). No new live requests were issued for this organizational change.
