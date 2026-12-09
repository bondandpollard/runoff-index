# RUNOFF Index Formatter — Web Technical Specification

**Version:** 1.1 — accepted browser release 1.00 (tested source 0.01)  
**Date:** 9 December 2026  
**Functional specification:** [FUNCTIONAL_SPECIFICATION.md](../documents/FUNCTIONAL_SPECIFICATION.md)  
**Reference implementation:** [C++ Technical Specification](../cpp/TECHNICAL_SPECIFICATION.md)

## 1. Implementation

Standalone HTML, CSS and JavaScript. Open `web/index.html` in a modern browser or serve the four application files from one directory. No external libraries, database, server-side processing or registration. Node.js and Python are development testing dependencies only. Original PRIMOS, Pascal and C++ files remain unchanged.

| File | Responsibility |
|---|---|
| `index.html` | Accessible input, layout controls, output controls and report container. |
| `index-engine.js` | Independent processing and formatting engine; browser global `IndexEngine` or Node CommonJS export. |
| `index.js` | Browser events, local file import, option validation, preview, download and print. |
| `index.css` | Responsive controls, monospaced scrolling preview and print styles. |

## 2. Engine interface and data model

`IndexEngine.generate(input, options = {})` accepts text and a layout options object, returning the complete formatted text or throwing an error. `IndexEngine.DEFAULT_LAYOUT` contains the immutable defaults. The engine validates all records and options before returning output; it does not access the DOM, filesystem or network.

`Map<string, Set<number>>` stores exact terms and unique pages. ASCII uppercase comparison plus exact Unicode scalar ordering matches the C++ comparison for valid UTF-8. Case variants remain distinct. Page numbers are positive decimal integers in the range 1–2,147,483,647. LF and CRLF are accepted; a terminal newline does not create an extra record. Trim boundary spaces and tabs; retain internal spaces and case. Reject blank records, malformed numbers and ASCII control characters in terms. Empty input is valid.

| Routine | Responsibility |
|---|---|
| `upperAscii`, `compareText`, `compareTerms` | Deterministic term ordering. |
| `readRecord`, `readIndex` | Parse records, validate with line-numbered errors, group and deduplicate. |
| `formatSequence`, `formatReferences` | Sort numeric references and consolidate runs of at least three pages. |
| `validateLayout` | Check supported options, integer ranges and dependencies. |
| `textWidth`, `wrapEntry` | Measure code points and wrap, including overlong words, with hanging indentation. |
| `writeColumns` | Render left/right reading order with space padding. |
| `upperBound`, `columnLimit`, `finalSplit` | Find entry boundaries and balance columns. |
| `writePaginatedIndex`, `writeFormattedIndex` | Render formatted and optionally numbered logical pages. |
| `generate` | Public engine interface, including plain output. |

## 3. Layout options

| Option | Engine default | Valid values |
|---|---:|---|
| `columns` | 0 | 0 plain, 1 single, 2 double |
| `width` | 40 | 8–1000 |
| `gap` | 4 | 1–1000 |
| `indent` | 4 | 0–999 and less than width |
| `pageLength` | 0 | 0 disabled, 2–1000 lines |
| `pageNumbers` | false | Boolean, requires pagination |
| `startPage` | 1 | 1–99,999,999; non-default requires numbering |

Plain mode uses the default layout settings. The HTML interface initially selects two columns, 40-character width, 4-space gap and indentation; pagination is disabled with the inactive length field set to 60. Controls not relevant to the selected layout are disabled. `readLayout` converts active controls into the engine options; the engine is the final validator.

Wrap entries before column allocation; retain complete entries where possible and split entries exceeding column capacity as necessary. Balance unpaginated columns and the last two-column page at feasible entry boundaries, preferring the longer left column on ties. Numbered pages reserve one footer line, pad unused body rows and centre the sequential page number. A form feed and newline separate logical pages; no trailing form feed is added. Empty input produces no text or pages.

## 4. Browser operations

`replaceInput` replaces records and invalidates results. Local file import uses `File.arrayBuffer()` and a fatal UTF-8 `TextDecoder`; invalid files retain the existing records. A generation counter prevents an older asynchronous file read from replacing newer input. Generation is disabled during a current file read. Input or layout edits clear the previous result and disable export. `updateControls`, `number` and `readLayout` enforce active layout controls and their validity.

The Generate handler calls `IndexEngine.generate`, splits logical pages on form-feed/newline and creates `pre` elements with `textContent` rather than HTML interpolation. Empty results may be downloaded but not printed. Download creates a UTF-8 text Blob, triggers the browser's download mechanism with the chosen name (default `index.txt`) and revokes its object URL. Browser settings determine actual filename and destination. Print invokes `window.print()`; print styles hide controls and request page breaks between report pages. Monospaced preview retains spaces; wide output scrolls within the report. The browser does not send index records to a server.

## 5. Testing and acceptance

Run from the repository root using Python 3, Node.js, the compiled C++ reference and Playwright with Chromium installed:

```bash
python test/web-test/test_engine.py cpp/create_index.exe
python test/web-test/test_browser.py
```

Engine tests use the shared historical input and expected entries, original sorted input, shuffled input, and independent edge cases for consolidation, validation, ordering, Unicode, wrapping, balancing, pagination and numbering. The seeded random test compares 200 cases directly against C++.

Browser tests exercise sample and plain output, input and download, historical input, layout controls, paginated preview and download, print invocation and print CSS, invalid records and stale results, invalid options, empty output, invalid UTF-8 imports, literal text and mobile layout.

| Suite | Developer-reported Windows result, 9 December 2026 |
|---|---|
| C++ | 61 methods; 2.786 s; OK (two symbolic link subtests skipped) |
| JavaScript engine | 15/15 passed; 10.621 s |
| Browser | 11/11 passed; 11.140 s |
| Combined | 87 methods; no failures or errors; two C++ subtests skipped |

Local browser manual acceptance was reported successful by the developer. The supplied browser download `index.txt` was checked independently: 60 physical lines including centred page number 16, right column starting at character 45 (40-character width and 4-space separation), 30 left and 29 right entries. The 59 reconstructed entries exactly match the verified plain historical reference. The print test checks invocation and CSS, not physical printed pages. The browser regression run on the developer's PC is the authoritative browser result; the development environment's Chromium policy prevented local browser execution there.

## 6. Deployment and limitations

The Bond & Pollard website uses `applications/runoff-index/` as the application directory. The developer confirmed on 9 December 2026 that the website is up to date. The application is linked from the [Applications page](https://www.bondpollard.co.uk/applications.php) and [technical article](https://www.bondpollard.co.uk/blog15.php); its source and specifications are available in the [GitHub repository](https://github.com/bondandpollard/runoff-index).

**Website application:** [Launch RUNOFF Index](https://www.bondpollard.co.uk/applications/runoff-index/index.html).

For subsequent deployments, copy the four application files together, unchanged from the tested `web/` directory, then FTP to the IONOS test and live directories and verify each deployment. Record checks of resource loading, record entry and import, generation, preview, download, print preview and mobile layout. Separate deployed-site acceptance results have not yet been recorded; local browser acceptance remains the recorded test baseline.

ASCII-only case folding, approximate Unicode code-point widths and memory limits are shared with the C++ implementation. Page ranges may wrap; exact historic RUNOFF typography is not required. Paper size, scale, orientation and printer/browser behaviour determine physical print pagination. There is no dedicated PDF export, automatic document indexing or general RUNOFF interpreter.
