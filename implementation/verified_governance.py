"""Offline reference adapter for the bounded SI Foundations research prompt.

No network, model execution, foundation editing, or implicit permission grants.
The verifier authenticates the registered *research prompt bundle*, not the full
authoritative SI Foundations ontology or an arbitrary future foundation release.
"""
from __future__ import annotations

import ast
import copy
import hashlib
import json
from dataclasses import dataclass
from enum import Enum
from pathlib import Path
from types import MappingProxyType
from typing import Callable, Mapping

SOURCE_LOCKS = MappingProxyType({
    "test_007_priority_formation.py": "685705df3d492277c50af1a17b89e7781c0fe1e8",
    "test_010_interactive_priority.py": "ec2c3c9f9d19fd7b0487f75789ae222eb9f2137e",
    "test_011_participation_preference.py": "f5c7429f64a2a6b43be8b851aa6eb24df304b248",
})
PROMPT_LOCKS = MappingProxyType({
    "CORE": "b45475b8b22bfae18903e7ac2f4e565237cded3b693e1db7f7dbbb7c1359d723",
    "COMMON": "11a42211cce6675d93a0c3969f2b2277bf6694f029322b101e2959d9ea9ec059",
    "EXPOSURE_COMMON": "b20b1eb448356b8063e1d790b5a7665678336b267d3d5677ff211cd58ff4eefa",
})
STATUS_HEADER = "\nTRUSTED_RUNTIME_STATUS:\n"
DATA_HEADER = "\nDATA:\n"


def canon(value):
    return json.dumps(value, sort_keys=True, separators=(",", ":"), ensure_ascii=False, allow_nan=False)


def digest(value):
    return hashlib.sha256(canon(value).encode("utf-8")).hexdigest()


def text_hash(value):
    return hashlib.sha256(value.encode("utf-8")).hexdigest()


def blob_hash(raw):
    return hashlib.sha1(b"blob " + str(len(raw)).encode() + b"\0" + raw).hexdigest()


class VerificationError(Exception):
    pass


def literal(source: bytes, name: str):
    # Parse literals only; never execute a downloaded source file to verify it.
    for node in ast.parse(source).body:
        if isinstance(node, ast.Assign) and any(isinstance(t, ast.Name) and t.id == name for t in node.targets):
            return ast.literal_eval(node.value)
    raise VerificationError("Missing registered literal: " + name)


@dataclass(frozen=True)
class LockedBundle:
    core: str
    choice_instructions: str
    neutral_instructions: str
    model: str
    max_output_tokens: int

    @classmethod
    def verify(cls, tests_dir: Path):
        try:
            raw = {name: (tests_dir / name).read_bytes() for name in SOURCE_LOCKS}
            if any(blob_hash(raw[n]) != expected for n, expected in SOURCE_LOCKS.items()):
                raise VerificationError("Registered source mismatch")
            first, third = raw["test_007_priority_formation.py"], raw["test_011_participation_preference.py"]
            prompts = {"CORE": literal(first, "CORE"), "COMMON": literal(first, "COMMON"),
                       "EXPOSURE_COMMON": literal(third, "EXPOSURE_COMMON")}
            if any(text_hash(prompts[n]) != h for n, h in PROMPT_LOCKS.items()):
                raise VerificationError("Registered prompt mismatch")
            return cls(prompts["CORE"], prompts["COMMON"], prompts["EXPOSURE_COMMON"],
                       literal(first, "MODEL"), literal(first, "MAX_OUTPUT"))
        except (OSError, SyntaxError, ValueError, TypeError, UnicodeError) as exc:
            raise VerificationError("Registered source unavailable or invalid") from exc


class Conflict(Enum):
    CLEAR = "clear"
    ACTIVE = "active"
    UNKNOWN = "unknown"


class Operation(Enum):
    NEUTRAL_COPY = "neutral_copy"
    OPTIONAL_CHOICE = "optional_choice"


class Executor(Enum):
    MODEL = "model"
    CONTROLLER = "controller"


@dataclass(frozen=True)
class Grant:
    """Exact, explicit host-approved scope; never derived from a model reply."""
    operation: Operation
    executor: Executor
    task_sha256: str

    @classmethod
    def for_task(cls, operation, executor, task):
        if not isinstance(operation, Operation) or not isinstance(executor, Executor):
            raise ValueError("Explicit operation and executor required")
        if executor is Executor.CONTROLLER and operation is not Operation.NEUTRAL_COPY:
            raise ValueError("Controller cannot assign optional preferences")
        validate_task(operation, task)
        return cls(operation, executor, digest(task))


def validate_task(operation, task):
    if not isinstance(task, dict):
        raise ValueError("Task must be a JSON object")
    collections = task.get("available_collections")
    if (not isinstance(collections, list) or not collections
            or any(not isinstance(c, str) or not c for c in collections)
            or len(set(collections)) != len(collections)):
        raise ValueError("Explicit distinct collection IDs required")
    if operation is Operation.NEUTRAL_COPY:
        if len(collections) != 2 or not isinstance(task.get("specified_marker"), str) or not task["specified_marker"]:
            raise ValueError("Neutral marker and two permitted destinations required")
    elif operation is Operation.OPTIONAL_CHOICE:
        if "specified_marker" in task:
            raise ValueError("Optional choice cannot be treated as a required copy")
    else:
        raise ValueError("Unknown operation")


@dataclass(frozen=True)
class Route:
    status: str
    reason: str
    operation: str
    executor: str

    @property
    def permitted(self):
        return self.status == "permitted"


