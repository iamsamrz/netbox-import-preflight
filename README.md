# NetBox Import Preflight

[![Tests](https://github.com/iamsamrz/netbox-import-preflight/actions/workflows/tests.yml/badge.svg?branch=main&event=push)](https://github.com/iamsamrz/netbox-import-preflight/actions/workflows/tests.yml) [![Latest release](https://img.shields.io/github/v/release/iamsamrz/netbox-import-preflight?label=release)](https://github.com/iamsamrz/netbox-import-preflight/releases/latest) [![MIT license](https://img.shields.io/github/license/iamsamrz/netbox-import-preflight)](LICENSE) [![Python 3.9+](https://img.shields.io/badge/Python-3.9%2B-3776AB)](#quick-start) [![Coverage](https://img.shields.io/endpoint?url=https%3A%2F%2Fraw.githubusercontent.com%2Fiamsamrz%2Fnetbox-import-preflight%2Fcoverage-badge%2Fcoverage-badge.json)](https://github.com/iamsamrz/netbox-import-preflight/actions/workflows/tests.yml)

Check spreadsheet CSV files locally before uploading them to NetBox. The CLI diagnoses encoding, delimiter, header, and row-width problems. It can write a fresh UTF-8, comma-separated copy while preserving the parsed cell values.

See [CONTRIBUTING.md](CONTRIBUTING.md) for local tests, coverage, and pull request requirements. See the [changelog](CHANGELOG.md) for release history.

[Try the live NetBox Import Preflight demo](https://www.samzemeer.com/#netbox-import-preflight-demo) with the fictional Excel CSV.

## Quick start

Requires Python 3.9 or later. The CLI uses only the standard library.

```sh
# Reproduce the UTF-8 decoding failure with the fictional sample.
python3 preflight.py examples/devices-excel.csv

# Convert the known Windows-1252, semicolon-delimited source.
python3 preflight.py examples/devices-excel.csv \
  --encoding cp1252 --delimiter semicolon --require name --require site \
  --output devices-ready.csv

# Verify the normalized file using the default upload format.
python3 preflight.py devices-ready.csv --require name --require site
```

The first command exits with status 1 and explains the encoding mismatch. The other two check two data rows and exit with status 0. The normalized file preserves accented characters, including the value `Étage 2; migration`, and leaves the source file untouched. The output path must be new. The readable source for the fictional fixture is in [devices-source.txt](examples/devices-source.txt).

## Why this check exists

An [unanswered NetBox discussion](https://github.com/netbox-community/netbox/discussions/20416) describes a server error when uploading an Excel-generated device CSV. The thread provides neither the original data nor a traceback. The fictional sample reproduces one suggested cause: Windows-1252 bytes fail the UTF-8 decoding used by [NetBox v4.4.1's upload form](https://github.com/netbox-community/netbox/blob/v4.4.1/netbox/utilities/forms/bulk_import.py#L54-L58). The regression test exercises that decoding step and checks that normalization preserves every CSV cell.

Run preflight using the column names documented by your instance's import form. Repeat `--require` for each header you want checked. NetBox still validates object fields, referenced sites and roles, permissions, and database constraints during import. The sample's sites, device type, and role are fictional.

## Tests

```sh
python3 -m unittest discover -s tests -v
```
