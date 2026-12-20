import copy

from pytest_selection_audit import evaluate


def evidence(states, *, revision="head", baseline_revision="base", full=True, environment="same"):
    return {
        "format": "pytest-runproof/v1",
        "session": {
            "run_id": revision,
            "revision": revision,
            "baseline_revision": baseline_revision,
            "environment": environment,
            "finished": True,
            "full_suite": full,
            "elapsed_seconds": 1.0,
            "collection": {
                "collected": list(states),
                "selected": list(states),
                "deselected": [],
                "errors": [],
            },
        },
        "events": [
            {
                "run_id": revision,
                "nodeid": name,
                "attempt": 1,
                "phase": phase,
                "outcome": outcome if phase == "call" else "passed",
                "reason": None,
                "duration": 0.1,
            }
            for name, outcome in states.items()
            for phase in ["setup", "call", "teardown"]
        ],
    }


def runs():
    return evidence({name: "passed" for name in "ABCD"}, revision="base"), evidence(
        {"A": "failed", "B": "passed", "C": "failed", "D": "passed"}
    )


def test_recall_misses_precision_and_work_estimate():
    baseline, full = runs()
    report = evaluate(selected_tests=["A", "B"], full_results=full, baseline=baseline)
    assert report.metrics["regression_detection_recall"]["value"] == 0.5
    assert report.metrics["missed_regression_rate"]["value"] == 0.5
    assert report.metrics["test_selection_precision"]["value"] == 0.5
    assert report.metrics["estimated_execution_savings"]["value"] == 0.5
    assert report.missed_regressions == ["C"]
    assert report.metrics["false_confidence_rate"]["value"] is None
    assert (
        evaluate(selected_tests=["A", "C"], full_results=full, baseline=baseline).metrics[
            "regression_detection_recall"
        ]["value"]
        == 1
    )


def test_preexisting_failures_and_zero_denominators():
    baseline, full = runs()
    for event in baseline["events"]:
        if event["nodeid"] == "D" and event["phase"] == "call":
            event["outcome"] = "failed"
    for event in full["events"]:
        if event["nodeid"] == "D" and event["phase"] == "call":
            event["outcome"] = "failed"
    report = evaluate(selected_tests=["A", "D"], full_results=full, baseline=baseline)
    assert report.baseline_failures == ["D"]
    assert report.regressions == ["A", "C"]
    same = evidence({"A": "passed"})
    result = evaluate(
        selected_tests=["A"], full_results=same, baseline=evidence({"A": "passed"}, revision="base")
    )
    assert result.metrics["regression_detection_recall"]["value"] is None


def test_missing_full_suite_empty_selection_and_wrong_context():
    baseline, full = runs()
    assert (
        evaluate(selected_tests=["A"], full_results=None, baseline=baseline).status
        == "INSUFFICIENT_EVIDENCE"
    )
    assert (
        evaluate(selected_tests=[], full_results=full, baseline=baseline).status
        == "INSUFFICIENT_EVIDENCE"
    )
    for key, value in [("environment", "different"), ("baseline_revision", "wrong")]:
        changed = copy.deepcopy(full)
        changed["session"][key] = value
        report = evaluate(selected_tests=["A"], full_results=changed, baseline=baseline)
        assert report.metrics["missed_regression_rate"]["value"] is None


def test_partial_50_passes_cannot_prove_a_10000_test_suite():
    baseline = evidence({f"case{i}": "passed" for i in range(10_000)}, revision="base")
    partial = evidence({f"case{i}": "passed" for i in range(50)}, full=False)
    report = evaluate(
        selected_tests=[f"case{i}" for i in range(50)], full_results=partial, baseline=baseline
    )
    assert report.status == "INSUFFICIENT_EVIDENCE"
    assert report.metrics["missed_regression_rate"]["value"] is None


def test_observed_false_confidence_and_timing_missingness():
    baseline, full = runs()
    selected = evidence({"B": "passed", "D": "passed"}, full=False)
    report = evaluate(
        selected_tests=["B", "D"], full_results=full, baseline=baseline, selected_results=selected
    )
    assert report.metrics["false_confidence_rate"] == {
        "numerator": 1,
        "denominator": 1,
        "value": 1.0,
    }
    full["events"][0].pop("duration")
    report = evaluate(selected_tests=["B"], full_results=full, baseline=baseline)
    assert report.metrics["estimated_execution_savings"]["value"] is None


def test_full_evidence_10000_cases_and_50_choices():
    before = {f"case{i}": "passed" for i in range(10_000)}
    after = dict(before, case9998="failed", case9999="failed")
    report = evaluate(
        selected_tests=[f"case{i}" for i in range(50)],
        full_results=evidence(after),
        baseline=evidence(before, revision="base"),
    )
    assert report.missed_regressions == ["case9998", "case9999"]
    assert report.metrics["missed_regression_rate"]["value"] == 1


def test_full_suite_declaration_cannot_hide_unselected_tests():
    baseline, full = runs()
    full["session"]["collection"]["selected"] = ["A", "B"]
    report = evaluate(selected_tests=["A"], full_results=full, baseline=baseline)
    assert report.status == "INSUFFICIENT_EVIDENCE"
    assert report.metrics["missed_regression_rate"]["value"] is None
