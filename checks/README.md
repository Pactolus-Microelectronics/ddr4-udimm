<!-- SPDX-License-Identifier: Apache-2.0 -->
# Checks

These programs compare the design of version 2 with data that does not come from the design.

**A pull request can change these programs, the workflow, `reference/` and `spec/rules.json` too, and then the run uses the
changed files.** A green run of such a pull request proves little. A person must read every change of these files.

GitHub Actions runs them on every push to `main`, `lane/**` and `wave/**` and on every pull request
([`checks.yml`](../.github/workflows/checks.yml)).

**There is no version 2 schematic yet.** Until `hardware/ddr4-udimm.kicad_sch` exists, the job "Version 2
schematic" says "NO DESIGN YET: nothing was compared". A green run today says nothing about a memory module.

**The circuits in [`fixtures/`](fixtures/) are test circuits, not the module design.** They have a card edge, one DRAM,
a small memory with a sensor (U10), and a few parts with invented values. They exist only to show that the checks find a fault.

## Tools

| Tool | Version | Where |
|---|---|---|
| KiCad (`kicad-cli`) | 10.0.9, image `kicad/kicad` pinned by digest in [`kicad-cli.sh`](kicad-cli.sh) | Linux container on GitHub's `ubuntu-24.04` runner, x86-64 |
| Python | the `python3` of the `ubuntu-24.04` runner, standard library only | same runner |

GitHub updates the runner image, so the exact Python version is not pinned. Nothing was run with KiCad on Windows or macOS.

## What each check proves, and what it does not

| Check | A pass shows | A pass does not show |
|---|---|---|
| `compare_sources.py --check` | The reference tables are what the two transcribed sources give, and the sources agree. | That the JEDEC standard, or a transcription error made twice, is right. |
| `check_spec.py` | The files in `spec/` have the agreed columns and words, every sourced line names document, revision and page. Every net of the card edge is in exactly one rule. Values, counts and status in `rules.json` are those of `requirements.csv`, and the lists of nets without a check are exactly the agreed ones. No part of `parts.csv`, and no DRAM of `chips.csv` that fits and has a height, is higher than D-COMP allows. Each capacitor rule has a part in the list, and each part that names a capacitor rule has a value inside it. | That the page says what the line says. That the rail, the form and the group of nets of a termination are right: only the value is compared. Somebody who changes both files in the same way is not stopped. |
| `check_repo.py archive` | Every file in `archive/v1` is the file of commit `9759e24`, and no path of version 1 is gone. | That version 1 is correct. It is not. Files that stayed at their old place, such as `README.md`, may have been edited. |
| `check_repo.py strays` | There is no KiCad schematic, board or project outside the archive, the test circuits and the design. | That every sheet in `hardware/` belongs to the design. |
| `check_design.py` | All 288 pads of the card edge, all 78 balls of each DRAM, all pads of U10, and every termination and capacitor rule agree with `reference/` and `spec/rules.json`. No part joins nets that no rule allows. | That there are no additional capacitors between an allowed pair of supplies: they are not reported, whatever their value. The DRAM's part number, where parts are placed, resistor arrays (they are refused, not checked). That the reference or the rules are right, anything about the board layout, signal quality or timing, or that the module works. |
| ERC of KiCad | KiCad finds no electrical rule violation, with warnings and excluded violations counted. The log lists the checks that the project switched off. | That a connection is the right one. Version 1 passed ERC with pin 239 on the wrong net. |

**Height of parts.** `check_spec.py` compares `height_max_mm` with the value of line D-COMP in `requirements.csv`. The limit is not
written in the program. Its codes for the parts list:

| Code | Meaning |
|---|---|
| `PART-HEIGHT` | A part is higher than D-COMP allows, or its height is missing or not a plain number. In `chips.csv` this is for DRAMs that fit the footprint |
| `PART-LIMIT` | The limit cannot be read from line D-COMP |
| `PART-VALUE` | A part names a capacitor rule, and its value is not inside this rule |
| `PART-NONE` | No part in `parts.csv` names this capacitor rule |
| `PART-ID` | A part names a requirement that does not exist |
| `REMARK` | Not an error: the height of a DRAM that fits the footprint is given as "not verified" in `chips.csv`, so it was not compared |

