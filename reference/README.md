<!-- SPDX-License-Identifier: CERN-OHL-S-2.0 -->

# Reference data

What the design is compared with: the 288 edge pins of a DDR4 UDIMM and the 78 balls of an x8 DDR4 chip.
The design never supplies this data itself.

| File | Content |
|---|---|
| [`edge_pins.csv`](edge_pins.csv) | pin, net, what each source prints, verdict |
| [`dram_balls_x8.csv`](dram_balls_x8.csv) | ball, function, what each source prints, verdict |
| [`decisions.csv`](decisions.csv) | the 24 rows where the sources differ, with the owner's decision and the reason |
| [`sources/a/`](sources/a/SOURCES.md) | reading A, Micron |
| [`sources/b/`](sources/b/SOURCES.md) | reading B, Samsung (edge) and SK hynix (balls) |

The two merged tables are generated. Don't edit them: change a source or a decision, then run
`python checks/compare_sources.py`. The check on GitHub Actions fails if they don't match.
A decision repeats the two prints it was made about. If a source changes later, the script stops: the owner has to be
asked again.

## The two sources, and why they are independent

| | A | B |
|---|---|---|
| Edge | Micron, DDR4 UDIMM Core, Rev. B, 12/2021, pages 4-5 | Samsung, ECC Unbuffered DIMM based on 8Gb B-die, Rev. 1.1, April 2018, page 5 |
| Balls | Micron, 16Gb DDR4 SDRAM, Rev. H, 8/2021, page 23 | SK hynix, 8Gb DDR4 SDRAM (H5AN8G8NCJR), Rev. 1.4, October 2018, page 6 |

- The publishers are competitors. Each makes its own chips and publishes its own data sheets.
- The two readings were made separately. Neither reader saw the other table or version 1.
- The prints are not copies of each other: 41 of the 288 edge rows (37 without spacing) and 12 of the 78 ball rows are printed differently,
  and each publisher has misprints that the other doesn't have.

What this can't show: all of them build to the same JEDEC standard, and some of its wording is in several data sheets.
An error in the standard itself would be in both tables. The JEDEC documents were not read.

## Verdicts

| Verdict | Edge | Balls | Meaning |
|---|---|---|---|
| same | 254 | 71 | same print, apart from case, spacing and separators |
| variant | 9 | 0 | another spelling of the same function |
| option | 8 | 0 | pads that one source calls `TDQS*_c` and the other NC |
| decided | 17 | 7 | the sources differ, and the owner decided |

The rules for the first three were written before any pin had been read. After the first run, one thing was added, for
spelling only: a line break in a cell separates two names, and `A10_AP` is `A10/AP`.

Edge pin 239 is VSS in both sources. Version 1 had it on VDD.

## Conditions in the decisions

- **Pins 1 and 145** are written `12V, NC`. They stay open. A connection to any net must turn the check red.
- **Pins 89, 91 and 203** (second rank) keep their names and connect to nothing on this one-rank module.
- **Pin 78** (`EVENT_n`) goes only to the temperature sensor, and stays open in the build without one.
- **Balls F2, G2, G8 and N7** stay open only if the chosen chip has a single die. All four must be confirmed in the data
  sheet of the final chip. If that chip is stacked, the decision is open again.

`NC` and `12V, NC` mean: leave it open. So do `TDQS*_c` names.
