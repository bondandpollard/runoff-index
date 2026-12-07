# RUNOFF Index Formatter

**Original developer:** Ian Bond  
**Developed:** September 1987, Computer Services Department, Manchester Polytechnic (now Manchester Metropolitan University)  
**Original environment:** Prime computer running PRIMOS; Pascal and Command Procedure Language (CPL)  
**Recovered and restored in Free Pascal:** December 2026

## 1. Introduction

I wrote this application in 1987, aged 18, whilst working as a programmer at Manchester Polytechnic. The Polytechnic needed to produce properly formatted indexes for student theses. Digital Standard RUNOFF did not provide the required facility for consolidating consecutive page references into ranges.

Rather than replace the existing document formatting software, I developed a Pascal program to perform the missing processing. The original workflow uses the PRIMOS `SORT` utility to sort `INDEX.TEXT` into `INDEX.SRTD`. My Pascal program, `CREATE_INDEX`, reads the sorted file and generates `INDEX.RUNI`, containing consolidated index entries and formatting directives. RUNOFF then reads `INDEX.RUNI` and produces `INDEX.RUNO`, the formatted two-column book index. A CPL script automates all three stages.

The original source code, CPL script, input data and output files were reconstructed in December 2026 from photographs of the surviving printed listings, with the assistance of AI. The original compiler listing records a successful compilation on 17 September 1987 using Pascal revision 20.2.4, with `0000 ERRORS`.

This README is a new functional specification, technical specification and user guide based on the recovered material and the original developer's account. It is not an original 1987 document.

On 7 December 2026, nearly 40 years after its original development, the Pascal program was successfully compiled and run on Windows using Free Pascal. Only compatibility changes were required to reproduce the historical `INDEX.RUNI` output. All 123 lines match the recovered 1987 reference, ignoring the difference in line endings.

| Implementation | Status |
| --- | --- |
| Original PRIMOS Pascal and CPL | Recovered; retained unchanged |
| Free Pascal (`pascal/create_index.pas`) | Compiled and executed successfully; historical regression test passed |
| C++ | Planned |
| JavaScript web application | Planned |

