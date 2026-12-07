# RUNOFF Index Formatter — output recovery notes

Recovered on 5 December 2026 from photographs of the September 1987 Prime printouts. The original photographs are the authoritative historical record.

| File | Original last-modified timestamp | Photographs |
|---|---|---|
| INDEX.SRTD | 1987-09-17 09:51:00 | DSC00517 (banner), DSC00518–DSC00522 (body) |
| INDEX.RUNI | 1987-09-17 09:51:04 | DSC00523 (banner), DSC00524–DSC00525 (body, three sheets) |
| INDEX.RUNO | 1987-09-17 09:51:12 | DSC00526 (banner), DSC00527–DSC00528 (body) |

All three banner listings show spool date 18 September 1987. Printer-generated banners, repeated first-record headings, and printer sheet labels are omitted from the recovered files. In INDEX.RUNI the first .FILE directive is retained as actual source; the repeated .FILE headings on later sheets are omitted.

## Transcription

- INDEX.SRTD: 255 records independently transcribed in printed order (60, 60, 60, 60 and 15). Duplicate records, case and lexical ordering retained. Nine occurrences of TRANSFER FUNCTION 3 were confirmed in an enlarged view of DSC00521.
- INDEX.RUNI: five initial RUNOFF directives and 59 entries, each preceded by .PARAGRAPH -5 (123 lines total). Numeric padding reconstructed using the original Pascal source's F=2 and one space retained after the term. Punctuation and values transcribed from the printout. This is not a byte-exact recovery of the original file.
- INDEX.RUNO: all 59 entries transcribed independently, retaining the two-column first page, the final six entries on the second page, and visible wrapping of GAIN, TRANSFER FUNCTION and WHAT NOW. Indentation, column widths, blank-line spacing and page break are approximate (ASCII form feed between pages). Physical printer layout, invisible control codes, trailing whitespace, original line endings and Prime character encoding cannot be recovered exactly from the photographs.
- INDEX_RUNO_entries.txt: auxiliary modern comparison file, one entry per line in column-reading order, with wrapped lines joined and spacing normalised. Not an original historical filename or format.
- All recovered files use ASCII and LF line endings. No Pascal source or CPL scripts were altered.

## Independent cross-checks (2026)

1. Comparing the independently transcribed sorted records with the previously recovered INDEX.TEXT as multisets yields zero missing or extra records (255/255, duplicates included).
2. Sorting INDEX.TEXT by the uppercase first 25 characters reproduces INDEX.SRTD exactly at the normalised text-record level (255/255). This verifies the observed dataset, not the full historical PRIMOS SORT collation specification.
3. Independently grouping the sorted records by term, numerically sorting unique page references and compressing runs of at least three produces the same 59/59 entries as the independently transcribed INDEX.RUNI, ignoring numeric field padding. The records contain 175 distinct term/page pairs and 80 duplicates. TRANSFER FUNCTION has 30 input records, the capacity of the original Z array.
4. The independently transcribed final INDEX.RUNO contains the same 59/59 entries in the same reading order as INDEX.RUNI after joining wrapped lines and normalising spacing.

These checks validate the transcriptions and intended output at the content level; they are not an execution test of the recovered Pascal program, PRIMOS SORT or RUNOFF. Original executable binaries are not present in the archive. Free Pascal compatibility, EOF behaviour and byte-exact formatting are separate restoration tasks.
