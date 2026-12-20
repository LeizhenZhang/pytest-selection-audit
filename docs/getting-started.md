# Getting started

## Install

```sh
python -m pip install pytest-selection-audit==0.1.0
```

Python >=3.10 is declared by the package metadata. See [validation](validation.md) for the interpreters and integrations actually tested.

## Run the first example

```python
from pytest_selection_audit import evaluate


def run(states, revision):
    return {
        "format": "pytest-runproof/v1",
        "session": {
            "run_id": revision,
            "revision": revision,
            "baseline_revision": "base",
            "environment": "example",
            "finished": True,
            "full_suite": True,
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
                "nodeid": node,
                "attempt": 1,
                "phase": phase,
                "outcome": outcome if phase == "call" else "passed",
                "duration": 0.1,
                "reason": None,
            }
            for node, outcome in states.items()
            for phase in ("setup", "call", "teardown")
        ],
    }


report = evaluate(
    selected_tests=["A", "B"],
    baseline=run(dict.fromkeys("ABCD", "passed"), "base"),
    full_results=run({"A": "failed", "B": "passed", "C": "failed", "D": "passed"}, "head"),
)
assert report.missed_regressions == ["C"]
assert report.metrics["regression_detection_recall"]["value"] == 0.5
print(report.to_json())
```

An executable version is available in `examples/selection.py`.

## Continue

Read the [user guide](guide.md) for the full behavior contract and the [troubleshooting guide](troubleshooting.md) for incomplete or failed outcomes.
