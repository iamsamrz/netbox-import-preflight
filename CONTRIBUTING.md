# Contributing

Use Python 3.9 or later to run NetBox Import Preflight. The CLI and test suite use the standard library.

## Run the tests

From the repository root:

```sh
python3 -m unittest discover -s tests -v
```

Use fictional CSVs in tests and examples so that fixtures can be shared publicly.

## Measure coverage locally

Use Python 3.14 to match the GitHub Actions coverage job. In a virtual environment, install the same version of coverage.py and run:

```sh
python3.14 -m venv .venv
. .venv/bin/activate
python -m pip install 'coverage==7.15.4'
python -m coverage erase
python -m coverage run -m unittest discover -s tests -v
python -m coverage combine
python -m coverage report -m
python -m coverage json -o coverage.json
python -c 'import json, sys; sys.exit(0 if json.load(open("coverage.json"))["totals"]["percent_covered"] >= 95 else 1)'
```

The configuration measures line and branch coverage for `preflight.py`, including CLI subprocesses started by the tests. The `Missing` column shows which lines and branch paths the tests did not exercise. The final command checks the unrounded percentage against the same 95% minimum as CI and exits with a nonzero status if coverage falls below it.

## Before merging into main

Open a pull request targeting `main`. Both required jobs in the [Tests workflow](.github/workflows/tests.yml) must pass:

- **`tests (3.9)`** runs the test suite on the minimum supported Python version.
- **`tests (3.14)`** runs the test suite with coverage, uploads `coverage.json`, and requires at least 95% combined line and branch coverage.

To inspect CI coverage, open the workflow run summary or download the `coverage` artifact from that run.

Both jobs also verify that the fictional Excel CSV fails with the default settings, converts successfully from Windows-1252 and semicolon-delimited CSV to UTF-8 and comma-delimited CSV, and passes with the default settings after conversion.

## Enable auto-merge

While the required checks are pending, open the merge box on your pull request and choose **Enable auto-merge**, then confirm the merge method. GitHub merges the PR after both test jobs pass, including the 95% coverage check. GitHub then deletes the source branch when it is eligible for automatic deletion.

## Update the changelog

Add a short bullet under [Unreleased](CHANGELOG.md#unreleased) when a change affects how someone installs or uses the CLI, what it accepts, or what it reports. Examples include new flags, changes to conversion output or error messages, and fixes that users will notice. Tests, internal refactors, and routine documentation edits can skip the changelog unless they affect users.

When preparing a release:

1. Add a version heading directly below `## Unreleased`. Follow the existing format and link the heading to the corresponding GitHub release. For example, use `## [v1.1.0](https://github.com/iamsamrz/netbox-import-preflight/releases/tag/v1.1.0)` when preparing v1.1.0.
2. Move the release's bullets under that heading. Keep `## Unreleased` at the top for future changes and preserve the previous version sections.
3. Merge the changelog update through the required checks, then push a tag such as `v1.1.0` on that merged commit. The [Publish release workflow](.github/workflows/release.yml) reads the matching section from the tagged commit and publishes it as the GitHub release notes.