What a pass does not show:

- **It reads the list, not the schematic.** A part that is used in the schematic and is not in `parts.csv` is not seen. The parts list
  of the design must be compared with `parts.csv` in wave 2.
- A higher D-COMP in `requirements.csv`, or a DRAM changed to "no" or to "not verified", does not turn the run red.
- The height of the solder under a part is not included.
- A wrong number that was copied from a data sheet, or a nominal height in place of the largest one, is not noticed.
- Only the first word of a value is read, as in `check_design.py`: "22u or 10u" counts as 22 uF.
- The spare places, such as P-SPARE-VDD, have no rule. The value of a part that names only a spare place is not compared.
- Only capacitor rules must have a part. If the resistors or the SPD chip are missing from the list, the run stays green and their
  height is not compared.
- Size, dielectric and voltage are not compared with anything.

`check_design.py` reads pad numbers and nets only, never the pin names of a symbol: a symbol with a wrong pin name
would agree with itself. Its error codes:

| Code | Meaning |
|---|---|
| `PART-MISSING` | The card edge, a DRAM or U10 is not in the schematic, or is marked as not fitted |
| `EXTRA-PART` | A part joins nets that no rule allows, for example a 0 ohm resistor between two supplies, or a second chip on an address line |
| `EDGE-NET`, `BALL-NET` | A pad or ball is on another net than the reference says, is connected and must be open, or does not exist in the reference |
| `PART-PAD` | A pad of U10 is on another net than the rules say. For pad 7: it is connected to nothing, and must go to `EVENT_n` or to VSS |
| `EDGE-ONLY` | `EVENT_n` reaches something else than the one pad it may reach |
| `BALL-NIBBLE` | Data lines of two nibbles are mixed |
| `SERIES-MISSING`, `SERIES-EXTRA`, `SERIES-VALUE` | A data line has no series resistor where a rule asks for one, has more than one or another part on it, or the value is wrong |
| `ZQ-RES` | A DRAM has no ZQ resistor of its own, or its value is wrong |
| `TEN-RES` | A TEN ball does not go to VSS, by a wire or by one resistor that is small enough, or goes somewhere else too |
| `TERM-MISSING`, `TERM-EXTRA`, `TERM-VALUE` | A termination is not there, is there twice, or has a wrong value |
| `CAP-MISSING`, `CAP-VALUE` | Too few capacitors; the second code when one is there that fits no rule, or when the capacitor of a clock termination has a wrong value |
| `CANNOT-CHECK` | The check could not run (exit code 2). This is never a pass. |

**Pads that stay open.** The owner of the project decided 24 rows on which the two sources differ. They have the verdict
`decided` in the reference tables, and [`decisions.csv`](../reference/decisions.csv) gives the reasons.

- Pads that the reference calls `NC`, `RFU`, `TDQS*_c` or `12V, NC` (pads 1 and 145) must be unconnected. Any net there is an
  error: a signal, a supply, or a net that joins only these two pads.
- `CS1_n`, `ODT1` and `CKE1` belong to a second rank, which this module does not have. `unused_edge_nets` in `spec/rules.json`
  lists them. Their pads must be unconnected, and no other part may be on a net of that name.
- `EVENT_n` may be open, or reach pad 7 of U10 and nothing else, directly or through one resistor (`edge_only_to`). While it
  is connected, no fitted resistor or wire may tie pad 7 to VSS. The last line of the output says which build was found. The
  value of the resistor to `EVENT_n`, or to VSS, is not checked.
- Balls F2, G2, G8 and N7 are `NC` only if the chosen chip has a single die. **No program checks this.** A person must
  confirm the four balls in the data sheet of the final chip before the schematic is released.

**No connection without a rule.** The rules give the pairs of nets that a resistor or a capacitor may join. Any other part with a
connected pad is an error, also a test point. A design that needs such a part needs a rule for it first. Parts marked "do not
populate" or "exclude from board" are left out. A part that is only excluded from the parts list is an error in
any place, because nobody orders it and it can still be copper, such as a solder bridge. A bridge that is marked "do not populate" is not found.

