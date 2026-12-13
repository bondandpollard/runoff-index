# RUNOFF Index Formatter

**Original developer:** Ian Bond  
**Developed:** September 1987, Computer Services Department, Manchester Polytechnic (now Manchester Metropolitan University)  
**Original environment:** Prime computer running PRIMOS; Pascal and Command Procedure Language (CPL)  
**Recovered:** December 2026  
**Release:** 1.00 — accepted C++ implementation 0.04 and browser implementation 0.01, 9 December 2026

## Licence

Copyright (c) 1987 Ian Bond — original Pascal software and documentation.
Copyright (c) 2026 Bond & Pollard Ltd — restored and modernised implementations.

Released under the MIT Licence. See [LICENSE](LICENSE) for details.

## 1. Introduction


I wrote this application in 1987, aged 18, whilst undertaking a Manpower Services Commission-funded NCC Data Processing Threshold Diploma course, with a work placement at Manchester Polytechnic. I provided the software to the Polytechnic for its use and retained ownership of the original Pascal software.

The Polytechnic needed to produce properly formatted indexes for student theses. The Digital Standard RUNOFF installation used at the Polytechnic did not provide the required facility for consolidating consecutive page references into ranges.

Rather than replace the existing document formatting software, I developed a Pascal program to perform the missing processing. The program uses the PRIMOS `SORT` utility to group index records and generates a RUNOFF input file, which RUNOFF subsequently formats into a two-column index. A CPL script automates the complete process.

The original electronic files were recovered in December 2026 from photographs of the surviving printed listings, with the assistance of AI. The original compiler listing records a successful compilation on 17 September 1987 using Pascal revision 20.2.4, with `0000 ERRORS`.

This README is modern documentation based on the recovered material and the original developer's account. It is not an original 1987 document.

**Restoration status:** The original source, script and all three historical output stages have been recovered and cross-checked. The restored Free Pascal application has been compiled and run. The standalone C++ application is complete for the agreed scope and has passed regression and manual acceptance testing. The JavaScript browser application is complete for the agreed scope, has passed engine and browser regression tests, and has been accepted locally by the developer. The accepted C++ and browser implementations have been committed and published in the GitHub repository. The developer confirmed on 9 December 2026 that the website is up to date. Separate deployed-site acceptance results have not yet been recorded.

Website resources:

