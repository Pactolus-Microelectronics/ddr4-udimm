# Version 2: merged reference tables for the edge pins and the DRAM balls

Date: 2027-01-01

## Problem / Motivation

Version 1 took its pin table from one data sheet and then checked the design against its own copy. Edge pin 239 was
copied as VDD, the source prints VSS, and no check could see it. Version 2 needs a table that comes from two sources
and doesn't come from the design.

## What Changed

| File | Change |
|---|---|
| `checks/compare_sources.py` | Compares the two readings, applies the owner's decisions, writes or checks the merged tables. |
| `reference/edge_pins.csv` | Merged table of the 288 edge pins (generated). |
| `reference/dram_balls_x8.csv` | Merged table of the 78 balls, x8 (generated). |
| `reference/decisions.csv` | The 24 rows where the sources differ, each with decision, name, date and reason. |
| `reference/README.md` | Sources, independence, verdicts, conditions. |

## Implementation Approach

Two separate readings of two publishers, then a comparison that may not choose a winner.
`compare_sources.py` reads `reference/sources/a` and `b`. Input: two tables with the printed symbol of each pin. Output:
one table, or exit code 1 with every row where the function differs. It relies on complete tables (every pin exactly
once) and stops if one isn't.

Order of events, by commit (147ead2 comes before every commit that holds data):

1. The comparison and its rules were committed (147ead2) before either table existed.
2. First run on the data: 18 edge rows and 12 ball rows differed.
3. One rule was changed for spelling only (aecc1ae): a space inside a cell stands for a line break, and `A10_AP` is
   `A10/AP`. That left 17 and 7 rows.
4. These 24 rows went to the owner. The answer is in `reference/decisions.csv`. A decision on a row where the sources
   agree is refused by the script.
5. An independent reader re-read all 288 pins and 78 balls in both sources from the pictures and found no difference. The
   same reader showed that a source could change after a decision without an error. Since then a decision repeats the two
   prints it was made about, and the script also refuses empty symbols and a signal that is there twice.

## Design Decisions

- **No third source as a judge.** A third sheet was used as a hint in the question, but the owner decided.
- **The printed symbols stay in the merged table**, so that a reader sees what was decided about.
- **VDDQ and VSSQ stay apart from VDD and VSS in the ball table**, because the chip makers keep them apart.

## Verification

Python 3.12, standard library only, on Windows 11.

1. `python checks/compare_sources.py --check` printed
   `edge_pins.csv: 288 rows, {'decided': 17, 'same': 254, 'variant': 9, 'option': 8}` and
   `dram_balls_x8.csv: 78 rows, {'same': 71, 'decided': 7}`, exit code 0.
2. Eight false tables, outside the repository: a changed source on a decided row (3), pin 239 on VDD in one source, an empty
   symbol, `DM2_n` decided for pin 18, and `DQ0` on pin 3 in both sources each gave exit code 1. The unchanged copy gave 0.
3. Delete a row of `reference/decisions.csv` and run it again: it prints `DISAGREE` for that row, exit code 1.

Not shown: that the standard itself has no error, and that balls F2, G2, G8 and N7 may stay open on the chip that is
finally chosen. That has to be confirmed in its data sheet.

## Related Docs

- [`reference/README.md`](../../reference/README.md)
- [`reference/sources/a/SOURCES.md`](../../reference/sources/a/SOURCES.md), [`reference/sources/b/SOURCES.md`](../../reference/sources/b/SOURCES.md)
