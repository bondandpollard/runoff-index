# CREATE_INDEX — historical source recovery

## Provenance

- Source: `CREATE_INDEX_PAS.pdf`, photographs of the original Prime compiler listing.
- Original filename: `CREATE_INDEX.PASCAL`.
- Compiler listing: `CREATE_INDEX.LIST`.
- Compilation: 17 September 1987 at 09:50, Pascal revision 20.2.4.
- Listing printed: 18 September 1987.
- Final compiler diagnostic: `0000 ERRORS [PASCAL Rev. 20.2.4]`.

## Transcription coverage

| PDF page | Source lines |
|---|---|
| 2 | 1–49 |
| 3 | 50–109 |
| 4 | 110–169 |
| 5 | 170–229 |
| 6 | 230–245 (also repeats 225–229) |

Page 1 is the spooler banner; pages 7–9 contain compiler symbol tables and the final diagnostic. These are retained in the source PDF rather than inserted into the program.

The original photographs were extracted and contrast-enhanced, then manually transcribed. All 245 numbered source lines, including blank lines, are represented in the recovered file. Procedure/function start line numbers agree with the compiler listing. The duplicate lines 225–229 have been included only once. Indentation was represented with four spaces per level, and trailing whitespace and original line-ending bytes cannot be established from the photographs. 

The recovered source is preserved under its original filename, `CREATE_INDEX.PASCAL`. The separate Free Pascal restoration is located at `pascal/create_index.pas`.

No missing source lines were identified. The visually similar lower-case `l` and digit `1` were distinguished using context and the compiler symbol tables. The Runoff filenames are transcribed as `INDEX.RUNI` (letter I) and `INDEX.RUNO` (letter O). These readings can be checked against any additional surviving scripts and documentation. This is a high-confidence transcription, not a byte-for-byte verified recovery of the original electronic file.

## Original behaviour (inferred from code)

The program consumes `INDEX.SRTD`, groups adjacent records by their non-numeric key, converts trailing digits into numeric references, sorts each group, suppresses repeated references and compresses runs of three or more consecutive references into ranges. It writes Runoff control commands and index entries to `INDEX.RUNI`. The `.FILE INDEX.RUNO` directive names the intended formatted output.

## Deferred compatibility and testing issues

- Preserve `UNSTR`, `SUBSTR`, and the original two-argument `RESET` / `REWRITE` calls. Review their semantics when porting to Free Pascal.
- Preserve line 112 (`ORD(temp_ref[l])-176`). The value 176 is consistent with an ASCII digit zero (48) with the high bit set (128); confirm against original Prime character conventions before adapting.
- Preserve `F = 2`, `Y = 65`, and `Z = 30`.
- Examine end-of-file handling in `process_body`, especially a single-record input and a final key consisting of one record.
- Test empty/malformed records and groups larger than the fixed 30-reference capacity separately.
- No source logic has been corrected or modernised. No new compilation or runtime tests have been performed. The zero-error result belongs to the original 1987 compiler listing.
