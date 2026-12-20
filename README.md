# pytest-selection-audit

<picture>
  <source media="(max-width: 600px)" srcset="https://raw.githubusercontent.com/LeizhenZhang/pytest-selection-audit/main/docs/assets/banner-mobile.svg">
  <img src="https://raw.githubusercontent.com/LeizhenZhang/pytest-selection-audit/main/docs/assets/banner.svg" alt="pytest-selection-audit: Measure the regressions a selection missed.">
</picture>

[![Documentation Status](https://github.com/LeizhenZhang/pytest-selection-audit/actions/workflows/docs.yml/badge.svg)](https://leizhenzhang.github.io/pytest-selection-audit/) [![Tests](https://github.com/LeizhenZhang/pytest-selection-audit/actions/workflows/test.yml/badge.svg)](https://github.com/LeizhenZhang/pytest-selection-audit/actions/workflows/test.yml) [![PyPI version](https://img.shields.io/pypi/v/pytest-selection-audit?color=0f766e)](https://pypi.org/project/pytest-selection-audit/) [![Python requirement](https://img.shields.io/badge/Python-%3E%3D3.10-3776AB?logo=python&logoColor=white)](https://github.com/LeizhenZhang/pytest-selection-audit/blob/main/pyproject.toml) [![License](https://img.shields.io/github/license/LeizhenZhang/pytest-selection-audit)](https://github.com/LeizhenZhang/pytest-selection-audit/blob/main/LICENSE)

[![Release History](https://img.shields.io/badge/%E2%9C%8D%EF%B8%8F_Release_History%21--None.svg?style=social&logo=github)](https://github.com/LeizhenZhang/pytest-selection-audit/releases) [![GitHub stars](https://img.shields.io/github/stars/LeizhenZhang/pytest-selection-audit?style=social)](https://github.com/LeizhenZhang/pytest-selection-audit/stargazers)

[Documentation](https://leizhenzhang.github.io/pytest-selection-audit/) · [Quick start](#quick-start) · [User guide](https://leizhenzhang.github.io/pytest-selection-audit/guide/) · [API reference](https://leizhenzhang.github.io/pytest-selection-audit/reference/) · [Examples](https://leizhenzhang.github.io/pytest-selection-audit/examples/) · [Release history](https://github.com/LeizhenZhang/pytest-selection-audit/releases)

Audit offline test selections against complete baseline and full-suite evidence.

## What it does

- Require complete baseline and full-suite evidence.
- Report recall, missed regressions and selection precision.
- Separate estimated test work from measured wall time.

## Install

```sh
python -m pip install pytest-selection-audit==0.1.0
```

Python >=3.10 is declared by the package metadata. See [validation](https://leizhenzhang.github.io/pytest-selection-audit/validation/) for the interpreters and integrations actually tested.

## Quick start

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

## How it works

<picture>
  <source media="(max-width: 600px)" srcset="https://raw.githubusercontent.com/LeizhenZhang/pytest-selection-audit/main/docs/assets/workflow-mobile.svg">
  <img src="https://raw.githubusercontent.com/LeizhenZhang/pytest-selection-audit/main/docs/assets/workflow.svg" alt="pytest-selection-audit workflow">
</picture>

## Documentation

| Start here | What you will find |
|---|---|
| [Getting started](https://leizhenzhang.github.io/pytest-selection-audit/getting-started/) | Installation, first run and environment requirements |
| [User guide](https://leizhenzhang.github.io/pytest-selection-audit/guide/) | Project-specific behavior, options and supported inputs |
| [API and CLI reference](https://leizhenzhang.github.io/pytest-selection-audit/reference/) | Source-derived interfaces and command entry points |
| [Examples](https://leizhenzhang.github.io/pytest-selection-audit/examples/) | Runnable examples and configuration recipes |
| [Validation and limits](https://leizhenzhang.github.io/pytest-selection-audit/validation/) | Actual checks and compatibility boundaries |
| [Troubleshooting](https://leizhenzhang.github.io/pytest-selection-audit/troubleshooting/) | Common failure states and what to inspect |
| [Release history](https://github.com/LeizhenZhang/pytest-selection-audit/blob/main/CHANGELOG.md) | Published version history and unreleased changes |

## Release status

Current PyPI release: **0.1.0**. Install from PyPI with the command above.

Documentation follows the current `main` branch. Version-tagged source is available from [GitHub Releases](https://github.com/LeizhenZhang/pytest-selection-audit/releases).

## Contributing

See [CONTRIBUTING.md](https://github.com/LeizhenZhang/pytest-selection-audit/blob/main/CONTRIBUTING.md) for local checks, documentation builds and issue guidance.

## License

[MIT License](https://github.com/LeizhenZhang/pytest-selection-audit/blob/main/LICENSE). Copyright (c) 2026 Leizhen Zhang.
