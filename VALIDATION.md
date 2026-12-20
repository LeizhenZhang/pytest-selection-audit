# Local validation

Python 3.12 was used for this release. Ruff checks passed. The full project suite completed with the following actual summary.

```text
.......                                                                  [100%]
7 passed in 0.86s
```

Wheel and source metadata passed twine checks. A clean environment outside this repository installed the wheel. Its import path was confirmed within that environment. The following example files passed: selection.py. Exact outputs are in tmp/wheel-acceptance.json.

The tests use local synthetic inputs. Untested third-party integrations and other Python interpreters remain outside these results. The maintainer selected MIT. Remote publication remains pending. These checks were run locally before GitHub publication. PyPI upload remains pending.
