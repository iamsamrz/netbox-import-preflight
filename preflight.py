"""Check and normalize CSV files before uploading them to NetBox."""

import argparse
import csv
import io
import sys
from collections import Counter
from pathlib import Path


DELIMITERS = {"comma": ",", "semicolon": ";", "tab": "\t", "pipe": "|"}


def read_input(path, encoding, delimiter, required):
    raw = path.read_bytes()
    try:
        text = raw.decode(encoding)
    except UnicodeDecodeError as error:
        raise ValueError(
            f"Cannot decode input as {encoding} at byte {error.start + 1}. "
            "Export as UTF-8 or specify the known source encoding with --encoding."
        ) from error

    if "\0" in text:
        return [], ["Input contains NUL characters. Check the source encoding."]
    reader = csv.reader(io.StringIO(text, newline=""), delimiter=delimiter, strict=True)
    rows = []
    issues = []
    try:
        for row in reader:
            if row:
                rows.append((reader.line_num, row))
    except csv.Error as error:
        issues.append(f"Line {reader.line_num}: invalid CSV: {error}")

    if not rows:
        return [], issues or ["No CSV header found."]

    header_line, header = rows[0]
    if any(not field.strip() for field in header):
        issues.append(f"Line {header_line}: a column name is blank.")
    for field, count in Counter(header).items():
        if count > 1:
            issues.append(f"Line {header_line}: duplicate column {field!r}.")
    if len(header) == 1 and any(separator in header[0] for separator in ",;\t|"):
        issues.append(f"Line {header_line}: possible delimiter mismatch. Check --delimiter.")
    for field in required:
        if field not in header:
            issues.append(f"Line {header_line}: required column {field!r} is missing.")

    if len(rows) == 1:
        issues.append("No data rows found.")
    for line, row in rows[1:]:
        if len(row) != len(header):
            issues.append(f"Line {line}: expected {len(header)} fields, found {len(row)}.")

    return [row for _, row in rows], issues


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("input", type=Path)
    parser.add_argument("--encoding", choices=("utf-8-sig", "cp1252", "utf-16"), default="utf-8-sig")
    parser.add_argument("--delimiter", choices=DELIMITERS, default="comma")
    parser.add_argument("--require", action="append", default=[], metavar="COLUMN")
    parser.add_argument("--output", type=Path, help="Write UTF-8 comma CSV to a new file")
    args = parser.parse_args(argv)

    try:
        rows, issues = read_input(args.input, args.encoding, DELIMITERS[args.delimiter], args.require)
        if issues:
            for issue in issues:
                print(issue, file=sys.stderr)
            return 1
        if args.output is not None:
            with args.output.open("x", encoding="utf-8", newline="") as stream:
                csv.writer(stream).writerows(rows)
    except (OSError, ValueError) as error:
        print(error, file=sys.stderr)
        return 1

    print(f"Checked {len(rows) - 1} data row(s).")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
