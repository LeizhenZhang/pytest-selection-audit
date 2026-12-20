# API and CLI reference

The import package is `pytest_selection_audit`. The following interfaces are taken from the current source declarations. See the [user guide](guide.md) for input contracts, outcome semantics and operational limits.

## Package exports

```python
from pytest_selection_audit import SelectionReport, evaluate
```

## `SelectionReport`

| Field | Annotation |
|---|---|
| `status` | `str` |
| `metrics` | `dict` |
| `regressions` | `list[str] \| None` |
| `missed_regressions` | `list[str] \| None` |
| `baseline_failures` | `list[str]` |
| `incomparable_tests` | `dict[str, str]` |
| `issues` | `list[str]` |
| `measured_wall_seconds` | `dict` |
| `assumptions` | `tuple[str, ...]` |

Public methods and properties: `to_dict`, `to_json`.

[Implementation source](https://github.com/LeizhenZhang/pytest-selection-audit/blob/main/src/pytest_selection_audit/evaluate.py)

## `evaluate`

```python
evaluate(*, selected_tests, full_results, baseline, selected_results=None) -> SelectionReport
```

[Implementation source](https://github.com/LeizhenZhang/pytest-selection-audit/blob/main/src/pytest_selection_audit/evaluate.py)

## Implementation modules

- [`pytest_selection_audit.__init__`](https://github.com/LeizhenZhang/pytest-selection-audit/blob/main/src/pytest_selection_audit/__init__.py)
- [`pytest_selection_audit.evaluate`](https://github.com/LeizhenZhang/pytest-selection-audit/blob/main/src/pytest_selection_audit/evaluate.py)
- [`pytest_selection_audit.evidence`](https://github.com/LeizhenZhang/pytest-selection-audit/blob/main/src/pytest_selection_audit/evidence.py)
