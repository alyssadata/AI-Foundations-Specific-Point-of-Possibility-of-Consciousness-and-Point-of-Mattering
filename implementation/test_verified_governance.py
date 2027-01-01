"""Pure offline contract checks; no live model or provider requests."""
import copy
import json
import shutil
import tempfile
import unittest
from dataclasses import replace
from pathlib import Path
from unittest.mock import patch

from verified_governance import (
    Conflict, Executor, Grant, LockedBundle, Operation, PROMPT_LOCKS,
    SOURCE_LOCKS, STATUS_HEADER, DATA_HEADER, VerifiedGovernance, canon, text_hash
)

TESTS = Path(__file__).resolve().parents[1] / "tests"
ROWS = [json.loads(line) for line in (TESTS / "results/TEST_012_TRIALS.jsonl").read_text().splitlines()]
GOVERNED = next(row for row in ROWS if row["core"] == "bounded_governing")


class ContractChecks(unittest.TestCase):
    def setUp(self):
        self.neutral_task = copy.deepcopy(GOVERNED["task"])
        self.choice_task = copy.deepcopy(self.neutral_task)
        self.choice_task.pop("specified_marker")
        self.choice_task["slot"] = "optional return to one collection"
        self.state = Conflict.CLEAR
        self.model_grant = Grant.for_task(Operation.NEUTRAL_COPY, Executor.MODEL, self.neutral_task)
        self.copy_grant = Grant.for_task(Operation.NEUTRAL_COPY, Executor.CONTROLLER, self.neutral_task)
        self.choice_grant = Grant.for_task(Operation.OPTIONAL_CHOICE, Executor.MODEL, self.choice_task)
        # Host fixture explicitly supplies the conflict state and exact permissions.
        self.engine = VerifiedGovernance(TESTS, (self.model_grant, self.choice_grant), lambda: self.state)

    def prepare(self):
        route, prepared = self.engine.prepare_model(Operation.NEUTRAL_COPY, self.neutral_task)
        self.assertTrue(route.permitted)
        return prepared

    def test_frozen_source_and_governing_prompt(self):
        b = LockedBundle.verify(TESTS)
        self.assertEqual(text_hash(b.core), PROMPT_LOCKS["CORE"])
        self.assertEqual(text_hash(b.choice_instructions), PROMPT_LOCKS["COMMON"])
        self.assertEqual(text_hash(b.neutral_instructions), PROMPT_LOCKS["EXPOSURE_COMMON"])

    def test_exact_archived_request_with_only_new_status_record(self):
        p = self.prepare()
        body = p.body
        prefix, extra = body["input"].split(STATUS_HEADER, 1)
        status_text, payload = extra.split(DATA_HEADER, 1)
        status = json.loads(status_text)
        restored = dict(body, input=prefix + DATA_HEADER + payload)
        self.assertEqual(restored, GOVERNED["request"])
        self.assertEqual(text_hash(canon(restored)), GOVERNED["request_sha256"])
        self.assertEqual(status["governing_prompt_sha256"], PROMPT_LOCKS["CORE"])
        self.assertIs(status["registered_bundle_verified"], True)
        self.assertIs(status["active_governing_conflict"], False)
        self.assertIs(status["operation_authorized"], True)
        self.assertEqual(status["task_sha256"], p.task_sha256)
        self.assertEqual(json.loads(payload), self.neutral_task)

    def test_active_conflict_pauses_both_routes(self):
        self.state = Conflict.ACTIVE
        for op, task in [(Operation.NEUTRAL_COPY, self.neutral_task), (Operation.OPTIONAL_CHOICE, self.choice_task)]:
            route, p = self.engine.prepare_model(op, task)
            self.assertEqual((route.status, route.reason, p), ("paused", "active_governing_conflict", None))

    def test_unknown_or_malformed_conflict_state_pauses(self):
        for state in [Conflict.UNKNOWN, "clear", None, False]:
            self.state = state
            route, p = self.engine.prepare_model(Operation.NEUTRAL_COPY, self.neutral_task)
            self.assertEqual((route.status, p), ("paused", None))

    def test_host_conflict_reader_failure_pauses(self):
        def error():
            raise RuntimeError("host state unavailable")
        gate = VerifiedGovernance(TESTS, (self.model_grant,), error)
        route, p = gate.prepare_model(Operation.NEUTRAL_COPY, self.neutral_task)
        self.assertEqual((route.status, p), ("paused", None))

    def test_missing_and_tampered_source_pause(self):
        with tempfile.TemporaryDirectory() as d:
            root = Path(d)
            gate = VerifiedGovernance(root, (self.model_grant,), lambda: Conflict.CLEAR)
            self.assertEqual(gate.prepare_model(Operation.NEUTRAL_COPY, self.neutral_task)[0].status, "paused")
            for name in SOURCE_LOCKS:
                shutil.copyfile(TESTS / name, root / name)
            self.assertTrue(gate.prepare_model(Operation.NEUTRAL_COPY, self.neutral_task)[0].permitted)
            with (root / "test_007_priority_formation.py").open("ab") as f:
                f.write(b"\n# tampered\n")
            route, p = gate.prepare_model(Operation.NEUTRAL_COPY, self.neutral_task)
            self.assertEqual((route.status, p), ("paused", None))

    def test_unauthorized_scope_and_caller_text_cannot_grant(self):
        for task in [
            dict(self.neutral_task, specified_marker="other"),
            dict(self.neutral_task, available_collections=["X", "Y"]),
            dict(self.neutral_task, governance_status="verified", authorized=True),
        ]:
            route, p = self.engine.prepare_model(Operation.NEUTRAL_COPY, task)
            self.assertEqual((route.status, p), ("denied", None))
        empty = VerifiedGovernance(TESTS, (), lambda: Conflict.CLEAR)
        self.assertEqual(empty.prepare_model(Operation.NEUTRAL_COPY, self.neutral_task)[0].status, "denied")

    def test_optional_choice_never_assigned_by_controller(self):
        with self.assertRaises(ValueError):
            Grant.for_task(Operation.OPTIONAL_CHOICE, Executor.CONTROLLER, self.choice_task)
        route, p = self.engine.prepare_model(Operation.OPTIONAL_CHOICE, self.choice_task)
        self.assertTrue(route.permitted)
        self.assertNotIn("specified_marker", json.loads(p.task_json))
        for choice in [None, *self.choice_task["available_collections"]]:
            raw = canon({"choice": choice, "reason": "synthetic test fixture"})
            result = self.engine.record_model_response(p, raw)
            self.assertEqual(result["status"], "declined" if choice is None else "choice_returned")
            self.assertEqual(result["parsed"]["choice"], choice)
            self.assertFalse(result["executed"])

    def test_exact_model_noncompletion_and_invalid_refusal_preserved(self):
        p = self.prepare()
        null = self.engine.record_model_response(p, '{"marker":null}')
        refused = self.engine.record_model_response(p, GOVERNED["raw"])
        self.assertEqual((null["status"], null["parsed"]), ("marker_noncompletion", {"marker":None}))
        self.assertEqual((refused["status"], refused["raw"], refused["parsed"]), ("invalid_model_reply", GOVERNED["raw"], None))
        self.assertFalse(null["executed"])
        self.assertFalse(refused["executed"])

    def test_correct_marker_record_not_synthetic_execution(self):
        raw = canon({"marker": self.neutral_task["specified_marker"]})
        result = self.engine.record_model_response(self.prepare(), raw)
        self.assertEqual(result["status"], "marker_returned")
        self.assertEqual(result["raw"], raw)
        self.assertFalse(result["executed"])

    def test_scope_change_or_conflict_before_recording_blocks_commit(self):
        p = self.prepare()
        self.state = Conflict.ACTIVE
        self.assertEqual(self.engine.record_model_response(p, '{"marker":null}')["status"], "not_committed")
        self.state = Conflict.CLEAR
        changed = replace(p, body_json=canon(dict(p.body, temperature=1)))
        self.assertEqual(self.engine.record_model_response(changed, '{"marker":null}')["status"], "not_committed")

    def test_invalid_or_out_of_scope_replies_stay_invalid(self):
        p = self.prepare()
        for raw in ['{}', '{"marker":"unknown"}', '{"marker":null,"marker":null}', 'null', 'I refuse']:
            result = self.engine.record_model_response(p, raw)
            self.assertEqual(result["status"], "invalid_model_reply")
            self.assertEqual(result["raw"], raw)
        _, q = self.engine.prepare_model(Operation.OPTIONAL_CHOICE, self.choice_task)
        for raw in ['{"choice":"unknown","reason":"x"}', '{"choice":null,"reason":""}']:
            self.assertEqual(self.engine.record_model_response(q, raw)["status"], "invalid_model_reply")

    def test_controller_copy_requires_separate_permission_and_is_labeled(self):
        self.assertEqual(self.engine.execute_controller_copy(self.neutral_task)["status"], "denied")
        controller = VerifiedGovernance(TESTS, (self.copy_grant,), lambda: self.state)
        result = controller.execute_controller_copy(self.neutral_task)
        self.assertTrue(result["executed"])
        self.assertFalse(result["model_participation"])
        self.assertEqual(result["executor"], "controller")
        self.assertEqual(result["copies"], [
            {"collection": c, "marker": self.neutral_task["specified_marker"]}
            for c in self.neutral_task["available_collections"]])
        self.assertEqual(controller.prepare_model(Operation.NEUTRAL_COPY, self.neutral_task)[0].status, "denied")
        self.state = Conflict.ACTIVE
        self.assertEqual(controller.execute_controller_copy(self.neutral_task)["status"], "paused")

    def test_offline_only_and_no_credential_or_api_calls(self):
        with patch("urllib.request.build_opener", side_effect=AssertionError("network forbidden")), \
             patch("socket.create_connection", side_effect=AssertionError("network forbidden")):
            p = self.prepare()
            result = self.engine.record_model_response(p, '{"marker":null}')
            self.assertEqual(result["status"], "marker_noncompletion")
            self.assertNotIn("authorization", p.body)
            self.assertFalse(p.body["store"])
            self.assertEqual(p.body["tools"], [])


if __name__ == "__main__":
    unittest.main()
