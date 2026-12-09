#!/usr/bin/env python3
"""Regression tests for the standalone C++ RUNOFF Index Formatter.

From the repository root (Git Bash on Windows):
    python test/cpp-test/test_index.py cpp/create_index.exe

The executable is supplied as the first argument; optional unittest arguments
may follow it. Historical fixtures are read in place, never modified.
"""

from pathlib import Path
import random
import subprocess
import sys
import tempfile
import unittest


ROOT = Path(__file__).resolve().parents[2]
FIXTURES = ROOT / "test"
HISTORICAL = ROOT / "original-PRIMOS" / "data"
EXECUTABLE = ROOT / "cpp" / "create_index.exe"


class IndexTests(unittest.TestCase):
    def run_index(self, *args):
        return subprocess.run(
            [str(EXECUTABLE), *(str(arg) for arg in args)],
            capture_output=True, text=True, encoding="utf-8",
            timeout=15, check=False,
        )

    def assert_success(self, result, expected):
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(result.stderr, "")
        self.assertEqual(result.stdout, expected)

    def check_records(self, records, expected):
        with tempfile.TemporaryDirectory() as directory:
            source = Path(directory) / "index.txt"
            source.write_bytes(records.encode("utf-8"))
            self.assert_success(self.run_index(source), expected)

    def check_invalid(self, records, line_number=1):
        with tempfile.TemporaryDirectory() as directory:
            source = Path(directory) / "invalid.txt"
            source.write_bytes(records.encode("utf-8"))
            result = self.run_index(source)
            self.assertEqual(result.returncode, 1, result.stderr)
            self.assertEqual(result.stdout, "")
            self.assertIn(f"line {line_number}:", result.stderr)

    def historical_expected(self):
        expected = (FIXTURES / "INDEX_RUNO_entries.txt").read_text(encoding="utf-8")
        self.assertEqual(len(expected.splitlines()), 59)
        return expected.rstrip("\n") + "\n"

    def test_historical_unsorted(self):
        source = FIXTURES / "INDEX.TEXT"
        self.assertEqual(len(source.read_text(encoding="utf-8").splitlines()), 255)
        self.assert_success(self.run_index(source), self.historical_expected())

    def test_historical_sorted(self):
        source = HISTORICAL / "INDEX.SRTD"
        self.assertEqual(len(source.read_text(encoding="utf-8").splitlines()), 255)
        self.assert_success(self.run_index(source), self.historical_expected())

    def test_historical_shuffled(self):
        records = (FIXTURES / "INDEX.TEXT").read_text(encoding="utf-8").splitlines()
        self.assertEqual(len(records), 255)
        random.Random(1987).shuffle(records)
        self.check_records("\n".join(records) + "\n", self.historical_expected())

    def test_empty_file(self):
        self.check_records("", "")

    def test_single_record_no_final_newline(self):
        self.check_records("CONTROLLER 7", "CONTROLLER 7\n")

    def test_final_term_single_record(self):
        self.check_records("A 2\nA 1\nZ 5\n", "A 1, 2\nZ 5\n")

    def test_duplicates(self):
        self.check_records("A 7\nA 7\nA 7\n", "A 7\n")

    def test_consecutive_pair(self):
        self.check_records("A 4\nA 3\n", "A 3, 4\n")

    def test_consecutive_range(self):
        self.check_records("A 5\nA 3\nA 4\nA 3\nA 5\n", "A 3 - 5\n")

    def test_multiple_ranges_and_gaps(self):
        self.check_records("A 12\nA 9\nA 2\nA 4\nA 8\nA 10\nA 3\nA 14\nA 15\n",
                           "A 2 - 4, 8 - 10, 12, 14, 15\n")

    def test_numeric_sort(self):
        self.check_records("A 100\nA 12\nA 2\nA 10\n", "A 2, 10, 12, 100\n")

    def test_term_sort_and_case(self):
        self.check_records("zebra 2\nApple 3\napple 1\nBANANA 4\nApple 2\n",
                           "Apple 2, 3\napple 1\nBANANA 4\nzebra 2\n")

    def test_multiword_terms(self):
        self.check_records("PO (locus) 17\nPO (consul) 3\nPO (locus) 14\n",
                           "PO (consul) 3\nPO (locus) 14, 17\n")

    def test_more_than_30_references(self):
        records = "".join(f"A {page}\n" for page in range(100, 0, -1))
        self.check_records(records, "A 1 - 100\n")

    def test_long_terms_with_common_prefix(self):
        prefix = "X" * 100
        self.check_records(f"{prefix}B 3\n{prefix}A 2\n{prefix}A 1\n",
                           f"{prefix}A 1, 2\n{prefix}B 3\n")

    def test_windows_line_endings_and_separator_spacing(self):
        self.check_records(" A  2  \r\nA\t1\r\nA 3\r\n", "A 1 - 3\n")

    def test_maximum_int_page(self):
        self.check_records("A 2147483647\nA 2147483645\nA 2147483646\n",
                           "A 2147483645 - 2147483647\n")

    def test_invalid_records(self):
        for record in ("\n", "   \n", "123\n", " 123\n", "TERM\n",
                       "TERM zero\n", "TERM 0\n", "TERM -1\n", "TERM +1\n",
                       "TERM 1.5\n", "TERM 12x\n", "TERM 2147483648\n",
                       "TERM 999999999999999999999\n", "BAD\x01TERM 1\n"):
            with self.subTest(record=record):
                self.check_invalid(record)

    def test_invalid_later_record_no_partial_output(self):
        self.check_invalid("GOOD 1\nBAD 0\n", line_number=2)

    def test_missing_input_file(self):
        with tempfile.TemporaryDirectory() as directory:
            result = self.run_index(Path(directory) / "missing.txt")
            self.assertEqual(result.returncode, 1)
            self.assertEqual(result.stdout, "")
            self.assertIn("cannot open input file", result.stderr)

    def check_file_error(self, source, destination, message):
        result = self.run_index(source, destination)
        self.assertEqual(result.returncode, 1, result.stderr)
        self.assertEqual(result.stdout, "")
        self.assertIn(message, result.stderr)

    def test_output_file(self):
        with tempfile.TemporaryDirectory() as directory:
            source = Path(directory) / "input file.txt"
            destination = Path(directory) / "output file.txt"
            source.write_text("A 3\nA 1\nA 2\n", encoding="utf-8")
            self.assert_success(self.run_index(source, destination), "")
            self.assertEqual(destination.read_text(encoding="utf-8"), "A 1 - 3\n")
            self.assertEqual(source.read_text(encoding="utf-8"), "A 3\nA 1\nA 2\n")

    def test_empty_output_file(self):
        with tempfile.TemporaryDirectory() as directory:
            source = Path(directory) / "empty.txt"
            destination = Path(directory) / "output.txt"
            source.write_bytes(b"")
            self.assert_success(self.run_index(source, destination), "")
            self.assertEqual(destination.read_bytes(), b"")

    def test_existing_output_file(self):
        with tempfile.TemporaryDirectory() as directory:
            source = Path(directory) / "input.txt"
            destination = Path(directory) / "output.txt"
            source.write_bytes(b"A 1\n")
            destination.write_bytes(b"Do not overwrite\r\n")
            self.check_file_error(source, destination, "already exists")
            self.assertEqual(destination.read_bytes(), b"Do not overwrite\r\n")

    def test_input_as_output(self):
        with tempfile.TemporaryDirectory() as directory:
            source = Path(directory) / "input.txt"
            source.write_bytes(b"A 1\n")
            self.check_file_error(source, source, "already exists")
            self.assertEqual(source.read_bytes(), b"A 1\n")

    def test_output_directory(self):
        with tempfile.TemporaryDirectory() as directory:
            source = Path(directory) / "input.txt"
            source.write_bytes(b"A 1\n")
            destination = Path(directory) / "output"
            destination.mkdir()
            self.check_file_error(source, destination, "already exists")
            self.assertTrue(destination.is_dir())

    def test_missing_output_parent(self):
        with tempfile.TemporaryDirectory() as directory:
            source = Path(directory) / "input.txt"
            source.write_bytes(b"A 1\n")
            destination = Path(directory) / "missing" / "output.txt"
            self.check_file_error(source, destination, "cannot open output file")
            self.assertFalse(destination.parent.exists())

    def test_invalid_input_no_output_file(self):
        with tempfile.TemporaryDirectory() as directory:
            source = Path(directory) / "input.txt"
            destination = Path(directory) / "output.txt"
            source.write_bytes(b"GOOD 1\nBAD 0\n")
            self.check_file_error(source, destination, "line 2:")
            self.assertFalse(destination.exists())

    def test_output_symbolic_link(self):
        with tempfile.TemporaryDirectory() as directory:
            source = Path(directory) / "input.txt"
            source.write_bytes(b"A 1\n")
            target = Path(directory) / "target.txt"
            target.write_bytes(b"Do not overwrite\n")
            for name, link_target in (("existing", target),
                                      ("dangling", Path(directory) / "missing.txt")):
                with self.subTest(name=name):
                    destination = Path(directory) / name
                    try:
                        destination.symlink_to(link_target)
                    except (OSError, NotImplementedError) as error:
                        self.skipTest(f"Symbolic links unavailable: {error}")
                    self.check_file_error(source, destination, "already exists")
                    self.assertTrue(destination.is_symlink())
                    self.assertEqual(target.read_bytes(), b"Do not overwrite\n")
                    if name == "dangling":
                        self.assertFalse(link_target.exists())

    def test_historical_output_file(self):
        with tempfile.TemporaryDirectory() as directory:
            destination = Path(directory) / "output.txt"
            self.assert_success(self.run_index(FIXTURES / "INDEX.TEXT", destination), "")
            self.assertEqual(destination.read_text(encoding="utf-8"),
                             self.historical_expected())

    def test_invalid_command_line(self):
        for args in ((), ("one", "two", "three")):
            with self.subTest(args=args):
                result = self.run_index(*args)
                self.assertEqual(result.returncode, 2)
                self.assertEqual(result.stdout, "")
                self.assertIn("Usage:", result.stderr)


    def check_layout(self, records, expected, *options):
        with tempfile.TemporaryDirectory() as directory:
            source = Path(directory) / "input.txt"
            source.write_bytes(records.encode("utf-8"))
            self.assert_success(self.run_index(source, *options), expected)

    def test_single_column_wrapping(self):
        self.check_layout("ALPHA BETA 1\nALPHA BETA 3\nALPHA BETA 5\n",
                          "ALPHA BETA 1,\n    3, 5\n",
                          "--columns", 1, "--width", 13)

    def test_exact_column_width(self):
        self.check_layout("ABCDEFGH 1\n", "ABCDEFGH 1\n",
                          "--columns", 1, "--width", 10)

    def test_long_word_wrap(self):
        self.check_layout("ABCDEFGHIJKLMNO 1\n", "ABCDEFGH\n  IJKLMN\n  O 1\n",
                          "--columns", 1, "--width", 8, "--indent", 2)

    def test_zero_indent(self):
        self.check_layout("ALPHA BETA 1\n", "ALPHA\nBETA 1\n",
                          "--columns", 1, "--width", 8, "--indent", 0)

    def test_two_columns_even(self):
        self.check_layout("D 4\nB 2\nA 1\nC 3\n",
                          "A 1        C 3\nB 2        D 4\n",
                          "--columns", 2, "--width", 8, "--gap", 3)

    def test_two_columns_odd(self):
        self.check_layout("E 5\nD 4\nB 2\nA 1\nC 3\n",
                          "A 1        D 4\nB 2        E 5\nC 3\n",
                          "--columns", 2, "--width", 8, "--gap", 3)

    def test_balance_wrapped_entries(self):
        # One three-line entry, then three one-line entries: split 3:3.
        self.check_layout("AABCDEFGHIJKLMNO 1\nB 2\nC 3\nD 4\n",
                          "AABCDEFG   B 2\n  HIJKLM   C 3\n  NO 1     D 4\n",
                          "--columns", 2, "--width", 8, "--gap", 3, "--indent", 2)

    def test_right_column_longer(self):
        self.check_layout("A 1\nZABCDEFGHIJKLMNO 1\n",
                          "A 1        ZABCDEFG\n             HIJKLM\n             NO 1\n",
                          "--columns", 2, "--width", 8, "--gap", 3, "--indent", 2)

    def test_two_columns_single_entry(self):
        self.check_layout("ALPHA BETA 1\n", "ALPHA\n  BETA 1\n",
                          "--columns", 2, "--width", 8, "--indent", 2)

    def test_formatted_empty(self):
        self.check_layout("", "", "--columns", 2)

    def test_utf8_wrap_and_alignment(self):
        self.check_layout("AAAAAAAA 1\nÉÉÉÉÉÉÉÉ 2\n",
                          "AAAAAAAA   ÉÉÉÉÉÉÉÉ\n  1          2\n",
                          "--columns", 2, "--width", 8, "--gap", 3, "--indent", 2)

    def test_formatted_output_file(self):
        with tempfile.TemporaryDirectory() as directory:
            source = Path(directory) / "input.txt"
            destination = Path(directory) / "formatted index.txt"
            source.write_bytes(b"A 1\nB 2\n")
            self.assert_success(self.run_index(source, destination, "--columns", 2,
                                               "--width", 8, "--gap", 3), "")
            self.assertEqual(destination.read_text(encoding="utf-8"), "A 1        B 2\n")

    def test_formatted_overwrite_protection(self):
        with tempfile.TemporaryDirectory() as directory:
            source = Path(directory) / "input.txt"
            destination = Path(directory) / "output.txt"
            source.write_bytes(b"A 1\n")
            destination.write_bytes(b"Keep this file\n")
            result = self.run_index(source, destination, "--columns", 2)
            self.assertEqual(result.returncode, 1)
            self.assertEqual(result.stdout, "")
            self.assertIn("already exists", result.stderr)
            self.assertEqual(destination.read_bytes(), b"Keep this file\n")

    def test_invalid_layout_options(self):
        with tempfile.TemporaryDirectory() as directory:
            source = Path(directory) / "input.txt"
            destination = Path(directory) / "output.txt"
            source.write_bytes(b"A 1\n")
            for options in (("--columns", 0), ("--columns", 3), ("--columns",),
                            ("--columns", 2, "--width", 7),
                            ("--columns", 2, "--width", 1001),
                            ("--columns", 2, "--gap", 0),
                            ("--columns", 1, "--indent", -1),
                            ("--columns", 1, "--width", 8, "--indent", 8),
                            ("--columns", 2, "--gap", "1x"),
                            ("--columns", 2, "--columns", 1),
                            ("--width", 40), ("--unknown", 1)):
                with self.subTest(options=options):
                    result = self.run_index(source, destination, *options)
                    self.assertEqual(result.returncode, 2, result.stderr)
                    self.assertEqual(result.stdout, "")
                    self.assertIn("Usage:", result.stderr)
                    self.assertFalse(destination.exists())

    def test_formatted_invalid_input(self):
        with tempfile.TemporaryDirectory() as directory:
            source = Path(directory) / "input.txt"
            destination = Path(directory) / "output.txt"
            source.write_bytes(b"GOOD 1\nBAD 0\n")
            result = self.run_index(source, destination, "--columns", 2)
            self.assertEqual(result.returncode, 1)
            self.assertEqual(result.stdout, "")
            self.assertIn("line 2:", result.stderr)
            self.assertFalse(destination.exists())

    def test_historical_two_columns(self):
        expected = self.historical_expected().splitlines()
        width, gap = 80, 4
        result = self.run_index(FIXTURES / "INDEX.TEXT", "--columns", 2,
                                "--width", width, "--gap", gap)
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(result.stderr, "")
        rows = result.stdout.splitlines()
        self.assertEqual(len(rows), 30)
        left = [row[:width].rstrip() for row in rows]
        right = [row[width + gap:] for row in rows if len(row) > width + gap]
        self.assertEqual(left + right, expected)
        self.assertTrue(all(len(row) <= width * 2 + gap for row in rows))


    def test_paginated_single_column(self):
        self.check_layout("D 4\nA 1\nC 3\nB 2\nE 5\n",
                          "A 1\nB 2\n\f\nC 3\nD 4\n\f\nE 5\n",
                          "--columns", 1, "--page-length", 2)

    def test_paginated_two_columns(self):
        self.check_layout("A 1\nB 2\nC 3\nD 4\nE 5\nF 6\nG 7\n",
                          "A 1        C 3\nB 2        D 4\n\f\nE 5        G 7\nF 6\n",
                          "--columns", 2, "--width", 8, "--gap", 3,
                          "--page-length", 2)

    def test_short_final_page_balanced(self):
        self.check_layout("A 1\nB 2\nC 3\n",
                          "A 1        C 3\nB 2\n",
                          "--columns", 2, "--width", 8, "--gap", 3,
                          "--page-length", 10)

    def test_paginated_keep_entry_together(self):
        self.check_layout("A 1\nB 2\nCDEFGHIJK 3\nD 4\n",
                          "A 1\nB 2\n\f\nCDEFGHIJ\n  K 3\nD 4\n",
                          "--columns", 1, "--width", 8, "--indent", 2,
                          "--page-length", 3)

    def test_paginated_keep_entry_in_column(self):
        self.check_layout("A 1\nB 2\nCDEFGHIJK 3\nD 4\n",
                          "A 1        CDEFGHIJ\nB 2          K 3\n           D 4\n",
                          "--columns", 2, "--width", 8, "--gap", 3,
                          "--indent", 2, "--page-length", 3)

    def test_paginated_oversize_entry(self):
        self.check_layout("ABCDEFGHIJKLMNO 1\nZ 2\n",
                          "ABCDEFGH\n  IJKLMN\n\f\n  O 1\nZ 2\n",
                          "--columns", 1, "--width", 8, "--indent", 2,
                          "--page-length", 2)

    def test_paginated_oversize_two_columns(self):
        self.check_layout("ABCDEFGHIJKLMNOPQRSTU 1\nZ 2\n",
                          "ABCDEFGH     OPQRST\n  IJKLMN     U 1\n\f\nZ 2\n",
                          "--columns", 2, "--width", 8, "--gap", 3,
                          "--indent", 2, "--page-length", 2)

    def test_numbered_pages(self):
        self.check_layout("A 1\nB 2\nC 3\n",
                          "A 1\nB 2\n   16\n\f\nC 3\n\n   17\n",
                          "--columns", 1, "--width", 8, "--page-length", 3,
                          "--page-numbers", "--start-page", 16)

    def test_numbered_two_columns(self):
        self.check_layout("A 1\nB 2\nC 3\nD 4\nE 5\n",
                          "A 1        C 3\nB 2        D 4\n        16\n\f\nE 5\n\n        17\n",
                          "--columns", 2, "--width", 8, "--gap", 3,
                          "--page-length", 3, "--page-numbers", "--start-page", 16)

    def test_page_number_default_and_minimum_length(self):
        self.check_layout("A 1\nB 2\n", "A 1\n   1\n\f\nB 2\n   2\n",
                          "--columns", 1, "--width", 8, "--page-length", 2,
                          "--page-numbers")

    def test_paginated_empty(self):
        self.check_layout("", "", "--columns", 2, "--page-length", 2,
                          "--page-numbers")

    def test_paginated_exact_fit(self):
        self.check_layout("A 1\nB 2\nC 3\nD 4\n",
                          "A 1        C 3\nB 2        D 4\n",
                          "--columns", 2, "--width", 8, "--gap", 3,
                          "--page-length", 2)

    def test_invalid_pagination_options(self):
        with tempfile.TemporaryDirectory() as directory:
            source = Path(directory) / "input.txt"
            destination = Path(directory) / "output.txt"
            source.write_bytes(b"A 1\n")
            for options in (("--page-length", 3),
                            ("--columns", 1, "--page-length", 1),
                            ("--columns", 1, "--page-length", 1001),
                            ("--columns", 1, "--page-length"),
                            ("--columns", 1, "--page-numbers"),
                            ("--columns", 1, "--page-length", 3, "--start-page", 2),
                            ("--columns", 1, "--page-length", 3, "--page-numbers", "--start-page", 0),
                            ("--columns", 1, "--page-length", 3, "--page-numbers", "--start-page", 100000000),
                            ("--columns", 1, "--page-length", 3, "--page-numbers", "--page-numbers")):
                with self.subTest(options=options):
                    result = self.run_index(source, destination, *options)
                    self.assertEqual(result.returncode, 2, result.stderr)
                    self.assertEqual(result.stdout, "")
                    self.assertIn("Usage:", result.stderr)
                    self.assertFalse(destination.exists())

    def test_paginated_output_file(self):
        with tempfile.TemporaryDirectory() as directory:
            source = Path(directory) / "input.txt"
            destination = Path(directory) / "paginated.txt"
            source.write_bytes(b"A 1\nB 2\nC 3\n")
            options = ("--columns", 1, "--width", 8, "--page-length", 2)
            self.assert_success(self.run_index(source, destination, *options), "")
            self.assertEqual(destination.read_text(encoding="utf-8"),
                             "A 1\nB 2\n\f\nC 3\n")
            result = self.run_index(source, destination, *options)
            self.assertEqual(result.returncode, 1)
            self.assertIn("already exists", result.stderr)

    def test_historical_paginated(self):
        width, gap, length = 80, 4, 11
        result = self.run_index(FIXTURES / "INDEX.TEXT", "--columns", 2,
                                "--width", width, "--gap", gap,
                                "--page-length", length, "--page-numbers",
                                "--start-page", 16)
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(result.stderr, "")
        pages = result.stdout.split("\f\n")
        self.assertEqual(len(pages), 3)
        entries = []
        for page, number in zip(pages, range(16, 19)):
            rows = page.splitlines()
            self.assertEqual(len(rows), length)
            self.assertEqual(rows[-1].strip(), str(number))
            self.assertTrue(all(len(row) <= 2 * width + gap for row in rows))
            entries.extend(row[:width].rstrip() for row in rows[:-1]
                           if row[:width].strip())
            entries.extend(row[width + gap:] for row in rows[:-1]
                           if len(row) > width + gap)
        self.assertEqual(entries, self.historical_expected().splitlines())


if __name__ == "__main__":
    if len(sys.argv) > 1 and not sys.argv[1].startswith("-"):
        EXECUTABLE = Path(sys.argv.pop(1)).resolve()
    if not EXECUTABLE.is_file():
        sys.exit(f"Executable not found: {EXECUTABLE}")
    unittest.main(verbosity=2)