For instructions on running the restored program, see [section 4.2](#42-running-the-restored-program-in-free-pascal).

## 2. Functional specification

### 2.1 Purpose

The application converts a list of index terms and their associated page references into an alphabetically ordered document index. A term may occur several times on one page and on several different pages.

The processing must:

1. Sort the input records so that references for the same index term are adjacent.
2. Identify the index term and extract the page number from each record.
3. Group all references belonging to the same term.
4. Sort the references into ascending **numerical** order.
5. Eliminate duplicate references for the same term.
6. Consolidate sequences of three or more consecutive page numbers into a range.
7. Retain isolated references and sequences of exactly two consecutive page numbers as individual numbers.
8. Produce one entry for each distinct index term.
9. Generate the RUNOFF instructions needed to format the index in two columns, with the page numbering and margins specified by the original program.

The utility processes existing index records; it does not read thesis documents, determine which terms should be indexed, or generate their original page references.

### 2.2 Input data — `INDEX.TEXT`

The input is a sequential text file containing one index term and one decimal page reference per line. Terms may contain spaces and parenthesised qualifiers. For consistent grouping, each occurrence of a term should use the same spelling, case and spacing.

Example (selected records from the original input):

```text
CONTROLLER 1
CONTROLLER 2
CONTROLLER 3
CONTROLLER 4
CONTROLLER 5
CONTROLLER 18
```

The original data contains repeated records; these must be retained in the input and sorted intermediate file. No manual removal of duplicates is necessary.

The parser identifies a page number by scanning backwards from the end of the record until a non-digit is encountered. For the original record format, a single space separates the term from the page number. The record must end with the page-number digits; do not add trailing spaces or blank records.

### 2.3 Reference consolidation rules

The following examples illustrate the required processing, independently of printer formatting.

| Input references for one term | Output references |
| --- | --- |
| `7` | `7` |
| `7, 7, 7` | `7` |
| `3, 4` | `3, 4` |
| `3, 4, 5` | `3 - 5` |
| `3, 3, 4, 5, 5` | `3 - 5` |
| `3, 4, 5, 8, 9` | `3 - 5, 8, 9` |
| `12, 2, 4, 3` | `2 - 4, 12` |
| `2, 3, 4, 8, 9, 10` | `2 - 4, 8 - 10` |

The range endpoints are inclusive. Duplicate elimination is performed before determining the effective length of a consecutive sequence. The same page number may legitimately appear under different terms.

### 2.4 Final output — `INDEX.RUNO`

RUNOFF formats the consolidated index into a document suitable for printing. The recovered 1987 output occupies two pages; the first contains two columns and the second contains the remaining six entries. Long entries can wrap across lines.

Selected entries from the original final output (shown here without column layout):

```text
CONSUL 1, 2, 4, 7, 13, 17
CONTROLLER 1 - 5, 18
LOCUS 3, 12 - 19
PLOT 3, 8 - 10, 12 - 19
TRANSFER FUNCTION 2 - 6, 8 - 12, 18, 19
WHAT NOW 1 - 3, 5, 6, 9, 10, 14 - 19
```

## 3. Technical specification

### 3.1 Application architecture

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

[`BUILD.CPL`](original-PRIMOS/CPL/BUILD.CPL) controls all three processing stages. The Pascal application performs only the specialised index consolidation, reusing the existing operating system sort facility and document formatter.

| Stage | Program | Input | Output |
| --- | --- | --- | --- |
| 1. Alphabetical sorting | PRIMOS `SORT` | `INDEX.TEXT` | `INDEX.SRTD` |
| 2. Index consolidation and initial formatting | `CREATE_INDEX` (Pascal) | `INDEX.SRTD` | `INDEX.RUNI` |
| 3. Final document formatting | RUNOFF | `INDEX.RUNI` | `INDEX.RUNO` |

The Free Pascal restoration implements stage 2 only. The supplied sorted input and historical final output allow it to be used and tested without PRIMOS or RUNOFF. The planned C++ and web versions will incorporate all three stages without those historical utilities.

### 3.2 Files

The repository separates the historical PRIMOS material, the restored Free Pascal program and regression test material. The `cpp/` and `web/` directories are planned for subsequent development.

```text
runoff-index/
├── README.md
├── .gitignore
├── documents/
│   └── prime-runoff-1975.pdf
├── original-PRIMOS/
│   ├── CREATE_INDEX.PASCAL
│   ├── CPL/
│   │   └── BUILD.CPL
│   ├── archive/
│   │   ├── pdf/
│   │   └── photos/
│   ├── data/
│   │   ├── INDEX.TEXT
│   │   ├── INDEX.SRTD
│   │   ├── INDEX.RUNI
│   │   ├── INDEX.RUNO
│   │   ├── INDEX_TEXT_recovery_notes.md
│   │   └── INDEX_OUTPUT_recovery_notes.md
│   └── documentation/
│       └── CREATE_INDEX_recovery_notes.md
├── pascal/
│   ├── create_index.pas
│   ├── INDEX.SRTD
│   └── INDEX.RUNI
└── test/
    └── INDEX_RUNO_entries.txt
```

| File | Purpose |
| --- | --- |
| [`CREATE_INDEX.PASCAL`](original-PRIMOS/CREATE_INDEX.PASCAL) | Original 245-line Pascal source, transcribed from the compiler listing. |
| [`BUILD.CPL`](original-PRIMOS/CPL/BUILD.CPL) | PRIMOS script to sort and format the index. Does not compile the Pascal program. |
| [`INDEX.TEXT`](original-PRIMOS/data/INDEX.TEXT) | Original unsorted input data. |
| [`INDEX.SRTD`](original-PRIMOS/data/INDEX.SRTD) | Historical sorted intermediate data; direct input to the Pascal program. |
| [`INDEX.RUNI`](original-PRIMOS/data/INDEX.RUNI) | Historical RUNOFF source generated by the Pascal program. |
| [`INDEX.RUNO`](original-PRIMOS/data/INDEX.RUNO) | Historical formatted index, generated by RUNOFF; layout approximately reconstructed. |
| [`create_index.pas`](pascal/create_index.pas) | Restored Free Pascal implementation. |
| [`pascal/INDEX.SRTD`](pascal/INDEX.SRTD) | Working copy of the sorted input, supplied for immediate execution. |
| [`pascal/INDEX.RUNI`](pascal/INDEX.RUNI) | Generated output from the restored program, retained in the repository as an example. Rewritten on each run. |
| [`INDEX_RUNO_entries.txt`](test/INDEX_RUNO_entries.txt) | Modern regression reference: final entries in reading order, one per line, with normalised spacing. Not part of the original application or required at runtime. |
| [PRIME RUNOFF reference manual](documents/prime-runoff-1975.pdf) | Historical reference documentation. |

The original executable is not available. Photographs, PDF listings and recovery notes are retained under `original-PRIMOS/`. Keep the historical input and expected output separate from generated working files.

### 3.3 Constants and global variables

| Constant | Value | Purpose |
| --- | ---: | --- |
| `F` | 2 | Minimum field width for writing a page reference. |
| `Y` | 65 | Maximum declared string length and size of temporary character arrays. |
| `Z` | 30 | Capacity of the reference array for a single index term, including duplicates. |

| Variable | Type | Purpose |
| --- | --- | --- |
| `input_buffer` | `STRING[Y]` | Current record read from `INDEX.SRTD`. |
| `ref_no_store` | `ARRAY[1..Z] OF INTEGER` | Numerical references for the current term. |
| `key` | `STRING[Y]` | Current index key, including the separator before the page number. |
| `next_key` | `STRING[Y]` | Index key extracted from the newly read record. |
| `input_file`, `output_file` | `TEXT` | File handles for `INDEX.SRTD` and `INDEX.RUNI`. |

### 3.4 Program structure

The original program comprises 12 procedures, two functions and the main control block. Line numbers correspond to the recovered compiler listing.

| Line | Routine | Responsibility |
| ---: | --- | --- |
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

### 3.5 Processing logic

**Alphabetical sorting:** `BUILD.CPL` calls the PRIMOS sort utility with the original specification `1 25 AU`. On the recovered dataset, sorting by the uppercased first 25 characters reproduces the observed intermediate file exactly. The complete historical PRIMOS collation rules have not been verified. Because the page references are text at this stage, `10` can precede `2`.

**Control-break processing:** `process_body` reads the first record and establishes the current key. As successive records are read, their keys are compared with the current key. Matching records are accumulated in `ref_no_store`. When a different key is encountered, the accumulated group is processed, the array is reinitialised, and the new group is started. The final group is processed correctly for the historical dataset; other end-of-file cases require specific testing.

**Numerical conversion:** `store_ref` extracts the trailing digits and reconstructs the integer using positional powers of ten. Line 112 subtracts `176` from `ORD(temp_ref[l])`. This is consistent with Prime's high-bit representation of digit zero (`48 + 128`), rather than ordinary ASCII. The historical source retains this value; the Free Pascal port subtracts `ORD('0')` instead.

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

For example, the following lines are present in the recovered output:

```text
.PARAGRAPH -5
CONTROLLER  1 -  5, 18
.PARAGRAPH -5
TRANSFER FUNCTION  2 -  6,  8 - 12, 18, 19
```

`INDEX.RUNI` is the output of the Pascal program, whereas **`INDEX.RUNO` is the final output of the complete application**.

## 4. User guide

### 4.1 Original PRIMOS environment (1987)

Prerequisites: PRIMOS, the compatible Pascal compiler and runtime, PRIMOS `SORT`, RUNOFF and a compiled `CREATE_INDEX` program. The original executable and an exact compilation command have not survived. The compiler listing records the selected options `CREATE_INDEX.PASCAL -List`, but the complete build and link commands are not known.

1. Place the original source, CPL script and `INDEX.TEXT` in the working directory.
2. Compile and link `CREATE_INDEX.PASCAL` using the appropriate historical Pascal tools, if no runnable program is available.
3. Ensure that `INDEX.TEXT` contains the required term/page records in the format described above.
4. Back up any existing generated files that must be retained. The pipeline writes fixed output filenames and the Pascal program explicitly rewrites `INDEX.RUNI`.
5. At PRIMOS command level, invoke the CPL procedure:

   ```text
   CPL BUILD.CPL
   ```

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

### 4.2 Running the restored program in Free Pascal

The restored program has been tested on Windows using the Free Pascal IDE (`fp.exe`). It performs the same consolidation stage as the original Pascal program; neither PRIMOS nor RUNOFF is required to execute it.

**Prerequisites:** Install Free Pascal, including its text-mode IDE. The restored source is `pascal/create_index.pas`. Do not compile or amend the historical source for this exercise.

#### Prepare the input

1. The repository already includes [`pascal/INDEX.SRTD`](pascal/INDEX.SRTD), so no initial sorting or copying is required to run the historical example.
2. To restore the test input, copy [`original-PRIMOS/data/INDEX.SRTD`](original-PRIMOS/data/INDEX.SRTD) into the `pascal` working directory, keeping the historical file unchanged.
3. The program overwrites `pascal/INDEX.RUNI` on each run. Back up any working output you wish to retain; never run the program in `original-PRIMOS/data/`.

For example, before compiling:

```text
pascal/
    create_index.pas
    INDEX.SRTD
```

To use a different dataset, prepare a text file in the format described in section 2.2 and sort it so that identical terms are adjacent, in alphabetical order. Save the sorted file as `INDEX.SRTD`. The restored Pascal program does not itself perform this initial sort. Keep duplicates; the program removes them during consolidation. Use the original record and array limits described in section 6.

#### Compile and run in the IDE

1. Open the Free Pascal IDE. To ensure the correct working directory on Windows, start it from the `pascal` directory (run `fp` if Free Pascal is on your PATH), or use the IDE's **File > Change dir** option to select that directory.
2. Select **File > Open** (`F3`) and open `create_index.pas`.
3. Select **Compile > Compile** (`Alt+F9`). Check that compilation completes without errors.
4. Select **Run > Run** (`Ctrl+F9`) to execute the program.
5. Open the newly generated `INDEX.RUNI` in a text editor.

The program has no interactive prompts or progress display. On modern hardware the historical dataset is processed almost instantaneously; returning immediately to the IDE is normal. The output is written to a file, not displayed on the console.

If the program reports runtime error 2 (file not found), check that `INDEX.SRTD` is in the current working directory and that the filename is correct (not `INDEX.SRTD.txt`). Opening a source file in the IDE does not necessarily change the working directory.

#### Run from the command prompt (optional)

Once compiled, the Windows executable can also be run from the `pascal` directory:

```cmd
dir INDEX.SRTD
create_index.exe
```

#### Output

The program generates `INDEX.RUNI`, containing the five original RUNOFF header directives and a paragraph directive followed by the consolidated references for each index term. For example:

```text
.PARAGRAPH -5
CONTROLLER  1 -  5, 18
```

It does **not** generate `INDEX.RUNO`. That file was created by the separate RUNOFF utility in 1987. The restored application reproduces the Pascal stage, not the original document formatter.

#### Compatibility changes made in December 2026

| Original Prime Pascal | Free Pascal restoration |
| --- | --- |
| `RESET` and `REWRITE` with filename arguments | `ASSIGN` followed by `RESET` or `REWRITE` |
| `SUBSTR` | `COPY` |
| `UNSTR` and temporary character arrays | Direct string assignment and character indexing |
| `ORD(temp_ref[l])-176` | `ORD(temp_ref[l])-ORD('0')` |

The original procedural structure, grouping, numerical sorting and range consolidation have been retained. No redesign is intended for the restored Pascal version.

### 4.3 Viewing the recovered results on a modern computer

No compiler, emulator or RUNOFF installation is required to inspect the recovered files. Open them in a plain-text editor. Use a monospaced font for `INDEX.RUNO` and disable automatic wrapping if necessary to view the columns. The modern [`test/INDEX_RUNO_entries.txt`](test/INDEX_RUNO_entries.txt) comparison file is easier to read in a single column.

The historical source and output are preserved for reference. Use `pascal/create_index.pas` when compiling or running the modern Pascal version.

## 5. Testing and verification

### 5.1 Original regression dataset

The complete historical input and output files provide a regression test for future implementations.

| Measure | Recovered result |
| --- | ---: |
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
- All 59 normalised entries agree with `INDEX_RUNO_entries.txt`, derived from the final printed index.

These checks established the historical expected results before the Free Pascal port was executed.

**Free Pascal regression test — 7 December 2026**

The restored program compiled and ran successfully on Windows using the historical sorted input. Comparison of the uploaded execution files with the recovered historical files established:

| Check | Result |
| --- | --- |
| Input file | Byte-for-byte identical to the recovered `INDEX.SRTD` (255 records) |
| Generated `INDEX.RUNI` | All 123 lines identical to the historical reference |
| Line endings | Windows CRLF in the generated output; LF in the recovered reference |
| Historical acceptance test | **Passed** |

No normalisation of spacing, page references or RUNOFF directives was needed. This verifies the historical dataset only; the additional boundary tests have not been completed. PRIMOS SORT and RUNOFF have not been re-executed.

### 5.2 Regression test procedure for restored versions

1. Retain the recovered original files as read-only reference data.
2. Copy the historical `INDEX.SRTD` into the working directory and run the restored Pascal program as described in section 4.2.
3. Compare the generated `INDEX.RUNI` with the recovered historical `INDEX.RUNI` using a text comparison tool that ignores differences in line-ending conventions. All 123 lines should match exactly, including numeric padding. From the repository root in the Windows command prompt, use:

   ```cmd
   fc /n pascal\INDEX.RUNI original-PRIMOS\data\INDEX.RUNI
   ```

   Do not use a binary comparison if the line endings differ.
4. When implementing a replacement sort stage, also test with the unsorted `INDEX.TEXT`. Verify that no input references are lost and that identical keys are grouped correctly. Exact intermediate record order is needed only when reproducing the original sorting stage.
5. Test any new presentation stage separately. Compare the logical entries with `INDEX_RUNO_entries.txt`. Exact printer layout is a separate requirement and cannot be proven from the normalised reference alone.
6. Repeat the logical acceptance test with the C++ and JavaScript implementations, comparing against the historical baseline and the tested Free Pascal version.

### 5.3 Additional test cases

The historical dataset is not exhaustive. The following cases must be exercised before claiming general correctness:

| Test case | Intended result or requirement |
| --- | --- |
| Empty input | No index entries; valid RUNOFF header. |
| One input record | Exactly one entry; no attempt to read beyond EOF. |
| Final key with one record | Final entry must not be omitted. |
| Duplicate-only group | One numerical reference. |
| Two consecutive references | Two individual references, not a range. |
| Three or more consecutive references | Inclusive range. |
| Multiple ranges, duplicates and gaps | Correct ascending references and separators. |
| 30 references for a key | Process safely at original array capacity. |
| 31 or more references for a key | Reject safely or support dynamically in the modern implementation. |
| Long keys and case variations | Verify sorting and grouping rules; do not merge distinct terms unintentionally. |
| Blank or malformed records, trailing spaces, invalid or very large page numbers | Define and test validation/error handling in the port. |

These are proposed tests for the modern implementations, not claims that the original or restored Pascal program passes them. The historical Pascal versions are to remain unchanged.

## 6. Known limitations and restoration approach

The original program was developed for a specific document production environment. Its constraints are part of the historical implementation:

- Fixed string and array capacities (`Y = 65`, `Z = 30`); references beyond the array capacity are not explicitly guarded against.
- External sorting over the specified 25-character field; grouping of longer or inconsistently spelled keys is not assured.
- Exact key equality, with separator spacing retained, rather than case-insensitive or whitespace-normalised grouping.
- Fixed filenames and RUNOFF formatting directives.
- Prime-specific string functions (`UNSTR`, `SUBSTR`), file-opening syntax and character-to-integer conversion.
- Potential EOF defects, especially an input consisting of one record or a final key consisting of one record, and limited validation of malformed input. Numerical conversion and integer overflow also require review.

The original source is retained unchanged. The Free Pascal restoration has made the minimum compatibility changes necessary to reproduce the historical output and will also be retained as a baseline. Original logic defects and limitations are to be addressed in the modern implementations rather than by further changing the Pascal versions.

## 7. Modern implementations

### 7.1 C++ application (`cpp/`)

**Status: Planned.**

A standalone modern implementation of the document index formatter. The intended scope is to accept unsorted input, perform alphabetical sorting, group entries, sort numerical references, eliminate duplicates, consolidate consecutive page ranges and produce a formatted document index without relying on the PRIMOS sort utility or RUNOFF. Dynamic data structures, input validation and useful modern output formats will be considered during development.

Build instructions, usage examples, functional enhancements and regression test results will be added here once the C++ version has been implemented and tested.

### 7.2 Web application (`web/`)

**Status: Planned.**

A browser-based document index formatter written in HTML, CSS and JavaScript, intended for the Bond & Pollard website. Users will be able to use the application without downloading or compiling C++ code. The initial plan is to accept pasted or uploaded index records, sort and consolidate references in the browser, format the resulting index and allow it to be copied, printed or exported.

The C++ and web implementations will share the historical regression dataset and the same functional rules. Application links, operating instructions and test results will be added after development.


## 8. Historical evidence and project status

The printer banners record the following last-modified timestamps (the files were printed on 18 September 1987):

| Historical file | Timestamp |
| --- | --- |
| `INDEX.TEXT` | 16 September 1987, 11:56:08 |
| `BUILD.CPL` | 16 September 1987, 14:04:04 |
| `CREATE_INDEX.LIST` | 17 September 1987, 09:50:28 |
| `INDEX.SRTD` | 17 September 1987, 09:51:00 |
| `INDEX.RUNI` | 17 September 1987, 09:51:04 |
| `INDEX.RUNO` | 17 September 1987, 09:51:12 |

Original evidence:

- [Pascal compiler listing](original-PRIMOS/archive/pdf/CREATE_INDEX_PAS.pdf), including the 245 numbered source lines, symbol tables and zero-error compiler diagnostic.
- [CPL listing](original-PRIMOS/archive/pdf/BUILD_CPL.pdf).
- Original photographs: [INDEX.TEXT](original-PRIMOS/archive/photos/INDEX.TEXT/) (`DSC00511`–`DSC00516`), [INDEX.SRTD](original-PRIMOS/archive/photos/INDEX.SRTD/) (`DSC00517`–`DSC00522`), [INDEX.RUNI](original-PRIMOS/archive/photos/INDEX.RUNI/) (`DSC00523`–`DSC00525`) and [INDEX.RUNO](original-PRIMOS/archive/photos/INDEX.RUNO/) (`DSC00526`–`DSC00528`), including printer banners.
- [Source recovery notes](original-PRIMOS/documentation/CREATE_INDEX_recovery_notes.md), [input recovery notes](original-PRIMOS/data/INDEX_TEXT_recovery_notes.md) and [output recovery notes](original-PRIMOS/data/INDEX_OUTPUT_recovery_notes.md).

The recovered files use ASCII with LF line endings. Original byte encoding, invisible control characters, trailing whitespace and exact printer pagination cannot be established from the photographs. The photographs remain the authoritative historical record. No original executable binaries survive in the archive.

- [x] Recover the original Pascal source and CPL script.
- [x] Recover all historical input and output stages.
- [x] Cross-check the historical dataset and write restoration documentation.
- [x] Establish a working Free Pascal version.
- [x] Pass the historical regression test: all 123 output lines match.
- [ ] Implement and test the C++ version, including additional boundary tests.
- [ ] Implement and test the JavaScript web application.
- [ ] Complete the C++ and web user guides in this README.
- [ ] Review ownership and publication permissions before public distribution.
- [ ] Create the GitHub repository and publish approved material.
- [ ] Publish the web application, technical article and downloads on the Bond & Pollard website.

No open-source licence is asserted by this README. The original application was developed during an industrial placement at Manchester Polytechnic; ownership and permission to publish the historical code and materials should be established separately.