**Series resistors.** Where a rule in `series` names an edge net, exactly one resistor must lie between the edge pad and the
ball. The net on the chip side may have any name, and holds only that resistor and that ball. All rules about bytes, nibbles
and strobes then use the edge net that is found through the resistor.

**With and without ECC.** The ECC DRAM U9 may be absent or not fitted. Then its balls, its ZQ resistor and the series resistors
of `CB0` to `CB7`, `DQS8` and `DM8_n` are not checked, and a capacitor rule uses `min_count_no_ecc` if it has one. The last line
of the output says which build was recognised. A pass without ECC says nothing about the ECC part of the drawing, so the
build with U9 fitted must be checked too. Every other DRAM must be fitted.

**Known limits, for wave 2:**

- Only resistors and capacitors with two pins are followed. Resistor arrays are not supported: one is reported as an extra part, and
  its lines as missing a resistor. Support for them must be added here, with tests, before the design uses one.
- No value is checked for the resistors at pad 7 of U10 and in `EVENT_n`. A 10 kohm part would pass in both positions.
- Only the first word of a value is read. "36R DNP", "36R/NC" or "36 not fitted" counts as a fitted 36 ohm resistor. Use KiCad's own
  "do not populate" mark instead. A tolerance that is written behind a value ("240R 10%") is not compared.
- Additional capacitors between an allowed pair of supplies are not reported, whatever their value. In a review, 1 F between VDD and
  VSS passed.
- The rail and the form of a termination in `rules.json` are not compared with `requirements.csv`. With the rail of T-CA changed from
  VTT to VDD, `check_spec.py` stays green.
- These changes stay green too, so a person must read them: the line B-DIE deleted from `requirements.csv`; the single-die condition
  removed from the reason of a ball in `decisions.csv`; another name in `decided_by`; pad 234 decided as "12V, NC".

These gaps must be closed, with tests, before the first schematic is checked in wave 2. What no program can check stays with a person.

## Swapped data lines

Inside one byte the board may connect the data lines in another order, if the four lines of a nibble stay together.
The two nibbles may change places. Sources, opened for this rule:

- Micron MTA8ATF2G64AZ, `atf8c2gx64az`, Rev. G 08/2021, page 4, table 3: a module with x8 chips that changes the order inside each nibble.
- Micron MTA16ATF2G64AZ, `atf16c2gx64az`, Rev. F 10/18, page 10, table 6: chip U6 also has its two nibbles exchanged.
- Texas Instruments SPRAD06C, March 2025, page 21, section 2.18.1: a free swap inside a byte is only possible without
  CRC. A module cannot know whether its host uses CRC, so the checker does not allow it.

This is the practice of a module maker and a rule of a controller maker. The text of the JEDEC standard was not read for it.