- [Launch RUNOFF Index](https://www.bondpollard.co.uk/applications/runoff-index/index.html)
- [GitHub Pages version](https://bondandpollard.github.io/runoff-index/web/)
- [Technical article — From RUNOFF to JavaScript: Restoring a 1987 Index Formatter](https://www.bondpollard.co.uk/blog15.php)
- [Applications](https://www.bondpollard.co.uk/applications.php) and [Downloads](https://www.bondpollard.co.uk/downloads.php)

Modern specifications:

- [Functional Specification](documents/FUNCTIONAL_SPECIFICATION.md)
- [C++ Technical Specification](cpp/TECHNICAL_SPECIFICATION.md)
- [Web Technical Specification](web/TECHNICAL_SPECIFICATION.md)

## 2. Functional overview

### 2.1 Purpose

The application converts a list of index terms and their associated page references into an alphabetically ordered document index. A term may occur several times on one page and on several different pages.

The processing must:

1. Identify the index term and extract the page number from each record.
2. Group all references belonging to the same term.
3. Sort the terms alphabetically and the references into ascending **numerical** order.
4. Eliminate duplicate references for the same term.
5. Consolidate sequences of three or more consecutive page numbers into a range.
6. Retain isolated references and sequences of exactly two consecutive page numbers as individual numbers.
7. Produce one entry for each distinct index term.
8. Format the consolidated index for inclusion in a document.

The utility processes existing index records; it does not read thesis documents, determine which terms should be indexed, or generate their original page references. The historical implementation uses RUNOFF instructions to format the final index. Both modern implementations perform the layout directly, without RUNOFF.

### 2.2 Input data — `INDEX.TEXT`

The input is a sequential text file containing one index term and one decimal page reference per line. Terms may contain spaces and parenthesised qualifiers. For consistent grouping, each occurrence of a term should use the same spelling, case and internal spacing.

Example (selected records from the original input):

```text
CONTROLLER 1
CONTROLLER 2
CONTROLLER 3
CONTROLLER 4
CONTROLLER 5
CONTROLLER 18
```

The original data contains repeated records. No manual removal of duplicates is necessary. In the original Pascal record format, a single space separates the term from the page number and the record must end with the page-number digits. The modern C++ parser accepts spaces or tabs as separators, trims boundary whitespace, accepts LF and CRLF, and accepts a final line without a newline. Page references must be positive decimal integers. Blank or malformed records are rejected; an empty input file is permitted. Terms with different case remain distinct, although alphabetical sorting ignores ASCII case.

### 2.3 Reference consolidation rules

| Input references for one term | Output references |
|---|---|
| `7` | `7` |
| `7, 7, 7` | `7` |
| `3, 4` | `3, 4` |
| `3, 4, 5` | `3 - 5` |
| `3, 3, 4, 5, 5` | `3 - 5` |
| `3, 4, 5, 8, 9` | `3 - 5, 8, 9` |
| `12, 2, 4, 3` | `2 - 4, 12` |
| `2, 3, 4, 8, 9, 10` | `2 - 4, 8 - 10` |

The range endpoints are inclusive. Duplicate elimination is performed before determining the effective length of a consecutive sequence. The same page number may legitimately appear under different terms.

### 2.4 Final output

RUNOFF formats the original consolidated index into a document suitable for printing. The recovered 1987 `INDEX.RUNO` occupies two pages; the first contains two columns and the second contains the remaining six entries. Long entries can wrap across lines.

Selected entries from the original final output (shown here without column layout):

```text
CONSUL 1, 2, 4, 7, 13, 17
CONTROLLER 1 - 5, 18
LOCUS 3, 12 - 19
PLOT 3, 8 - 10, 12 - 19
TRANSFER FUNCTION 2 - 6, 8 - 12, 18, 19
WHAT NOW 1 - 3, 5, 6, 9, 10, 14 - 19
```

The C++ application provides the same logical entries as plain text or optional single- or two-column formatted output, with configurable wrapping, hanging indentation, pagination and page numbering. Exact historical printer typography is not a requirement.

## 3. Technical overview

### 3.1 Original application architecture

```text
INDEX.TEXT
    |
    v
PRIMOS SORT
    |
    v
INDEX.SRTD
    |
    v
CREATE_INDEX (Pascal)
    |
    v
INDEX.RUNI
    |
    v
RUNOFF
    |
    v
INDEX.RUNO
```

`BUILD.CPL` controls all three processing stages. The Pascal application performs only the specialised index consolidation, reusing the existing operating system sort facility and document formatter.

### 3.2 Repository files

| File or directory | Purpose |
|---|---|
| [`original-PRIMOS/CREATE_INDEX.PASCAL`](original-PRIMOS/CREATE_INDEX.PASCAL) | Original 245-line Pascal source, transcribed from the compiler listing. |
| [`original-PRIMOS/CPL/BUILD.CPL`](original-PRIMOS/CPL/BUILD.CPL) | PRIMOS script to sort and format the index. Does not compile the Pascal program. |
| [`original-PRIMOS/data/INDEX.TEXT`](original-PRIMOS/data/INDEX.TEXT) | Original unsorted input data. |
| [`original-PRIMOS/data/INDEX.SRTD`](original-PRIMOS/data/INDEX.SRTD) | Sorted intermediate data; direct input to the Pascal program. |
| [`original-PRIMOS/data/INDEX.RUNI`](original-PRIMOS/data/INDEX.RUNI) | RUNOFF source generated by the original Pascal program. |
| [`original-PRIMOS/data/INDEX.RUNO`](original-PRIMOS/data/INDEX.RUNO) | Final formatted index, generated by RUNOFF; layout approximately reconstructed. |
| [`original-PRIMOS/archive/`](original-PRIMOS/archive/) | Photographic evidence and PDF listings. |
| [`pascal/create_index.pas`](pascal/create_index.pas) | Restored Free Pascal implementation. |
| [`cpp/create_index.cpp`](cpp/create_index.cpp) | Standalone C++17 implementation. |
| [`cpp/compile`](cpp/compile) | Local compilation script. |
| [`documents/`](documents/) | Shared functional specification and reference documentation. |
| [`test/INDEX.TEXT`](test/INDEX.TEXT) | Shared historical input fixture. |
| [`test/INDEX_RUNO_entries.txt`](test/INDEX_RUNO_entries.txt) | Modern comparison file: final entries in reading order, one per line, with normalised spacing. |
| [`test/pascal-test/`](test/pascal-test/) | Pascal test working directory. |
| [`test/cpp-test/test_index.py`](test/cpp-test/test_index.py) | Automated C++ regression tests. |
| [`web/index.html`](web/index.html) | Browser application entry point. |
| [`web/index-engine.js`](web/index-engine.js) | Independent JavaScript index and layout engine. |
| [`web/index.js`](web/index.js) | Browser input, layout controls, preview, download and print. |
| [`web/index.css`](web/index.css) | Responsive layout and print styles. |
| [`test/web-test/test_engine.py`](test/web-test/test_engine.py) | Cross-implementation engine regression tests. |
| [`test/web-test/test_browser.py`](test/web-test/test_browser.py) | Automated browser regression tests. |

The original executable is not available. Recovery notes are retained under `original-PRIMOS/data/` and `original-PRIMOS/documentation/`. Generated executables and test outputs are not historical reference files.

### 3.3 Original constants and global variables

| Constant | Value | Purpose |
|---|---:|---|
| `F` | 2 | Minimum field width for writing a page reference. |
| `Y` | 65 | Maximum declared string length and size of temporary character arrays. |
| `Z` | 30 | Capacity of the reference array for a single index term, including duplicates. |

| Variable | Type | Purpose |
|---|---|---|
| `input_buffer` | `STRING[Y]` | Current record read from `INDEX.SRTD`. |
| `ref_no_store` | `ARRAY[1..Z] OF INTEGER` | Numerical references for the current term. |
| `key` | `STRING[Y]` | Current index key, including the separator before the page number. |
| `next_key` | `STRING[Y]` | Index key extracted from the newly read record. |
| `input_file`, `output_file` | `TEXT` | File handles for `INDEX.SRTD` and `INDEX.RUNI`. |

### 3.4 Original program structure

The original program comprises 12 procedures, two functions and the main control block. Line numbers correspond to the recovered compiler listing.

| Line | Routine | Responsibility |
|---:|---|---|
| 14 | `head` | Writes the initial RUNOFF formatting commands. |
| 23 | `initialize` | Opens input and output files and calls `head`. |
| 30 | `terminate` | Closes both files. |
| 36 | `init_ref` | Initialises the reference array to zero. |
| 44 | `KEYLEN` | Determines key length by scanning trailing digits backwards. |
| 65 | `store_key` | Extracts the current key using `SUBSTR`. |
| 73 | `store_next_key` | Extracts the next key for comparison. |
| 81 | `POWER10` | Calculates integer powers of ten. |
| 96 | `store_ref` | Converts trailing digit characters into a numerical reference and stores it. |
| 117 | `read_record` | Reads the next input record. |
| 122 | `sort_ref_nos` | Sorts the current group's references numerically using pairwise comparisons and exchanges. |
| 140 | `wr_ref` | Writes a page reference using field width `F`. |
| 145 | `process_key` | Outputs the consolidated references for one term. |
| 203 | `process_body` | Reads and groups records using control-break processing. |
| 241 | Main control | Calls `initialize`, `process_body` and `terminate`. |

### 3.5 Original processing logic

**Alphabetical sorting:** `BUILD.CPL` calls the PRIMOS sort utility with the original specification `1 25 AU`. On the recovered dataset, sorting by the uppercased first 25 characters reproduces the observed intermediate file exactly. The complete historical PRIMOS collation rules have not been verified. Because the page references are text at this stage, `10` can precede `2`.

**Control-break processing:** `process_body` reads the first record and establishes the current key. As successive records are read, their keys are compared with the current key. Matching records are accumulated in `ref_no_store`. When a different key is encountered, the accumulated group is processed, the array is reinitialised, and the new group is started. The intention is to process the final group at end of file; the original EOF handling requires specific testing.

**Numerical conversion:** `store_ref` extracts the trailing digits and reconstructs the integer using positional powers of ten. Line 112 subtracts `176` from `ORD(temp_ref[l])`. This is consistent with Prime's apparent high-bit character representation of digit zero (`48 + 128`), rather than ordinary ASCII. The original value is preserved in the historical source.

**Range processing:** `process_key` sorts the stored references, writes the key and first reference, and scans the sorted array. Equal adjacent references are ignored. The counter `no_in_seq` records the number of consecutive increments of one. When a gap occurs, or the end of the group is reached, a sequence of at least two increments (three distinct page references) is output as a range. A sequence of one increment is output as two separate references. Non-consecutive references are separated by commas.

The Pascal program processes one group at a time rather than storing the entire input file. For `k` references in a group, its exchange-based numerical sorting routine takes O(k²) comparisons, while the subsequent consolidation scan takes O(k) time. Storage for references is bounded by `Z`.

### 3.6 RUNOFF source generation

The `head` procedure writes these five literal directives to `INDEX.RUNI`:

```text
.FILE INDEX.RUNO
.PAGEN 16
.COLUMNS 2
.SM 12
.CM 10
```

Each consolidated entry is preceded by `.PARAGRAPH -5`. The output filename, page numbering, two-column layout and other formatting parameters are fixed in the Pascal source. Their exact interpretation by the historical RUNOFF installation has not been independently emulated.

For example:

```text
.PARAGRAPH -5
CONTROLLER  1 -  5, 18
.PARAGRAPH -5
TRANSFER FUNCTION  2 -  6,  8 - 12, 18, 19
```

`INDEX.RUNI` is the output of the Pascal program, whereas **`INDEX.RUNO` is the final output of the complete original application**.

### 3.7 Modern C++ implementation

The C++ application replaces the complete index-processing pipeline with one executable, using standard C++17 libraries. It reads unsorted input directly, validates all records and uses a `std::map` of terms containing `std::set` collections of numerical page references. This removes the separate sort stage, fixed 65-character string capacity and fixed 30-reference array. A single scan of each ordered set consolidates references into the original page ranges. The optional layout stage wraps the entries, balances the columns and generates logical pages and page numbers.

The original PRIMOS and restored Pascal source files remain separate. The C++ program is the reference for the JavaScript implementation. See the [C++ Technical Specification](cpp/TECHNICAL_SPECIFICATION.md) for the data model, routines, options and limitations.

### 3.8 Modern browser implementation

The JavaScript engine implements the same index consolidation and logical formatting rules as C++. It uses a `Map` of terms containing `Set` collections of page numbers, with explicit numerical sorting and ASCII case-insensitive term ordering. Its public `IndexEngine.generate(input, options)` interface is independent of the DOM and can be tested under Node.js. The browser interface reads local UTF-8 text files, displays results as literal text, downloads the generated output and invokes the browser print facility. All processing takes place in the browser; no records are sent to a server. See the [Web Technical Specification](web/TECHNICAL_SPECIFICATION.md).

## 4. User guide

### 4.1 Original PRIMOS environment (1987)

Prerequisites: PRIMOS, the compatible Pascal compiler and runtime, PRIMOS `SORT`, RUNOFF and a compiled `CREATE_INDEX` program. The original executable and an exact compilation command have not survived. The compiler listing records the selected options `CREATE_INDEX.PASCAL -List`, but the complete build and link commands are not known.

1. Place the original source, CPL script and `INDEX.TEXT` in the working directory.
2. Compile and link `CREATE_INDEX.PASCAL` using the appropriate historical Pascal tools, if no runnable program is available.
3. Ensure that `INDEX.TEXT` contains the required term/page records in the format described above.
4. Back up any existing generated files that must be retained. The pipeline writes fixed output filenames and the Pascal program explicitly rewrites `INDEX.RUNI`.
5. At PRIMOS command level, invoke `CPL BUILD.CPL`.
6. The script sorts the input, displays `Index being formatted ....`, runs the Pascal application, and invokes RUNOFF.
7. Inspect `INDEX.RUNO` and print or otherwise incorporate the formatted index into the document using the site's normal document production procedure.

The historical `BUILD.CPL` script is reproduced below:

```text
/* CPL PROGRAM TO SORT AND FORMAT
/* RUNOFF INDEX
/*
&DATA SORT -BRIEF
  INDEX.TEXT INDEX.SRTD
  1 25 AU
&END
TYPE ''
TYPE 'Index being formatted ....'
TYPE ''
R CREATE_INDEX
RUNOFF INDEX.RUNI
&RETURN
```

These instructions describe the original workflow; they have not been re-executed under PRIMOS during the restoration. `BUILD.CPL` orchestrates processing, not compilation.

### 4.2 Running the original Pascal stage independently

In the historical environment, prepare `INDEX.SRTD` using the sort utility, then execute the compiled application with `R CREATE_INDEX`. The application reads the sorted file and writes `INDEX.RUNI` without interactive data entry. RUNOFF is only needed for the subsequent document formatting stage.

For modern Free Pascal, use the separate restored source in `pascal/`, not the original PRIMOS source. The developer has compiled and run the restoration; detailed Pascal regression results are not recorded in this C++ release documentation.

### 4.3 Viewing the recovered results on a modern computer

No compiler, emulator or RUNOFF installation is required to inspect the recovered files. Open them in a plain-text editor. Use a monospaced font for `INDEX.RUNO` and disable automatic wrapping if necessary to view the columns. The modern `test/INDEX_RUNO_entries.txt` comparison file is easier to read in a single column.

### 4.4 Compiling and running the C++ application

From the repository root, using Git Bash on Windows:

```bash
g++ -std=c++17 -Wall -Wextra -pedantic cpp/create_index.cpp -o cpp/create_index.exe
```

Display the consolidated index on the console:

```bash
./cpp/create_index.exe test/INDEX.TEXT
```

Write the consolidated index directly to a new file:

```bash
./cpp/create_index.exe test/INDEX.TEXT index_output.txt
```

Generate a two-column index, with hanging indentation and numbered pages starting at 16:

```bash
./cpp/create_index.exe test/INDEX.TEXT index_paginated.txt --columns 2 --width 35 --gap 3 --indent 3 --page-length 28 --page-numbers --start-page 16
```

In Windows Command Prompt, use `cpp\create_index.exe` instead. On other platforms use a C++17 compiler and the appropriate executable name and path. A named output destination must not already exist. Select a new filename or deliberately remove the previous generated output before repeating a command. Shell redirection (`>`) is not protected by the application. Use a monospaced text editor with automatic wrapping disabled when viewing column output. Form feeds indicate logical page breaks; their display or printing depends on the viewer.

### 4.5 C++ options

| Option | Default | Description |
|---|---|---|
| `--columns` | Plain output | `1` or `2` formatted columns. |
| `--width` | 40 | Column width, 8–1000 characters. |
| `--gap` | 4 | Inter-column separation, 1–1000 spaces. |
| `--indent` | 4 | Hanging indentation, 0–999 and less than width. |
| `--page-length` | Disabled | 2–1000 lines per page, including footer if enabled. |
| `--page-numbers` | Disabled | Centre sequential page numbers in the footer. |
| `--start-page` | 1 | Initial page number, 1–99,999,999. |

Layout switches require `--columns`. Numbered pages require `--page-length`; `--start-page` requires `--page-numbers`. Omit the layout options to preserve one entry per line. Exit status: 0 success, 1 input/validation/output error, 2 invalid command line. Errors are written to standard error.

### 4.6 Running the browser application

Open `web/index.html` in a modern browser. Keep `index-engine.js`, `index.js` and `index.css` in the same directory. No installation, registration, Node.js or server is required for local use.

1. Enter or paste records, select **Load text file** to import a UTF-8 file, or select **Load sample** to try the built-in fictional example.
2. Select Plain index, Single column or Two columns (the browser defaults to two columns). For formatted output, set the width and hanging indentation; for two columns set the separation as well.
3. Optionally enable pagination, choose the lines per page, enable page numbers and select a starting page.
4. Select **Generate index**, correct any errors and inspect the preview.
5. Choose an output filename and select **Download text**. The browser manages the download location and duplicate filenames. Select **Print index** to use the browser print dialog; choose paper size, orientation and scale to suit the layout.

Changing the records or layout invalidates the previous result. Generate again before downloading or printing. Invalid UTF-8 imports retain the previous records. An empty input generates an empty downloadable file with no printable pages. Use a monospaced text editor to view downloaded column output. Form feeds separate logical pages; physical printing depends on the browser and printer settings.

## 5. Testing and verification

### 5.1 Original regression dataset

The complete historical input and output files provide a regression test for future implementations.

| Measure | Recovered result |
|---|---:|
| Input records | 255 |
| Sorted records | 255 |
| Distinct index terms | 59 |
| Unique term/page combinations | 175 |
| Redundant duplicate occurrences | 80 |
| Page references | 1–19 |
| Maximum references for one term (`TRANSFER FUNCTION`) | 30 |
| RUNOFF source lines | 123 |
| Final formatted index entries | 59 |

Independent checks in December 2026 established that:

- Sorting the recovered input by the uppercased first 25 characters gives the recovered `INDEX.SRTD` in the same record order. All 255 records, including duplicates, are preserved.
- Independently grouping terms, sorting distinct numerical references and compressing ranges gives all 59 entries found in `INDEX.RUNI` after normalising numeric padding.
- All 59 normalised entries agree with `test/INDEX_RUNO_entries.txt`, derived from the final printed index.

These checks establish the expected results of the original dataset; they are distinct from compiling or executing the restored Pascal program.

### 5.2 Regression test procedure

For the restored Pascal version, work with copies of the historical data in a separate working directory. Compare sorted records with `INDEX.SRTD`, including duplicate multiplicities. Compare generated `INDEX.RUNI` with the recovered reference: five header directives, 59 paragraph directives, all keys in order and all numerical references and range separators. Compare normalised line endings and padding, then investigate remaining differences. The C++ implementation instead reads the historical input directly and compares its logical entries against the normalised expected file. Exact historical printer layout is a separate concern.

Run the C++ automated regression tests from the repository root:

```bash
python test/cpp-test/test_index.py cpp/create_index.exe
```

The tests use the existing shared fixtures `test/INDEX.TEXT`, `test/INDEX_RUNO_entries.txt` and `original-PRIMOS/data/INDEX.SRTD`. They exercise empty and single-record input, final terms, duplicates, pairs, ranges, numerical and alphabetical ordering, long terms, large groups, CRLF, integer limits, invalid input, output protection, wrapping, column balance, pagination and numbering. Do not alter the historical fixtures to make a test pass.

### 5.3 C++ development and acceptance results — 9 December 2026

| Implementation version | Change | Windows regression result |
|---|---|---|
| 0.01 | Index consolidation | 21 methods passed, 1.814 s. |
| 0.02 | Named output file and overwrite protection | 30 methods, OK (2 subtests skipped), 1.355 s. |
| 0.03 | Column formatting, wrapping and hanging indentation | 46 methods, OK (2 subtests skipped), 2.424 s. |
| 0.04 | Pagination and page numbering | 61 methods, OK (2 subtests skipped), 2.786 s. |

The two skipped Windows subtests concern existing and dangling symbolic links; Windows did not grant the required creation privilege. The previously recorded Linux run passed all 61 methods, including both symbolic link cases, and compilation produced no warnings. Linux historical tests used reconstructed copies of the recovered records and reference entries; the developer's Windows runs used the actual repository fixtures.

Final Windows manual acceptance:

- Plain output: all 59 historical entries matched the recovered reference.
- Two-column output: all 59 entries preserved, with 31 physical lines on the left and 30 on the right at width 35, gap 3 and indent 3.
- Paginated output: two pages numbered 16 and 17, 28 lines per page including the footer, separated by one form feed. The final page contains 3 left-column and 4 right-column body lines. Reconstructing the entries from the supplied pages reproduces all 59 verified plain-text entries in order.

**Release 1.00:** The agreed standalone C++ functionality is accepted. The tested source implementation is version 0.04; the release designation does not imply a change to the tested executable logic. The C++ baseline is the reference for the completed JavaScript implementation. See the specifications for full test and scope details.

### 5.4 JavaScript and browser acceptance — 9 December 2026

From the repository root (Python 3 and Node.js for engine tests; Python Playwright with Chromium for browser tests):

```bash
python test/web-test/test_engine.py cpp/create_index.exe
python test/web-test/test_browser.py
```

| Suite | Windows result | Time |
|---|---|---:|
| C++ | 61 methods, OK; two symbolic link subtests skipped | 2.786 s |
| JavaScript engine | 15/15 passed | 10.621 s |
| Browser interface | 11/11 passed | 11.140 s |
| Combined | 87 methods; no failures or errors; two subtests skipped | |

Engine tests compare the logical output with C++ for historical inputs (including sorted and shuffled input), synthetic cases and 200 seeded random cases. Browser tests cover file input, literal rendering, validation, stale output, layout, downloads, print invocation and print CSS, and mobile layout. The developer accepted the browser interface locally. The downloaded `index.txt` was independently checked: one 60-line numbered page (16), 30 entries in the left column and 29 in the right, all 59 entries in the verified historical order. Physical printer output has not been independently verified. Website updates are complete as reported by the developer; separate deployed-site acceptance results have not yet been recorded.

The accepted release 1.00 uses C++ source version 0.04 and JavaScript source version 0.01 without changing the tested code.

## 6. Known limitations and restoration approach

The original program was developed for a specific document production environment. Its constraints are part of the historical implementation:

- Fixed string and array capacities (`Y = 65`, `Z = 30`); references beyond the array capacity are not explicitly guarded against.
- External sorting over the specified 25-character field; grouping of longer or inconsistently spelled keys is not assured.
- Exact key equality, with separator spacing retained, rather than case-insensitive or whitespace-normalised grouping.
- Fixed filenames and RUNOFF formatting directives.
- Prime-specific string functions (`UNSTR`, `SUBSTR`), file-opening syntax and character-to-integer conversion.
- Potential EOF defects, especially an input consisting of one record or a final key consisting of one record, and limited validation of malformed input. Numerical conversion and integer overflow also require review.

The original source is retained unchanged. The Free Pascal restoration is separate from it. The C++ version preserves the verified index rules while using dynamic storage and built-in sorting and layout.

The modern release is not a general-purpose RUNOFF interpreter or automatic document indexing system. It holds the input and layout in memory. ASCII-only case folding and approximate Unicode code-point widths are used; wide and combining characters may not align exactly. Long page ranges may wrap. Form-feed page breaks require appropriate viewer or printer support. C++ named output protection is not atomic against concurrent file creation; browser download naming and destinations are managed by the browser. No dedicated PDF export, exact historical typography or physical printer control is claimed.

## 7. Historical evidence and project status

The printer banners record the following last-modified timestamps (the files were printed on 18 September 1987):

| Historical file | Timestamp |
|---|---|
| `INDEX.TEXT` | 16 September 1987, 11:56:08 |
| `BUILD.CPL` | 16 September 1987, 14:04:04 |
| `CREATE_INDEX.LIST` | 17 September 1987, 09:50:28 |
| `INDEX.SRTD` | 17 September 1987, 09:51:00 |
| `INDEX.RUNI` | 17 September 1987, 09:51:04 |
| `INDEX.RUNO` | 17 September 1987, 09:51:12 |

Original evidence:

- [Pascal compiler listing](original-PRIMOS/archive/pdf/CREATE_INDEX_PAS.pdf), including the 245 numbered source lines, symbol tables and zero-error compiler diagnostic.
- [CPL listing](original-PRIMOS/archive/pdf/BUILD_CPL.pdf).
- [Original photographs](original-PRIMOS/archive/photos/): `DSC00511`–`DSC00516` (input), `DSC00517`–`DSC00522` (sorted data), `DSC00523`–`DSC00525` (RUNOFF source) and `DSC00526`–`DSC00528` (final output), including printer banners.
- [Source recovery notes](original-PRIMOS/documentation/CREATE_INDEX_recovery_notes.md), [input recovery notes](original-PRIMOS/data/INDEX_TEXT_recovery_notes.md) and [output recovery notes](original-PRIMOS/data/INDEX_OUTPUT_recovery_notes.md).
- [1975 PRIME RUNOFF reference](documents/prime-runoff-1975.pdf).

The recovered files use ASCII with LF line endings. Original byte encoding, invisible control characters, trailing whitespace and exact printer pagination cannot be established from the photographs. The photographs remain the authoritative historical record. No original executable binaries survive in the archive.

- [x] Recover the original Pascal source and CPL script.
- [x] Recover all historical input and output stages.
- [x] Cross-check the historical dataset and write restoration documentation.
- [x] Establish a working Free Pascal version (developer-reported compilation and execution).
- [x] Implement standalone C++ index consolidation, file handling and layout.
- [x] Pass C++ historical regression and additional boundary tests.
- [x] Complete Windows manual formatting and pagination acceptance.
- [x] Finalise C++ release documentation.
- [x] Commit the completed C++ baseline.
- [x] Develop and test the JavaScript browser implementation.
- [x] Complete local browser acceptance and finalise shared and web specifications.
- [x] Commit and publish the accepted browser implementation.
- [x] Update the website application, technical article, navigation and downloads page (developer-confirmed).
- [ ] Record deployed-site acceptance checks for the IONOS test and live environments.
- [x] Record the author's confirmation of ownership of the original software and its MIT licensing.
- [x] Publish the completed restoration on GitHub; website article and download links updated (developer-confirmed).
