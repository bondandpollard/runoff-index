#!/usr/bin/env python3
"""Compare the JavaScript engine with the accepted C++ reference.

From the repository root in Git Bash (requires Python 3 and Node.js):
    python test/web-test/test_engine.py cpp/create_index.exe

Historical fixtures are read in place. Node is only a development dependency.
"""
from pathlib import Path
import json
import random
import subprocess
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[2]
ENGINE = ROOT / "web" / "index-engine.js"
EXECUTABLE = ROOT / "cpp" / "create_index.exe"
NODE_RUNNER = r"""
const fs = require('fs');
const engine = require(process.argv[1]);
const cases = JSON.parse(fs.readFileSync(0, 'utf8'));
const results = cases.map(({records, layout}) => {
    try { return {ok: true, text: engine.generate(records, layout)}; }
    catch (error) { return {ok: false, error: error.message}; }
});
process.stdout.write(JSON.stringify(results));
"""


def run_js(cases):
    result = subprocess.run(
        ["node", "-e", NODE_RUNNER, str(ENGINE)],
        input=json.dumps([{"records": records, "layout": layout}
                          for records, layout in cases]),
        capture_output=True, text=True, encoding="utf-8", timeout=30,
        check=True,
    )
    return json.loads(result.stdout)


def cpp_args(layout):
    """Translate enabled engine settings to the equivalent C++ CLI options."""
    names = {"columns": "--columns", "width": "--width", "gap": "--gap",
             "indent": "--indent", "pageLength": "--page-length",
             "startPage": "--start-page"}
    args = []
    for name, value in layout.items():
        if name == "pageNumbers":
            if value:
                args.append("--page-numbers")
        elif name in ("columns", "pageLength") and value == 0:
            continue
        else:
            args.extend([names[name], str(value)])
    return args


