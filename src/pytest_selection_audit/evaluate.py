"""Offline membership comparison with explicit completeness requirements."""

import json
import math
from dataclasses import asdict, dataclass

from .evidence import RunFormatError, load_run


def _ratio(numerator=0, denominator=0):
    return {
        "numerator": numerator,
        "denominator": denominator,
        "value": numerator / denominator if denominator else None,
    }


def _metrics():
    return {
        name: _ratio()
        for name in [
            "regression_detection_recall",
            "missed_regression_rate",
            "test_selection_precision",
            "estimated_execution_savings",
            "false_confidence_rate",
        ]
    }


@dataclass
class SelectionReport:
    status: str
    metrics: dict
    regressions: list[str] | None
    missed_regressions: list[str] | None
    baseline_failures: list[str]
    incomparable_tests: dict[str, str]
    issues: list[str]
    measured_wall_seconds: dict
    assumptions: tuple[str, ...] = (
        "Fixed collection, revisions and declared environment",
        "Stable test outcomes and no order-dependent effects",
        "Duration sums estimate execution work, separately from measured wall time",
    )

    def to_dict(self):
        return asdict(self)

    def to_json(self):
        return json.dumps(self.to_dict(), indent=2, allow_nan=False)


def _work(run, nodeid):
    events = [e for e in run.by_node.get(nodeid, []) if e["phase"] in {"setup", "call", "teardown"}]
    if not events or any(
        type(e.get("duration")) not in {int, float}
        or not math.isfinite(e["duration"])
        or e["duration"] < 0
        for e in events
    ):
        return None
    return sum(e["duration"] for e in events)


def evaluate(*, selected_tests, full_results, baseline, selected_results=None) -> SelectionReport:
    metrics, issues, incomparable = _metrics(), [], {}
    wall = {"full": None, "selected": None}
    if full_results is None or baseline is None:
        return SelectionReport(
            "INSUFFICIENT_EVIDENCE",
            metrics,
            None,
            None,
            [],
            {},
            ["Complete baseline and full-suite evidence are required"],
            wall,
        )
    try:
        old, full = load_run(baseline), load_run(full_results)
        selection = (
            selected_tests.get("nodeids", [])
            if isinstance(selected_tests, dict)
            else list(selected_tests)
        )
        if not all(isinstance(nodeid, str) for nodeid in selection):
            raise RunFormatError("Selection IDs must be strings")
        selected = set(selection)
    except (RunFormatError, OSError, ValueError, TypeError) as exc:
        return SelectionReport("FORMAT_ERROR", metrics, None, None, [], {}, [str(exc)], wall)
    old_states = {node: old.status(node) for node in old.nodeids}
    states = {node: full.status(node) for node in full.nodeids}
    baseline_failures = sorted(k for k, state in old_states.items() if state == "FAILED")
    if (
        not old.complete
        or not full.complete
        or old.session.get("full_suite") is not True
        or full.session.get("full_suite") is not True
    ):
        issues.append("Complete full-suite declarations and phase evidence are missing")
    for run in (old, full):
        collection = run.session.get("collection", {})
        if set(collection.get("selected", [])) != set(
            collection.get("collected", [])
        ) or collection.get("deselected"):
            issues.append("A declared full suite contains unselected tests")
    if old.nodeids != full.nodeids:
        issues.append("Baseline and full-suite collections differ")
    if (
        not old.session.get("revision")
        or not full.session.get("revision")
        or full.session.get("baseline_revision") != old.session["revision"]
    ):
        issues.append("Full-suite revision or its baseline identity is missing or mismatched")
    if old.session.get("environment") is None or old.session.get("environment") != full.session.get(
        "environment"
    ):
        issues.append("Environment identity is missing or mismatched")
    if isinstance(selected_tests, dict) and (
        selected_tests.get("revision", full.session["revision"]) != full.session["revision"]
        or selected_tests.get("environment", full.session["environment"])
        != full.session["environment"]
    ):
        issues.append("Selection metadata does not match the full run")
    if issues:
        return SelectionReport(
            "INSUFFICIENT_EVIDENCE", metrics, None, None, baseline_failures, {}, issues, wall
        )
    comparable = {
        node
        for node in old.nodeids
        if old_states[node] in {"PASSED", "FAILED"} and states[node] in {"PASSED", "FAILED"}
    }
    for node in old.nodeids - comparable:
        incomparable[node] = f"Baseline {old_states[node]}, full {states[node]}"
    for node in selected - comparable:
        incomparable.setdefault(node, "Selection is outside comparable baseline/full evidence")
    regressions = {
        node for node in comparable if old_states[node] == "PASSED" and states[node] == "FAILED"
    }
    selection_scope = selected & comparable
    detected = regressions & selection_scope
    missed = regressions - selection_scope
    metrics["regression_detection_recall"] = _ratio(len(detected), len(regressions))
    metrics["missed_regression_rate"] = _ratio(len(missed), len(regressions))
    metrics["test_selection_precision"] = _ratio(len(detected), len(selection_scope))
    work = {node: _work(full, node) for node in full.nodeids}
    if all(value is not None for value in work.values()) and not selected - full.nodeids:
        total = sum(work.values())
        selected_work = sum(work[node] for node in selected)
        metrics["estimated_execution_savings"] = _ratio(total - selected_work, total)
    else:
        issues.append("Duration-based work estimate has missing or out-of-scope inputs")
    wall["full"] = full.session.get("elapsed_seconds")
    if selected_results is not None:
        try:
            observed = load_run(selected_results)
            actual_selection = set(observed.session.get("collection", {}).get("selected", []))
            same_context = (
                observed.session.get("revision") == full.session["revision"]
                and observed.session.get("environment") == full.session["environment"]
            )
            if not observed.complete or not same_context or actual_selection != selected:
                issues.append("Observed selection run is incomplete or mismatched")
            elif any(observed.status(node) != states[node] for node in selected):
                issues.append(
                    "Observed selected outcomes differ from full outcomes; stability is unverified"
                )
            elif selected and all(observed.status(node) == "PASSED" for node in selected):
                metrics["false_confidence_rate"] = _ratio(int(bool(regressions)), 1)
            wall["selected"] = observed.session.get("elapsed_seconds")
        except (RunFormatError, OSError, ValueError, TypeError) as exc:
            issues.append(f"Observed selection evidence unavailable: {exc}")
    if not selected:
        issues.append("Empty selection provides no executed selection evidence")
    status = (
        "INSUFFICIENT_EVIDENCE" if not selected else "PARTIAL" if issues or incomparable else "OK"
    )
    return SelectionReport(
        status,
        metrics,
        sorted(regressions),
        sorted(missed),
        baseline_failures,
        incomparable,
        issues,
        wall,
    )
