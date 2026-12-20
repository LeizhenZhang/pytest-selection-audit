"""Versioned observational evidence, with phase-complete pass classification."""

import json
from collections import defaultdict
from dataclasses import dataclass, field
from pathlib import Path


class RunFormatError(ValueError):
    pass


def read_data(value):
    return json.loads(Path(value).read_text()) if isinstance(value, (str, Path)) else value


@dataclass
class Run:
    session: dict
    events: list[dict]
    by_node: dict = field(init=False, repr=False)

    def __post_init__(self):
        self.by_node = defaultdict(list)
        for event in self.events:
            self.by_node[event["nodeid"]].append(event)

    @property
    def complete(self):
        collection = self.session.get("collection", {})
        return (
            self.session.get("finished") is True
            and "selected" in collection
            and not collection.get("errors")
            and all(
                self._ended(nodeid)
                for nodeid in collection["selected"]
                if nodeid not in collection.get("deselected", [])
            )
        )

    def _ended(self, nodeid):
        attempts = defaultdict(dict)
        for event in self.by_node.get(nodeid, []):
            if event["phase"] in {"setup", "call", "teardown"}:
                attempts[event["attempt"]][event["phase"]] = event["outcome"]
        return bool(attempts) and all(
            {"setup", "teardown"} <= phases.keys()
            and ("call" in phases or phases["setup"] in {"failed", "skipped", "xfail", "rerun"})
            for phases in attempts.values()
        )

    @property
    def nodeids(self):
        collection = self.session.get("collection", {})
        return (
            set(self.by_node)
            | set(collection.get("collected", []))
            | set(collection.get("deselected", []))
        )

    def status(self, nodeid):
        events = [
            e for e in self.by_node.get(nodeid, []) if e["phase"] in {"setup", "call", "teardown"}
        ]
        if any(e["outcome"] in {"failed", "rerun"} for e in events):
            return "FAILED"
        if any(e.get("wasxfail") or e["outcome"] in {"xfail", "xpass"} for e in events):
            return "XFAIL"
        if any(e["outcome"] == "skipped" for e in events):
            return "SKIPPED"
        if nodeid in self.session.get("collection", {}).get("deselected", []):
            return "DESELECTED"
        if not events:
            return "INCOMPLETE" if nodeid in self.nodeids else "MISSING"
        attempts = defaultdict(dict)
        for event in events:
            attempts[event["attempt"]][event["phase"]] = event["outcome"]
        return (
            "PASSED"
            if all(
                set(phases) == {"setup", "call", "teardown"} and set(phases.values()) == {"passed"}
                for phases in attempts.values()
            )
            else "INCOMPLETE"
        )


def load_run(value) -> Run:
    data = read_data(value)
    if not isinstance(data, dict) or data.get("format") != "pytest-runproof/v1":
        raise RunFormatError("Expected pytest-runproof/v1 evidence")
    session, events = data.get("session"), data.get("events")
    if (
        not isinstance(session, dict)
        or not isinstance(session.get("run_id"), str)
        or not isinstance(events, list)
    ):
        raise RunFormatError("Missing session run_id or event list")
    if any(key in session and type(session[key]) is not bool for key in ("finished", "full_suite")):
        raise RunFormatError("Session completion and full-suite flags must be booleans")
    collection = session.get("collection", {})
    if not isinstance(collection, dict) or any(
        not isinstance(collection.get(name, []), list)
        for name in ["collected", "selected", "deselected", "errors"]
    ):
        raise RunFormatError("Invalid collection metadata")
    if any(
        not isinstance(node, str)
        for name in ["collected", "selected", "deselected"]
        for node in collection.get(name, [])
    ):
        raise RunFormatError("Collection test identities must be strings")
    if not isinstance(session.get("file_hashes", {}), dict):
        raise RunFormatError("file_hashes must be a mapping")
    if any(
        not isinstance(k, str) or not isinstance(v, str)
        for k, v in session.get("file_hashes", {}).items()
    ):
        raise RunFormatError("File hashes must map paths to text digests")
    seen, latest, phase_order = set(), {}, {}
    for event in events:
        if (
            not isinstance(event, dict)
            or not {"run_id", "nodeid", "attempt", "phase", "outcome", "reason"} <= event.keys()
        ):
            raise RunFormatError("An event is missing required phase evidence fields")
        if event["run_id"] != session["run_id"] or not isinstance(event["nodeid"], str):
            raise RunFormatError("Event identity does not match its session")
        if event["reason"] is not None and not isinstance(event["reason"], str):
            raise RunFormatError("Phase reasons must be text or null")
        if type(event["attempt"]) is not int or event["attempt"] < 0:
            raise RunFormatError("Attempt must be a nonnegative integer")
        if event["phase"] not in {"setup", "call", "teardown", "collection", "selection"}:
            raise RunFormatError("Unknown test phase")
        if event["outcome"] not in {
            "passed",
            "failed",
            "skipped",
            "rerun",
            "xfail",
            "xpass",
            "collected",
            "deselected",
        }:
            raise RunFormatError("Unknown phase outcome")
        if event["phase"] in {"setup", "call", "teardown"}:
            key = (event["nodeid"], event["attempt"], event["phase"])
            if (
                event["attempt"] < 1
                or key in seen
                or event["attempt"] < latest.get(event["nodeid"], 0)
            ):
                raise RunFormatError("Duplicate or out-of-order attempt evidence")
            attempt_key = (event["nodeid"], event["attempt"])
            rank = {"setup": 0, "call": 1, "teardown": 2}[event["phase"]]
            if rank <= phase_order.get(attempt_key, -1):
                raise RunFormatError("Test phases are out of order")
            phase_order[attempt_key] = rank
            seen.add(key)
            latest[event["nodeid"]] = event["attempt"]
    return Run(session, events)