class EngineTests(unittest.TestCase):
    def compare_cases(self, cases):
        results = run_js([(records, layout) for records, layout, _ in cases])
        self.assertEqual(len(results), len(cases))
        with tempfile.TemporaryDirectory() as directory:
            source = Path(directory) / "index.txt"
            for i, ((records, layout, expected), js) in enumerate(zip(cases, results)):
                with self.subTest(case=i, layout=layout):
                    source.write_bytes(records.encode("utf-8"))
                    cpp = subprocess.run(
                        [str(EXECUTABLE), str(source), *cpp_args(layout)],
                        capture_output=True, timeout=15, check=False,
                    )
                    self.assertEqual(cpp.returncode, 0, cpp.stderr.decode("utf-8", "replace"))
                    self.assertEqual(cpp.stderr, b"")
                    text = cpp.stdout.decode("utf-8").replace("\r\n", "\n")
                    self.assertTrue(js["ok"], js)
                    self.assertEqual(js["text"], text)
                    if expected is not None:
                        self.assertEqual(js["text"], expected)

    def historical(self):
        records = (ROOT / "test" / "INDEX.TEXT").read_text(encoding="utf-8")
        expected = (ROOT / "test" / "INDEX_RUNO_entries.txt").read_text(encoding="utf-8")
        self.assertEqual(len(records.splitlines()), 255)
        self.assertEqual(len(expected.splitlines()), 59)
        return records, expected.rstrip("\n") + "\n"

    def test_historical_unsorted(self):
        records, expected = self.historical()
        self.compare_cases([(records, {}, expected)])

    def test_historical_sorted(self):
        _, expected = self.historical()
        records = (ROOT / "original-PRIMOS" / "data" / "INDEX.SRTD").read_text(encoding="utf-8")
        self.assertEqual(len(records.splitlines()), 255)
        self.compare_cases([(records, {}, expected)])

    def test_historical_shuffled(self):
        records, expected = self.historical()
        lines = records.splitlines()
        random.Random(1987).shuffle(lines)
        self.compare_cases([("\n".join(lines) + "\n", {}, expected)])

    def test_historical_formatted(self):
        records, _ = self.historical()
        self.compare_cases([
            (records, {"columns": 1, "width": 35, "indent": 3}, None),
            (records, {"columns": 2, "width": 35, "gap": 3, "indent": 3}, None),
            (records, {"columns": 2, "width": 80}, None),
        ])

    def test_historical_paginated(self):
        records, _ = self.historical()
        self.compare_cases([
            (records, {"columns": 2, "width": 35, "gap": 3, "indent": 3,
                       "pageLength": 28, "pageNumbers": True, "startPage": 16}, None),
            (records, {"columns": 1, "width": 20, "pageLength": 5}, None),
            (records, {"columns": 2, "width": 80, "pageLength": 11,
                       "pageNumbers": True}, None),
        ])

    def test_reference_consolidation(self):
        self.compare_cases([(records, {}, expected) for records, expected in [
            ("A 7\nA 7\nA 7\n", "A 7\n"),
            ("A 4\nA 3\n", "A 3, 4\n"),
            ("A 5\nA 3\nA 4\nA 3\nA 5\n", "A 3 - 5\n"),
            ("A 12\nA 9\nA 2\nA 4\nA 8\nA 10\nA 3\nA 14\nA 15\n",
             "A 2 - 4, 8 - 10, 12, 14, 15\n"),
            ("A 100\nA 12\nA 2\nA 10\n", "A 2, 10, 12, 100\n"),
            ("A 2147483647\nA 2147483645\nA 2147483646\n",
             "A 2147483645 - 2147483647\n"),
            ("A 0001\nA 1\n", "A 1\n"),
        ]])

    def test_input_boundaries(self):
        self.compare_cases([(records, {}, expected) for records, expected in [
            ("", ""), ("CONTROLLER 7", "CONTROLLER 7\n"),
            ("A 2\nA 1\nZ 5\n", "A 1, 2\nZ 5\n"),
            (" A  2  \r\nA\t1\r\nA 3\r\n", "A 1 - 3\n"),
            ("A  B 1\nA B 2\n", "A  B 1\nA B 2\n"),
            ("".join(f"A {page}\n" for page in range(100, 0, -1)), "A 1 - 100\n"),
        ]])

    def test_term_order_and_unicode(self):
        prefix = "X" * 100
        self.compare_cases([
            ("zebra 2\nApple 3\napple 1\nBANANA 4\nApple 2\n", {},
             "Apple 2, 3\napple 1\nBANANA 4\nzebra 2\n"),
            ("PO (locus) 17\nPO (consul) 3\nPO (locus) 14\n", {},
             "PO (consul) 3\nPO (locus) 14, 17\n"),
            (f"{prefix}B 3\n{prefix}A 2\n{prefix}A 1\n", {},
             f"{prefix}A 1, 2\n{prefix}B 3\n"),
            ("😀 3\n\ue000 2\nÉclair 1\néclair 2\nZ 3\n", {},
             "Z 3\nÉclair 1\néclair 2\n\ue000 2\n😀 3\n"),
            ("Éé😀😀😀😀😀😀 1\nZ 2\n", {"columns": 2, "width": 8, "indent": 2}, None),
        ])

    def test_invalid_records(self):
        records = ["\n", "   \n", "123\n", " 123\n", "TERM\n", "TERM zero\n",
                   "TERM 0\n", "TERM -1\n", "TERM +1\n", "TERM 1.5\n",
                   "TERM 12x\n", "TERM 2147483648\n", "TERM 999999999999999999999\n",
                   "BAD\x01TERM 1\n", "BAD\tTERM 1\n", "A 1\u2028\n", "GOOD 1\nBAD 0\n",
                   "A 1\n\n"]
        results = run_js([(record, {}) for record in records])
        with tempfile.TemporaryDirectory() as directory:
            source = Path(directory) / "invalid.txt"
            for record, js in zip(records, results):
                with self.subTest(record=repr(record)):
                    source.write_bytes(record.encode("utf-8"))
                    cpp = subprocess.run([str(EXECUTABLE), str(source)], capture_output=True, timeout=15)
                    self.assertEqual(cpp.returncode, 1)
                    self.assertEqual(cpp.stdout, b"")
                    self.assertFalse(js["ok"])
                    self.assertEqual(js["error"], cpp.stderr.decode("utf-8").strip().removeprefix("Error: "))

    def test_invalid_layout(self):
        layouts = [{"columns": 3}, {"columns": 1, "width": 7},
                   {"columns": 2, "width": 1001}, {"columns": 2, "gap": 0},
                   {"columns": 1, "indent": -1}, {"columns": 1, "width": 8, "indent": 8},
                   {"width": 20}, {"columns": 1, "pageLength": 1},
                   {"columns": 1, "pageLength": 1001}, {"columns": 1, "pageNumbers": True},
                   {"columns": 1, "pageLength": 3, "startPage": 2},
                   {"columns": 1, "pageLength": 3, "pageNumbers": True, "startPage": 0},
                   {"columns": 1, "pageLength": 3, "pageNumbers": True, "startPage": 100000000}]
        results = run_js([("A 1\n", layout) for layout in layouts])
        with tempfile.TemporaryDirectory() as directory:
            source = Path(directory) / "index.txt"
            source.write_bytes(b"A 1\n")
            for layout, js in zip(layouts, results):
                with self.subTest(layout=layout):
                    cpp = subprocess.run([str(EXECUTABLE), str(source), *cpp_args(layout)],
                                         capture_output=True, timeout=15)
                    self.assertEqual(cpp.returncode, 2)
                    self.assertEqual(cpp.stdout, b"")
                    self.assertFalse(js["ok"])
        # Object API validation does not correspond to CLI token parsing.
        extra = [{"unknown": 1}, {"columns": "2"}, {"columns": 1, "width": 8.5},
                 {"columns": 1, "pageNumbers": "false"}, None, []]
        for result in run_js([("A 1\n", layout) for layout in extra]):
            self.assertFalse(result["ok"])

    def test_wrapping(self):
        self.compare_cases([
            ("ALPHA BETA 1\nALPHA BETA 3\nALPHA BETA 5\n",
             {"columns": 1, "width": 13}, "ALPHA BETA 1,\n    3, 5\n"),
            ("ABCDEFGH 1\n", {"columns": 1, "width": 10}, "ABCDEFGH 1\n"),
            ("ABCDEFGHIJKLMNO 1\n", {"columns": 1, "width": 8, "indent": 2},
             "ABCDEFGH\n  IJKLMN\n  O 1\n"),
            ("ALPHA BETA 1\n", {"columns": 1, "width": 8, "indent": 0}, "ALPHA\nBETA 1\n"),
            ("", {"columns": 2}, ""),
        ])

    def test_column_balance(self):
        layout = {"columns": 2, "width": 8, "gap": 3, "indent": 2}
        self.compare_cases([
            ("D 4\nB 2\nA 1\nC 3\n", layout, "A 1        C 3\nB 2        D 4\n"),
            ("E 5\nD 4\nB 2\nA 1\nC 3\n", layout, "A 1        D 4\nB 2        E 5\nC 3\n"),
            ("AABCDEFGHIJKLMNO 1\nB 2\nC 3\nD 4\n", layout,
             "AABCDEFG   B 2\n  HIJKLM   C 3\n  NO 1     D 4\n"),
            ("A 1\nZABCDEFGHIJKLMNO 1\n", layout,
             "A 1        ZABCDEFG\n             HIJKLM\n             NO 1\n"),
            ("ALPHA BETA 1\n", layout, "ALPHA\n  BETA 1\n"),
        ])

    def test_pagination(self):
        self.compare_cases([
            ("D 4\nA 1\nC 3\nB 2\nE 5\n", {"columns": 1, "pageLength": 2},
             "A 1\nB 2\n\f\nC 3\nD 4\n\f\nE 5\n"),
            ("A 1\nB 2\nC 3\nD 4\nE 5\nF 6\nG 7\n",
             {"columns": 2, "width": 8, "gap": 3, "pageLength": 2},
             "A 1        C 3\nB 2        D 4\n\f\nE 5        G 7\nF 6\n"),
            ("A 1\nB 2\nC 3\n", {"columns": 2, "width": 8, "gap": 3, "pageLength": 10},
             "A 1        C 3\nB 2\n"),
            ("A 1\nB 2\nCDEFGHIJK 3\nD 4\n",
             {"columns": 1, "width": 8, "indent": 2, "pageLength": 3},
             "A 1\nB 2\n\f\nCDEFGHIJ\n  K 3\nD 4\n"),
            ("A 1\nB 2\nCDEFGHIJK 3\nD 4\n",
             {"columns": 2, "width": 8, "gap": 3, "indent": 2, "pageLength": 3},
             "A 1        CDEFGHIJ\nB 2          K 3\n           D 4\n"),
            ("ABCDEFGHIJKLMNO 1\nZ 2\n", {"columns": 1, "width": 8, "indent": 2, "pageLength": 2},
             "ABCDEFGH\n  IJKLMN\n\f\n  O 1\nZ 2\n"),
            ("ABCDEFGHIJKLMNOPQRSTU 1\nZ 2\n",
             {"columns": 2, "width": 8, "gap": 3, "indent": 2, "pageLength": 2},
             "ABCDEFGH     OPQRST\n  IJKLMN     U 1\n\f\nZ 2\n"),
        ])

    def test_page_numbers(self):
        self.compare_cases([
            ("A 1\nB 2\nC 3\n", {"columns": 1, "width": 8, "pageLength": 3,
                                    "pageNumbers": True, "startPage": 16},
             "A 1\nB 2\n   16\n\f\nC 3\n\n   17\n"),
            ("A 1\nB 2\nC 3\nD 4\nE 5\n", {"columns": 2, "width": 8, "gap": 3,
                                              "pageLength": 3, "pageNumbers": True, "startPage": 16},
             "A 1        C 3\nB 2        D 4\n        16\n\f\nE 5\n\n        17\n"),
            ("A 1\nB 2\n", {"columns": 1, "width": 8, "pageLength": 2, "pageNumbers": True},
             "A 1\n   1\n\f\nB 2\n   2\n"),
            ("", {"columns": 2, "pageLength": 2, "pageNumbers": True}, ""),
        ])

    def test_randomised_cross_implementation(self):
        rng = random.Random(1987)
        terms = ["Apple", "apple", "A B", "A  B", "Z", "Éclair", "😀", "X" * 95,
                 "BETA (test)", "C", "INDEX ENTRY", "WHAT NOW"]
        cases = []
        for _ in range(200):
            records = [f"{rng.choice(terms)} {rng.randint(1, 40)}" for _ in range(rng.randint(0, 150))]
            rng.shuffle(records)
            records = "\n".join(records) + ("\n" if records and rng.choice([True, False]) else "")
            columns = rng.choice([0, 1, 2])
            layout = {}
            if columns:
                width = rng.randint(8, 60)
                layout = {"columns": columns, "width": width, "gap": rng.randint(1, 8),
                          "indent": rng.randint(0, width - 1)}
                if rng.choice([True, False]):
                    layout["pageLength"] = rng.randint(2, 35)
                    if rng.choice([True, False]):
                        layout["pageNumbers"] = True
                        layout["startPage"] = rng.randint(1, 99999999)
            cases.append((records, layout, None))
        self.compare_cases(cases)


if __name__ == "__main__":
    if len(sys.argv) > 1 and not sys.argv[1].startswith("-"):
        EXECUTABLE = Path(sys.argv.pop(1)).resolve()
    if not EXECUTABLE.is_file():
        sys.exit(f"Executable not found: {EXECUTABLE}")
    if not ENGINE.is_file():
        sys.exit(f"Engine not found: {ENGINE}")
    unittest.main(verbosity=2)
