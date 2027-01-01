<!-- SPDX-License-Identifier: CC-BY-SA-4.0 -->
# Archive

`v1/` holds version 1 of this project: the DDR4 UDIMM schematic that was called "OMI v1", its
documents, exports and tools. The files are exactly those of commit
[`9759e24`](https://github.com/Pactolus-Microelectronics/ddr4-udimm/tree/9759e24), each with its old
path below `v1/`. Nothing in them was corrected.

Three old files are not here, because they were edited in their place: `.gitignore`, `CHARTER.md` and
`docs/Abstract.txt`. Their old text is at commit `9759e24`.

**Version 1 was never built.** It is a schematic that passed the electrical rule check of KiCad 9.0.8
with 0 violations (`v1/exports/erc.json`). That check shows that the connections are consistent. It
does not show that they are right. There is no board layout: `v1/design/power/omi_v1_power/omi_v1_power.kicad_pcb`
is an empty board file. Nobody made, powered or measured a module.

## Known faults

This list is not complete. It holds only the faults that were confirmed in the files.

| Fault | Where to see it |
|---|---|
| **Edge pin 239 is on VDD. It must be VSS.** A module built this way would short the 1.2 V supply to ground in the socket. | Row 239 of `v1/design/connector/ddr4_udimm_288_pinmap.csv`, and node `J1` pin 239 in net `VDD` of `v1/exports/omi_v1.netlist.xml`. Compare: Micron, *MTA4ATF51264AZ - 4GB* (atf4c512x64az.pdf), Rev. D 10/18, page 4, Table 4. |
| **The card edge has no key gap.** All 144 contacts of a side are 0.85 mm apart without a break, 121.55 mm from the first to the last. The real module has a wider step of 5.95 mm at the key, and 126.65 mm from pin 1 to pin 144. So the contacts on both sides of the key cannot all meet the socket. | The pad positions in `v1/design/power/omi_v1_power/omi.pretty/DDR4_UDIMM_288_Edge.kicad_mod`, whose own description says "no notch". Compare: the same Micron document, page 23, Figure 3. |
| **No decoupling.** There is no capacitor at all. | `v1/exports/omi_v1.bom.csv` |
| **No termination.** The only resistors are R1 to R8, the 240 ohm ZQ resistors. The VTT net connects edge pins 77 and 221 and nothing else. | The same parts list, and net `VTT` in `v1/exports/omi_v1.netlist.xml` |
| **No SPD part was chosen.** `U_SPD0` is the library symbol of a 1 Kbit EEPROM, without a part number, and there are no SPD contents. | The same parts list, and `U_SPD0` in the netlist |

Some version 1 reports say PASS, for example `v1/validation/evidence/l0_summary.md`. Those checks did not
find pin 239, because they tested the pin table against the project's own rules and not against a source.

## Before you use anything from here

- **Take nothing over without a check against a source.** This counts for pin tables, values, drawings
  and texts.
- **Some links no longer work.** The files were not changed, so a relative link that leaves `v1/` leads
  to the wrong place or to nothing. Use the old tree at commit `9759e24` (link above) to follow them.
- **The release is older than this archive.** The tag
  [`v1.1.0`](https://github.com/Pactolus-Microelectronics/ddr4-udimm/releases/tag/v1.1.0) keeps version 1
  in its original folders, as it was released in June 2026. The files here also have the corrections
  made until November 2026.
- **Licences.** Each file keeps the licence it had under its old path. The table is in `v1/README.md`.
  That table does not name the folders `baseline/`, `build/`, `exports/`, `tools/` and `validation/`. Where
  a file there has an SPDX line, that line counts.
