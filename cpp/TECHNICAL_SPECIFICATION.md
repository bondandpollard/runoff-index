# RUNOFF Index Formatter — C++ Technical Specification

**Version:** 1.3 — C++ release 1.00 (tested implementation 0.04)  
**Date:** 9 December 2026  
**Functional specification:** [FUNCTIONAL_SPECIFICATION.md](../documents/FUNCTIONAL_SPECIFICATION.md)

## 1. Implementation and build

A standalone C++17 console application, `cpp/create_index.cpp`, using only standard libraries. No PRIMOS, CPL, RUNOFF, database or external runtime service dependency. Compile from the repository root in Git Bash:

```bash
g++ -std=c++17 -Wall -Wextra -pedantic cpp/create_index.cpp -o cpp/create_index.exe
```

Run with an input file and optional output filename:

```bash
./cpp/create_index.exe test/INDEX.TEXT
./cpp/create_index.exe test/INDEX.TEXT index_output.txt
./cpp/create_index.exe test/INDEX.TEXT index_paginated.txt --columns 2 --width 35 --gap 3 --indent 3 --page-length 28 --page-numbers --start-page 16
```

In Windows Command Prompt, use `cpp\create_index.exe` instead. Omit the output filename to use stdout; shell redirection is controlled by the shell and can overwrite existing files independently of the application's protection.

## 2. Data model and processing

| Type/function | Responsibility |
|---|---|
| `Index` | `std::map<std::string, std::set<int>, TermOrder>`: exact terms and distinct numerically ordered page references. |
| `upper_ascii`, `TermOrder` | ASCII case-insensitive alphabetical comparison with exact-string tie-break. |
| `read_record`, `read_index` | Split trailing decimal page token from term, trim boundary spaces/tabs, check term controls and parse positive `int` using `std::from_chars`; report record errors with line numbers. |
| `write_sequence`, `write_references`, `write_index` | Consolidate consecutive references and generate plain output. |
| `Layout` | Columns, column width, gap, indentation, page length, start page and footer flag. |
| `text_width`, `column_end`, `wrap_entry` | Approximate width by UTF-8 code points; wrap on spaces or split overlong words at character boundaries for valid UTF-8. |
| `write_columns` | Render consecutive flattened lines into left and right columns, padding left when necessary. |
| `column_limit`, `final_split` | Select complete-entry boundaries within capacity and balance the last page where feasible. |
| `write_paginated_index`, `write_formatted_index`, `write_output` | Render numbered or unnumbered pages, unpaginated formatted output or original plain output. |
| `Options`, `option_number`, `parse_options` | Parse and validate filenames and layout switches. |
| `write_index_file`, `main` | Protect destination, handle streams and report errors with exit status. |

All input is validated before output begins. Dynamic containers remove the historical fixed reference and string capacities, subject to available memory. Consolidation scans the ordered unique page references once per term.

## 3. Command-line options

```text
create_index <input-file> [output-file] [--columns 1|2] [--width N]
  [--gap N] [--indent N] [--page-length N] [--page-numbers] [--start-page N]
```

| Option | Default | Valid values |
|---|---:|---|
| `--columns` | disabled (plain output) | 1 or 2 |
| `--width` | 40 | 8–1000 |
| `--gap` | 4 | 1–1000 |
| `--indent` | 4 | 0–999, strictly less than width |
| `--page-length` | disabled | 2–1000 lines |
| `--page-numbers` | disabled | Flag, no argument |
| `--start-page` | 1 | 1–99,999,999 |

Layout options require `--columns`. Page numbers require `--page-length`; an explicit starting page requires `--page-numbers`. Unknown, duplicated or missing options are errors.

## 4. Formatting and pagination

