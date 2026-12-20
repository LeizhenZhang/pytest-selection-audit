# pytest-selection-audit

Measure what a proposed test selection misses against complete baseline and changed-revision test evidence. This offline auditor does not choose tests or execute a suite.

```python
from pytest_selection_audit import evaluate
report = evaluate(selected_tests=["tests/test_api.py::test_save"],
                  baseline="baseline.json", full_results="full.json")
print(report.to_json())
```

Inputs use the `pytest-runproof/v1` JSON format documented in the sibling pytest-runproof project. Both baseline and full run must declare `full_suite: true`, complete collection, environment identity, revision, and setup/call/teardown observations. The full run's `baseline_revision` must identify the baseline. `selected_tests` accepts an iterable of node IDs or a mapping with `nodeids`, `revision`, and `environment`. `selected_results` optionally supplies an actual partial run in the same format. No runtime dependency on the other unpublished project is needed.

For baseline A/B/C/D passing, changed A/C failing, and selection A/B, recall and missed-regression rate are each 1/2; selection precision is 1/2. Pre-existing failures remain separate. Missing full-suite evidence cannot establish a missed-regression rate: 50 passing tests cannot prove a 10,000-test suite. Missing inputs and zero denominators produce JSON null, with numerator/denominator retained. Skips, xfails and otherwise incomparable tests are explicitly listed.

Execution savings uses sums of recorded phase durations under stable independent-test assumptions. Measured wall time is reported separately; no parallel speedup is inferred. False-confidence rate is a one-run numerator/denominator only when an actual, complete, all-passing selected run is supplied and matches the full-run outcomes/context. Aggregation across runs must add numerators and denominators, not average ratios. Flaky/order-dependent behavior invalidates the comparison; it is not predicted away.

Run `python examples/selection.py` for a self-contained example. The tests include a complete 10,000-case cohort, partial evidence, context mismatch, missing durations, pre-existing failures and empty selections. Validation covers local synthetic evidence on Python 3.12; other producers must implement the documented schema.

Local development release. Licensed under the MIT License. See [LICENSE](LICENSE). PyPI publication is pending.

Source: https://github.com/LeizhenZhang/pytest-selection-audit