**Not checked in wave 1:** the SPD memory of the module must later describe the swaps that the board uses, in bytes 60 to 77
("Connector to SDRAM Bit Mapping", one byte for each nibble). The byte numbers are from the coreboot project,
[`ddr4_unbuffered_spd_512.spec`](https://github.com/coreboot/coreboot/blob/5baadba532aec78d76d2ba1efea825b5f9b75efc/util/bincfg/ddr4_unbuffered_spd_512.spec),
which is free software, not the standard itself.

## The proof that a fault is found

[`fixtures/make_fixtures.py`](fixtures/make_fixtures.py) writes six sheets for KiCad 10. Each faulty one differs from the
good one by one change:

| Sheet | Fault | The one error it must give |
|---|---|---|
| `good` | none | none |
| `wrong-pin` | edge pad 239 is on VDD, as in version 1 | `EDGE-NET J1.239: expected VSS, found VDD` |
| `open-pin-on-vdd` | edge pad 1 is on VDD and must be open | `EDGE-NET J1.1: expected unconnected (12V, NC), found VDD` |
| `missing-termination` | resistor R2 is left out | `TERM-MISSING T-TEST-CA A1: …` |
| `missing-capacitor` | capacitor C3 is left out | `CAP-MISSING C-TEST-VDD VDD-VSS: …` |
| `supplies-joined` | a 0 ohm resistor R24 lies between VDD and VPP | `EXTRA-PART R24: …` |

[`test_checks.py`](test_checks.py) sends each sheet through the real chain: KiCad reads it and exports the netlist in that
run, then the checker reads the netlist. A faulty sheet must give exit code 1, exactly the line above, and no other error.
So a crash does not count as a find. Another test gives every pad a net of its own and compares what KiCad exports with
what the generator wrote, without using the checker.

**What is proven through KiCad, and what is not:**

| Through KiCad 10.0.9 | Only on netlists that the tests write, which KiCad has not seen |
|---|---|
| The five faults above, and a pin without a no-connect mark (ERC) | All other codes: pads of U10, `EVENT_n`, TEN, ZQ, series resistors, swapped data lines, second-rank pads, other extra parts, wrong values |
| The good test circuit: one DRAM, U10 with a sensor | A board with nine chips and one with eight that follow `spec/rules.json`, with and without a sensor. They are made from the rules, so they show only that the rules can be met. |

**Real red runs: the valid proof.** On 1 January 2027 each of the five faulty sheets was put in place of the good one, each on a branch
of its own (`lane/proof2-…`), made from commit `dd92b1f`. Each run turned red at the step "Design check of the good test circuit",
with one error and no other. GitHub deletes logs after some time, so that line is copied here:

| Sheet | Run | The one error in the log |
|---|---|---|
| `wrong-pin` | [53159072122](https://github.com/Pactolus-Microelectronics/ddr4-udimm/actions/runs/53159072122) | `EDGE-NET J1.239: expected VSS, found VDD` |
| `open-pin-on-vdd` | [53159071413](https://github.com/Pactolus-Microelectronics/ddr4-udimm/actions/runs/53159071413) | `EDGE-NET J1.1: expected unconnected (12V, NC), found VDD` |
| `missing-termination` | [53159072125](https://github.com/Pactolus-Microelectronics/ddr4-udimm/actions/runs/53159072125) | `TERM-MISSING T-TEST-CA A1: expected one resistor to VTT, found none` |
| `missing-capacitor` | [53159071403](https://github.com/Pactolus-Microelectronics/ddr4-udimm/actions/runs/53159071403) | `CAP-MISSING C-TEST-VDD VDD-VSS: expected at least 2 of 1.4e-07 to 1.6e-07 F, found 1` |
| `supplies-joined` | [53159070598](https://github.com/Pactolus-Microelectronics/ddr4-udimm/actions/runs/53159070598) | `EXTRA-PART R24: expected no part here, because no rule asks for it, found 0 on VDD VPP` |

Four earlier runs were made with the older checker of commit `0abeed1`, which did not look at U10, TEN and extra parts. They gave the
same lines for the same sheets: [wrong-pin](https://github.com/Pactolus-Microelectronics/ddr4-udimm/actions/runs/53155859918), [open-pin-on-vdd](https://github.com/Pactolus-Microelectronics/ddr4-udimm/actions/runs/53155859940), [missing-termination](https://github.com/Pactolus-Microelectronics/ddr4-udimm/actions/runs/53155860583), [missing-capacitor](https://github.com/Pactolus-Microelectronics/ddr4-udimm/actions/runs/53155860679).

The [implementation record](../docs/implementations/2027-01-01-v2-checks.md) has the commits and says which later steps failed too.

The good sheet takes its nets from `reference/`. It therefore shows that the chain works, not that the reference is right.

## How to run

From the repository root. Only the second block needs docker.

```
python checks/compare_sources.py --check
python checks/check_spec.py
python checks/check_repo.py archive        # needs commit 9759e24 in the local history
python checks/check_repo.py strays
python checks/fixtures/make_fixtures.py --check
python -m unittest discover -s checks -v   # skips the KiCad tests when there is no docker
```

```
checks/run_design.sh checks/fixtures/good/fixture.kicad_sch checks/fixtures/rules.json out/good
```

After a change of `reference/` or of the generator, run `python checks/fixtures/make_fixtures.py` and commit the sheets.