Wrap each consolidated entry once. Store physical lines and the exclusive end offset of each entry. Unpaginated two-column layout chooses the entry boundary nearest equal physical line counts; ties favour a longer left column. Pagination reserves one footer line when numbered, fills each column to the last complete-entry boundary within the body capacity, and splits a long entry only when no such boundary is available. The final two-column page is rebalanced using a feasible entry boundary, with left winning ties. Empty input produces no output, including no footer. No trailing form feed or blank page is generated. Between pages write a form feed (`\f`) and newline; the separator does not count toward page length. For numbered pages, pad unused body rows with newlines and centre the decimal page number across the full layout width (if it exceeds the available width, print without truncation). Unnumbered pages are not padded. Output text is subject to the platform's ordinary text-mode line ending translation.

## 5. Error handling and limitations

Exit status 0: success; 1: input, validation or output failure; 2: invalid command line. Errors go to stderr. Named destinations are checked with `std::filesystem::symlink_status`; existing files, directories and symbolic links are rejected. This is not an atomic exclusive-create operation; assumes no other process creates the destination between check and open. I/O failure can leave an incomplete output file. Do not treat it as successful. UTF-8 width estimation is not full Unicode display-width calculation or UTF-8 validation. Case folding is ASCII-only. Long page ranges can wrap. Input and rendered layout are held in memory. Form feeds are logical separators, not an exact reproduction of original RUNOFF printer output.

## 6. Regression and acceptance testing

From the repository root:

```bash
python test/cpp-test/test_index.py cpp/create_index.exe
```

| Version | Test methods | Recorded result |
|---|---:|---|
| 0.01 | 21 | Windows: all passed, 1.814 s. |
| 0.02 | 30 | Windows: OK, 2 symbolic link subtests skipped, 1.355 s. |
| 0.03 | 46 | Windows: OK, 2 symbolic link subtests skipped, 2.424 s. Manual two-column output checked against all 59 reference entries. |
| 0.04 | 61 | Linux: all passed, including symbolic link tests; compiler produced no warnings. Windows: OK, 2 symbolic link subtests skipped, 2.786 s. Manual pagination acceptance passed. |

Version 0.04 retains all 46 previous methods and adds 15 for single/two-column pagination, final-page balancing, preserving entries, oversized entries, exact fit, numbered footers, empty input, invalid options, output file protection and historical paginated reconstruction. Linux historical tests use reconstructed copies of the 255 records (sorted and reordered) and the 59-entry reference checked against the developer's Windows output. Local Windows tests use the actual repository fixtures directly. Windows may skip symbolic link subtests if the required privilege is unavailable.

### Final C++ acceptance — 9 December 2026

The developer reported `Ran 61 tests in 2.786s` and `OK (skipped=2)` on Windows. Both skipped subtests were the existing and dangling symbolic link cases (`WinError 1314`, privilege not held); these passed in the recorded Linux run. No test failures or errors were reported. This is not a claim that Windows exercised the skipped cases.

To reproduce the manual acceptance test, use the following options with the historical input and a new output filename. The original acceptance output is retained as `test/cpp-test/index_paginated.txt`; it must not be overwritten. Ensure the new destination does not already exist before running the command:

```bash
./cpp/create_index.exe test/INDEX.TEXT index_paginated_acceptance.txt --columns 2 --width 35 --gap 3 --indent 3 --page-length 28 --page-numbers --start-page 16
```

The supplied output contains two pages, each 28 physical lines including its footer, numbered 16 and 17, separated by one form feed. The final page has three physical body lines in the left column and four in the right. Splitting each page at the configured column boundaries and joining hanging continuation lines reproduces all 59 entries in the verified plain output, in order. The earlier unpaginated manual test likewise reproduced all entries. These are logical index and layout tests, not verification of physical printing or exact RUNOFF typography.

The C++ implementation is accepted for the agreed scope and designated release 1.00. The source version history ends at 0.04, the tested implementation; no executable logic or test scripts have been changed during this documentation finalisation. The accepted C++ and browser implementations have been committed and published in the GitHub repository. The release designation does not assert that a Git tag has been created. The C++ application is the reference implementation for the accepted JavaScript engine. See the [Web Technical Specification](../web/TECHNICAL_SPECIFICATION.md) for cross-implementation and browser test results. The C++ source and test suite remain unchanged.

The original test data and archival files must not be changed to make a test pass.
