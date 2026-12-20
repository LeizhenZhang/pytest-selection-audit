# Validation and limits

## Maintainer acceptance

Python 3.12 was used for this release. Ruff checks passed. The full project suite completed with the following actual summary.

```text
.......                                                                  [100%]
7 passed in 0.86s
```

Wheel and source metadata passed twine checks. A clean environment outside this repository installed the wheel. Its import path was confirmed within that environment. The following example files passed: selection.py. Exact outputs are in tmp/wheel-acceptance.json.

The tests use local synthetic inputs. Untested third-party integrations and other Python interpreters remain outside these results. Licensed under MIT. These checks were run locally before GitHub publication. PyPI upload remains pending.


## Public validation

[Open the test workflow](https://github.com/LeizhenZhang/pytest-selection-audit/actions/workflows/test.yml) and [its source](https://github.com/LeizhenZhang/pytest-selection-audit/blob/main/.github/workflows/test.yml). The workflow status is independent from publishing and documentation deployment.

The full [user guide](guide.md) defines supported inputs and first-release limitations. A successful synthetic test or documentation build does not establish every third-party integration.
