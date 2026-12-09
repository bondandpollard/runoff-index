# RUNOFF Index Formatter — Functional Specification

**Version:** 1.3 — shared accepted C++ and JavaScript release 1.00  
**Date:** 9 December 2026  
**Original developer:** Ian Bond, Manchester Polytechnic, 1987

## 1. Purpose and scope

Convert existing index term/page records into an alphabetically ordered index suitable for inclusion in a document. The standalone C++ application and client-side browser application replace the original PRIMOS SORT, Pascal consolidation and RUNOFF layout stages for this task. It is not a general-purpose document formatter and does not discover index terms or calculate references from source documents. Preserve the original PRIMOS material and restored Pascal implementation unchanged.

## 2. Functional requirements

| ID | Requirement |
|---|---|
| IN-01 | Read a sequential text file, one term followed by a positive decimal integer page number per line, separated by spaces or tabs. Accept LF and CRLF, and a final line without a newline. |
| IN-02 | Accept multiword terms and parenthesised qualifiers. Trim leading and separator whitespace; preserve internal spaces, spelling and case. Reject ASCII control characters within terms. |
| IN-03 | Accept records in any order, including duplicates. Support an empty file. Do not impose the historical 65-character string or 30-reference array limits. |
| IDX-01 | Group records by exact term equality. Sort terms by ASCII uppercase comparison, with the original term as a deterministic tie-breaker; do not merge case variants. |
| IDX-02 | Sort each term's page numbers numerically and remove duplicate references. |
| IDX-03 | Render a sequence of three or more consecutive distinct pages as an inclusive range (`3 - 5`). Render a pair as `3, 4`; render a singleton as `7`. Separate nonconsecutive items with comma and space. |
| OUT-01 | By default produce one complete term and its references per line, with one space between the term and references. |
| OUT-02 | Optionally produce one or two columns with configurable width, inter-column gap and hanging indent. Wrap at spaces where possible; break an overlong word without truncation. |
| OUT-03 | In two-column output, reading order is down the left column and then down the right. Balance unpaginated columns by wrapped line count, keeping entries intact. A single entry may occupy the left column alone. |
| OUT-04 | Optionally paginate formatted output using a specified maximum line count. Read each page left to right by columns before moving to the next page. Keep entries together where they fit in a column; split entries longer than a complete column as necessary. Balance the final page at an entry boundary where feasible. |
| OUT-05 | Optionally display centred, sequential numeric page footers starting at a specified positive page number. Reserve one line for each footer and pad the preceding body to place the footer consistently. Empty input produces no pages. |
| OUT-06 | C++: allow standard output or a named output file. Refuse existing named output destinations, including directories and symbolic links. Never silently overwrite an input file. Browser: allow text download with a chosen filename; the browser manages the destination and duplicate filenames. |
| VAL-01 | Reject malformed records, missing terms, nonpositive or unrepresentable page numbers and unsupported layout options. Identify the line number of record errors. Validate input before generating output. |
| VAL-02 | C++: report input/output errors and return unsuccessful status. Existing output must remain protected for normal single-process use. Browser: display errors and prevent export of stale or invalid results. |
| WEB-01 | Accept typed or pasted records, a built-in sample and local UTF-8 text files. Retain existing records if a file cannot be read or decoded. |
| WEB-02 | Provide plain, single-column and two-column layouts, layout controls, preview, text download and printing. Disable inapplicable layout controls. |
| WEB-03 | Invalidate generated output when records or layout change. Allow downloading an empty result; do not print an empty index. Render user data as literal text, not HTML. |
| WEB-04 | Perform processing entirely in the browser without sending records to a server. Support desktop and mobile-width interfaces; preserve monospaced layout with scrolling where required. |

## 3. Examples of reference processing

| Input pages | Output |
|---|---|
| 7, 7, 7 | 7 |
| 3, 4 | 3, 4 |
| 3, 3, 4, 5, 5 | 3 - 5 |
| 12, 2, 4, 3 | 2 - 4, 12 |
| 2, 3, 4, 8, 9, 10 | 2 - 4, 8 - 10 |

## 4. Acceptance criteria

Use the existing shared historical input `test/INDEX.TEXT`, sorted historical records `original-PRIMOS/data/INDEX.SRTD`, and normalised expected entries `test/INDEX_RUNO_entries.txt`. All 255 historical input records must yield exactly the 59 expected entries, including when input order changes. Verify numeric ordering, duplicates, consecutive pairs and ranges, final and single-record groups, long terms, large groups, empty input, invalid data, output protection, wrapping, column order and balance, pagination and numbering. The historical print layout is not a byte-exact modern acceptance criterion.

The C++ regression suite is `test/cpp-test/test_index.py`. The JavaScript engine suite is `test/web-test/test_engine.py` and the browser interface suite is `test/web-test/test_browser.py`. Require equivalent logical output across C++ and JavaScript for shared fixtures and test cases. Test browser input, layout controls, errors, downloads, print invocation and styling, and mobile-width layout.

### 4.1 Acceptance results — 9 December 2026

| Check | Recorded result |
|---|---|
| C++17 compilation on Linux | Successful, no compiler warnings reported. |
| Linux regression suite | 61/61 methods passed, including both symbolic link cases. |
| Windows regression suite | 61 methods executed in 2.786 seconds; no failures or errors; two symbolic link subtests skipped because of Windows privileges. |
| Historical input | All 255 records processed, producing all 59 expected entries in order. Sorted, unsorted and shuffled input tests passed. |
| Manual two-column acceptance | All 59 entries preserved; 31 physical lines left and 30 right at width 35, gap 3 and indent 3. |
| Manual paginated acceptance | Two pages numbered 16 and 17, each 28 lines including footer; all 59 entries reconstructed in order. Final page contains 3 left-column and 4 right-column body lines. |

The Windows regression results are the developer's reported run of version 0.04. The supplied paginated text was independently checked against the verified plain-text output. Linux results are the previously recorded development tests. The historical logical entries, not exact printer typography, define acceptance. Version 1.00 designates the accepted C++ release with the tested 0.04 implementation unchanged. The browser implementation has also been accepted locally, using tested engine and interface source version 0.01. Website integration and page updates were reported complete by the developer on 9 December 2026. Separate deployed-site acceptance results have not yet been recorded.

### 4.2 JavaScript and browser acceptance — 9 December 2026

| Check | Recorded result |
|---|---|
| JavaScript engine regression | 15/15 passed on Windows in 10.621 seconds. Includes 200 seeded random cross-implementation cases. |
| Browser interface regression | 11/11 passed on Windows in 11.140 seconds. |
| Manual browser acceptance | Developer accepted the local application; downloaded historical output checked independently. |
| Downloaded numbered output | 60 physical lines including footer 16; 30 left-column and 29 right-column entries; all 59 entries match verified historical order. |
| Combined Windows regression | 87 test methods, no failures or errors; two C++ symbolic link subtests skipped owing to privileges. |

The automated browser print test verifies invocation and print CSS, not physical printing. Record deployed-site verification separately, including resources, input, preview, download and print preview. The website application is linked at [RUNOFF Index](https://www.bondpollard.co.uk/applications/runoff-index/index.html).

## 5. Scope limitations

No native desktop GUI, general RUNOFF interpreter, automatic indexing from source material, dedicated PDF export, exact historical typography or physical printer control is specified. The browser interface uses the browser print dialog and download facility. Character widths are approximate Unicode code-point counts rather than font metrics. Page ranges may wrap across lines. Form-feed page separators represent logical pages; a viewer or printer must interpret them appropriately.
