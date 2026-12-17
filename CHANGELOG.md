# Changelog

## Unreleased

## [v1.1.0](https://github.com/iamsamrz/netbox-import-preflight/releases/tag/v1.1.0)

- Documented how to run tests and measure branch coverage locally, and how to contribute changes.
- Added automated tests for Python 3.9 and 3.14, including the Excel CSV conversion example, and required at least 95% combined line and branch coverage.
- Added README badges for test status, the latest release, the MIT license, supported Python versions, and coverage.
- Automated GitHub releases from version tags using the matching changelog section as the release notes.

## [v1.0.0](https://github.com/iamsamrz/netbox-import-preflight/releases/tag/v1.0.0)

- Added a CLI that checks CSV encoding, delimiters, column headers, and row widths before a NetBox import.
- Added an option to write a UTF-8, comma-delimited copy while preserving parsed cell values and leaving the input file untouched.
- Included a fictional Windows-1252 Excel export with a runnable conversion example.
