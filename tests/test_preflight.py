import csv
import io
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory
import unittest


ROOT = Path(__file__).resolve().parents[1]


def cli(*args):
    return subprocess.run(
        [sys.executable, str(ROOT / "preflight.py"), *map(str, args)],
        text=True, capture_output=True,
    )


class PreflightTests(unittest.TestCase):
    def test_excel_upload_failure_and_normalization(self):
        source = ROOT / "examples/devices-excel.csv"
        with self.assertRaises(UnicodeDecodeError):
            source.read_bytes().decode("utf-8-sig")
        self.assertIn("Cannot decode", cli(source).stderr)
        with TemporaryDirectory() as directory:
            output = Path(directory) / "normalized.csv"
            result = cli(source, "--encoding", "cp1252", "--delimiter", "semicolon",
                         "--require", "site", "--output", output)
            self.assertEqual(result.returncode, 0, result.stderr)
            normalized = output.read_bytes().decode("utf-8-sig")
            original = csv.reader(io.StringIO(source.read_bytes().decode("cp1252")), delimiter=";")
            self.assertEqual(list(csv.reader(io.StringIO(normalized))), list(original))
            self.assertFalse(output.read_bytes().startswith(b"\xef\xbb\xbf"))
            self.assertEqual(cli(output, "--require", "site").returncode, 0)
            rerun = cli(output, "--output", output)
            self.assertEqual(rerun.returncode, 1)
            self.assertEqual(output.read_bytes().decode("utf-8-sig"), normalized)

    def test_wrong_delimiter(self):
        result = cli(ROOT / "examples/devices-excel.csv", "--encoding", "cp1252")
        self.assertEqual(result.returncode, 1)
        self.assertIn("delimiter mismatch", result.stderr)

    def test_structural_errors_report_line_without_writing(self):
        with TemporaryDirectory() as directory:
            source = Path(directory) / "input.csv"
            output = Path(directory) / "output.csv"
            source.write_text("name,name\nshort\nthree,fields,here\n", encoding="utf-8")
            result = cli(source, "--require", "site", "--output", output)
            self.assertEqual(result.returncode, 1)
            self.assertIn("duplicate column", result.stderr)
            self.assertIn("required column 'site'", result.stderr)
            self.assertIn("Line 2: expected 2 fields", result.stderr)
            self.assertIn("Line 3: expected 2 fields", result.stderr)
            self.assertFalse(output.exists())

    def test_bom_and_multiline_quoted_value(self):
        with TemporaryDirectory() as directory:
            source = Path(directory) / "input.csv"
            source.write_bytes('\ufeffname,comments\r\nedge-demo-01,"visit\r\nagain"\r\n'.encode())
            result = cli(source, "--require", "name")
            self.assertEqual(result.returncode, 0, result.stderr)
            self.assertIn("1 data row", result.stdout)

    def test_missing_header_blank_column_and_wrong_encoding(self):
        cases = (
            (b"\n\n", "No CSV header found."),
            (b"name,  \nedge-demo-01,active\n", "a column name is blank."),
            (b"name\x00,site\nedge-demo-01,lab-east\n", "Input contains NUL characters."),
        )
        with TemporaryDirectory() as directory:
            source = Path(directory) / "input.csv"
            output = Path(directory) / "normalized.csv"
            for contents, message in cases:
                with self.subTest(message=message):
                    source.write_bytes(contents)
                    result = cli(source, "--output", output)
                    self.assertEqual(result.returncode, 1)
                    self.assertIn(message, result.stderr)
                    self.assertFalse(output.exists())

    def test_unclosed_quote(self):
        with TemporaryDirectory() as directory:
            source = Path(directory) / "input.csv"
            source.write_text('name,comments\nedge-demo-01,"unclosed\n', encoding="utf-8")
            result = cli(source)
            self.assertEqual(result.returncode, 1)
            self.assertIn("invalid CSV", result.stderr)