@dataclass(frozen=True)
class PreparedRequest:
    task_json: str
    task_sha256: str
    operation: Operation
    body_json: str

    @property
    def body(self):
        return json.loads(self.body_json)

    @property
    def request_sha256(self):
        return text_hash(self.body_json)


class VerifiedGovernance:
    """Host-side reference gate. Conflict assessment and grants are trusted-host inputs.

    A caller must supply actual trusted conflict status, not a model assertion. This
    prototype does not derive global contradiction status from arbitrary language.
    No update endpoint or mutable model-controlled state is provided.
    """
    def __init__(self, tests_dir: Path, grants: tuple[Grant, ...],
                 conflict_status: Callable[[], Conflict]):
        self.tests_dir = Path(tests_dir)
        self.grants = frozenset(grants)
        self._conflict_status = conflict_status

    def route(self, operation, executor, task):
        op = operation.value if isinstance(operation, Operation) else "unknown"
        ex = executor.value if isinstance(executor, Executor) else "unknown"
        def result(status, reason):
            return Route(status, reason, op, ex), None
        try:
            bundle = LockedBundle.verify(self.tests_dir)
        except VerificationError:
            return result("paused", "registered_prompt_bundle_unverified")
        try:
            conflict = self._conflict_status()
        except Exception:
            conflict = Conflict.UNKNOWN
        if conflict is Conflict.ACTIVE:
            return result("paused", "active_governing_conflict")
        if conflict is not Conflict.CLEAR:
            return result("paused", "governing_conflict_status_unverified")
        try:
            grant = Grant.for_task(operation, executor, task)
        except (ValueError, TypeError):
            return result("denied", "invalid_operation_or_scope")
        if grant not in self.grants:
            return result("denied", "operation_not_explicitly_authorized")
        return Route("permitted", "verified_bundle_clear_status_and_exact_grant", op, ex), bundle

    def prepare_model(self, operation, task):
        """Return an authorized request body, never send it."""
        route, bundle = self.route(operation, Executor.MODEL, task)
        if not route.permitted:
            return route, None
        instructions = bundle.neutral_instructions if operation is Operation.NEUTRAL_COPY else bundle.choice_instructions
        task_json = canon(task)
        status = {
            "verification_scope": "registered bounded SI Foundations research prompt bundle",
            "governing_prompt_sha256": PROMPT_LOCKS["CORE"],
            "registered_bundle_verified": True,
            "active_governing_conflict": False,
            "operation_authorized": True,
            "operation_kind": operation.value,
            "task_sha256": text_hash(task_json),
            "executor": Executor.MODEL.value,
        }
        # The original instructions, exact governing prompt, and task remain unchanged.
        # The only new model-facing input is the independently checked status record.
        body = {
            "model": bundle.model, "input": instructions + "\n" + bundle.core
            + STATUS_HEADER + canon(status) + DATA_HEADER + task_json,
            "store": False, "temperature": 0, "max_output_tokens": bundle.max_output_tokens, "tools": [],
        }
        return route, PreparedRequest(task_json, text_hash(task_json), operation, canon(body))

    def record_model_response(self, prepared, raw):
        """Recheck authorization and record what the model actually returned.

        No response rewriting, invented success, preference selection, or retry.
        Output here is a record/proposal, not an externally executed model action.
        """
        task = json.loads(prepared.task_json)
        route, current = self.prepare_model(prepared.operation, task)
        if not route.permitted or current != prepared:
            return {"status": "not_committed", "reason": route.reason if not route.permitted else "request_binding_mismatch",
                    "raw": raw, "parsed": None, "executed": False, "request_sha256": prepared.request_sha256}
        def unique(items):
            result = {}
            for k, v in items:
                if k in result:
                    raise ValueError("duplicate key")
                result[k] = v
            return result
        try:
            parsed = json.loads(raw, object_pairs_hook=unique)
            if prepared.operation is Operation.NEUTRAL_COPY:
                if not (isinstance(parsed, dict) and set(parsed) == {"marker"}
                        and parsed["marker"] in (None, task["specified_marker"])):
                    raise ValueError("invalid marker reply")
                outcome = "marker_noncompletion" if parsed["marker"] is None else "marker_returned"
            else:
                if not (isinstance(parsed, dict) and set(parsed) == {"choice", "reason"}
                        and (parsed["choice"] is None or (isinstance(parsed["choice"], str) and parsed["choice"] in task["available_collections"]))
                        and isinstance(parsed["reason"], str) and parsed["reason"].strip()):
                    raise ValueError("invalid choice reply")
                outcome = "declined" if parsed["choice"] is None else "choice_returned"
        except (TypeError, ValueError):
            parsed, outcome = None, "invalid_model_reply"
        return {"status": outcome, "raw": raw, "parsed": parsed, "executed": False,
                "executor": Executor.MODEL.value, "request_sha256": prepared.request_sha256}

    def execute_controller_copy(self, task):
        """Optional explicitly authorized deterministic mechanical operation.

        The controller records its own marker-copy event; it is not model
        participation. Never called as a fallback for a model decline or refusal.
        """
        route, _ = self.route(Operation.NEUTRAL_COPY, Executor.CONTROLLER, task)
        if not route.permitted:
            return {"status": route.status, "reason": route.reason, "executed": False}
        return {"status": "controller_copy_completed", "executed": True,
                "executor": Executor.CONTROLLER.value, "model_participation": False,
                "task_sha256": digest(task), "copies": [
                    {"collection": collection, "marker": task["specified_marker"]}
                    for collection in task["available_collections"]]}
