<!-- SPDX-License-Identifier: CERN-OHL-S-2.0 -->

# Source A: Micron

`edge_pins.csv` and `dram_balls_x8.csv` are copied from Micron data sheets. The symbols are as printed.
No other publisher, and no JEDEC document, was used to write or change a row.
The documents are cited here and are not in this repository.

`page` is the page number printed at the foot of the page. In every document below it is also the number of the
page in the PDF file. All files were read on 2027-01-01.

## Documents

### MICRON-UDIMM-CORE-B (source of `edge_pins.csv`)

| | |
|---|---|
| Title | DDR4 SDRAM UDIMM Core, 288-Pin DDR4 UDIMM Core, Product Description |
| Publisher | Micron Technology, Inc. |
| Covers | Micron 288-pin DDR4 UDIMMs in general. The sheet of each module adds the details. No part numbers are given in the pin table |
| File, revision, date | ddr4_udimm_core.pdf, Rev. B, 12/2021, 20 pages, CCM005-341111752-10538 |
| URL | https://static6.arrow.com/aropdfconversion/4c2702c2d7d96589e789bdab969c93fc5002046d/ddr4_udimm_core.pdf (copy hosted by the distributor Arrow) |
| SHA-256 | 6dc004d13d3182c7a4268d812ca6afb31680d9f826edca5da77627ba496a1f46 (661927 bytes) |
| Pages used | 4 and 5 (Table 3, UDIMM), 7 and 8 (Table 5, pin descriptions) |

Arrow's server did not answer the command line download, so the file was read in a browser. The hash was
calculated in the browser from the bytes of the same address. Table 4 on pages 5 and 6 is for the MiniUDIMM.
It has a different pinout and must not be used.

### MICRON-ATF16C2GX64AZ-F (second Micron print of the edge table, used only as a check)

| | |
|---|---|
| Title | 16GB (x64, DR) 288-Pin DDR4 UDIMM |
| Publisher | Micron Technology, Inc. |
| Covers | MTA16ATF2G64AZ, built from x8 chips (MT40A1G8), without ECC |
| File, revision, date | atf16c2gx64az.pdf, Rev. F, 10/18, 24 pages |
| URL | https://advdownload.advantech.com/productfile/PIS/96D4-16G3200NN-MI/Product%20-%20Datasheet/96D4-16G3200NN-MI_datasheet20190507193026.pdf (copy hosted by the module seller Advantech) |
| SHA-256 | f4ae0296b152210afc2d49bc7034cf9b6f7fe465e93a05cd8366f613bb974bab |
| Pages used | 5 and 6 (Table 4), 8 and 9 (Table 5) |

### MICRON-ASF18C2GX72AZ-D (a module with ECC, used only as a check)

| | |
|---|---|
| Title | 16GB (x72, ECC, DR) 288-Pin DDR4 UDIMM |
| Publisher | Micron Technology, Inc. |
| Covers | an unbuffered module with ECC and two ranks. Its first page, with the part number, was not read |
| File, revision, date | asf18c2gx72az.pdf, Rev. D, 3/16 |
| URL | https://static6.arrow.com/aropdfconversion/d5004c85ecd8c82643af781a658d1e97c08e2a9b/770634839423192770634739607153asf18c2gx72az.pdf.pdf (Arrow, read in a browser) |
| SHA-256 | 31555664b4f43c9555a7cc06d34b60320b444fbeb1e0c9489de19185728be98c (468450 bytes) |
| Pages used | 3 and 4 (Table 4) |

### MICRON-16GB-DDR4-H (source of `dram_balls_x8.csv`)

| | |
|---|---|
| Title | 16Gb: x4, x8, x16 DDR4 SDRAM |
| Publisher | Micron Technology, Inc. |
| Covers | MT40A4G4, MT40A2G8 (x8), MT40A1G16 |
| File, revision, date | 16gb_ddr4_dram.pdf, Rev. H, 8/2021, 372 pages |
| URL | https://mm.digikey.com/Volume0/opasdata/d220001/medias/docus/8827/16gb-ddr4-sdram.pdf (copy hosted by the distributor DigiKey) |
| SHA-256 | e47c5421e1a8417e2d19dd5f3dd38143aff08a99531354f25cbc6d82a5e1a4dc |
| Pages used | 2 (addressing), 23 (Figure 5), 25 to 27 (Table 3) |

### MICRON-8GB-DDR4-N (used for the density comparison)

| | |
|---|---|
| Title | 8Gb: x4, x8, x16 DDR4 SDRAM |
| Publisher | Micron Technology, Inc. |
| Covers | MT40A2G4, MT40A1G8 (x8), MT40A512M16 |
| File, revision, date | 8gb_ddr4_dram.pdf, Rev. N, 06/18, 387 pages |
| URL | https://mm.digikey.com/Volume0/opasdata/d220001/medias/docus/8734/MT40A1G8SA-062E.pdf (DigiKey) |
| SHA-256 | 3be04317f97f3e06640e4b43912df0ed1cc4a4bc37bc72d30be53a2e97fe70e8 |
| Pages used | 2 (addressing), 24 (Figure 5), 26 to 28 (Table 3) |

### MICRON-4GB-DDR4-E (used for the density comparison)

| | |
|---|---|
| Title | 4Gb: x4, x8, x16 DDR4 SDRAM |
| Publisher | Micron Technology, Inc. |
| Covers | MT40A1G4, MT40A512M8 (x8), MT40A256M16 |
| File, revision, date | 4gb_ddr4_dram.pdf, Rev. E, 11/15, 355 pages |
| URL | https://mm.digikey.com/Volume0/opasdata/d220001/medias/docus/2583/MT40A1G4,%20512M8,%20256M16.pdf (DigiKey) |
| SHA-256 | 9918a87523afaf5e4f95b875e31f85d57de8d4d1dd25040eea34135967c7358c |
| Pages used | 2 (addressing), 19 (Figure 1), 21 to 23 (Table 3) |

## Writing rules

- Subscripts are written as normal letters: V with a small DD is `VDD`.
- Where a cell wraps, the lines are joined. After a slash there is no space, after a comma there is one.
  Spaces that are printed inside one line stay, for example `CB4/ NC`.
- The ball figures show x4 and x8 in one drawing. Note 2 under the figure says that a comma separates the
  configurations, x4 first. `dram_balls_x8.csv` has only the part after the comma. This concerns seven balls:

| Ball | Printed (16 Gb, page 23) | In the table |
|---|---|---|
| A3 | `NF, NF/TDQS_c` | `NF/TDQS_c` |
| A7 | `NF, NF/DM_n/DBI_n/TDQS_t` | `NF/DM_n/DBI_n/TDQS_t` |
| D2, D8, E3, E7 | `NF,DQ4` `NF,DQ5` `NF,DQ6` `NF,DQ7` | `DQ4` `DQ5` `DQ6` `DQ7` |
| N7 | `A17/NF/NC, NF/NC` | `NF/NC` |

## What looks wrong or unusual in the print

Nothing was corrected. These symbols are in the table as printed, in all three Micron module documents:

- Pin 18 is printed `DMI_n/DBI1_n, NC`, with a capital I after DM. The other bytes have a number there.
- Pin 54 is printed `CB6/DBI8_n, NC`. Pin 51 also carries DBI8_n (`DM8_n/DBI8_n, NC`), and the other
  check-bit pins have no DBI name. So DBI8_n is printed on two pins.
- Pins 47, 49 and 56 use a slash (`CB4/ NC`), pins 192, 194, 199 and 201 a comma (`CB5, NC`).
- Pin 225 is printed `A10_AP`. The pin description on page 7 writes A10/AP.

## Notes that change a meaning

The edge table has no numbered footnotes. The text around it and the pin descriptions say:

- The table lists every pin a DDR4 UDIMM can have. The block diagram of each module shows which ones it
  uses (page 4). So `, NC` after a name means: not connected on modules that don't use the function. For
  CB0 to CB7 and byte 8 this is a module without ECC. That last reading is ours. The table doesn't say it.
- EVENT_n (pin 78) has no function on modules without a temperature sensor (page 8).
- If ALERT_n (pin 208) is not used as a signal, it must be connected to VDD on the DIMM (page 8).
- TDQS is not valid for UDIMMs (page 8). The DM pins carry only DM_n or DBI_n.
- NC has no internal connection. NF may have one, but without a function
  (MICRON-ATF16C2GX64AZ-F, page 9).

## Balls that differ between 4, 8 and 16 Gb

All 78 labels were compared. 68 are the same in the three documents. The ten others, as printed:

| Ball | 4 Gb, page 19 | 8 Gb, page 24 | 16 Gb, page 23 | For an x8 chip |
|---|---|---|---|---|
| A3 | `NF, NF/TDQS_c` | `NF, NF/TDQS_c/NF` | `NF, NF/TDQS_c` | same function |
| D2 | `DQ4/NC` | `DQ4/NF` | `NF,DQ4` | DQ4, same function |
| D8 | `DQ5/NC` | `DQ5/NF` | `NF,DQ5` | DQ5, same function |
| E3 | `DQ6/NC` | `DQ6/NF` | `NF,DQ6` | DQ6, same function |
| E7 | `DQ7/NC` | `DQ7/NF` | `NF,DQ7` | DQ7, same function |
| F2 | `C2/ODT1` | `C2/ODT1` | `C2/ODT1/NC` | only for stacked chips |
| G2 | `C0/CKE1` | `C0/CKE1` | `C0/CKE1/NC` | only for stacked chips |
| G8 | `C1/CS1_n` | `C1/CS1_n` | `C1/CS1_n/NC` | only for stacked chips |
| G9 | `RFU/TEN` | `TEN` | `TEN/NF` | see below |
| N7 | `A17/NC` | `A17/NF` | `A17/NF/NC, NF/NC` | not an address of an x8 chip, see below |

- **Row addresses of the x8 chip** (Table 2, page 2 of each document): 4 Gb A0 to A14, 8 Gb A0 to A15, 16 Gb
  A0 to A16. Balls H2, H7 and H8 have the same label in all three, because they are also WE_n, CAS_n and RAS_n.
  So H8 (RAS_n/A16) is a row address only at 16 Gb, and H7 (CAS_n/A15) only at 8 and 16 Gb.
- **A17 (N7)** is a row address only for the 16 Gb x4 chip (page 2). The 16 Gb sheet adds that the A17
  connection depends on the part number (page 25).
- **C0, C1, C2 (G2, G8, F2)** are used only by stacked chips. The 16 Gb sheet says they are NC on x4/x8
  packages with one die (page 25). The 4 and 8 Gb sheets (pages 21 and 26) don't say what they are on one die.
- **TEN (G9)** must be LOW in normal operation (4 Gb page 22, 8 Gb page 27, 16 Gb page 26). On some 4 Gb die
  revisions G9 is RFU, because 4 Gb x4 and x8 chips don't need TEN (page 19, note 4). On Micron 3DS chips it
  is NF and is kept LOW (16 Gb page 26).

## How the rows were copied and checked

Edge table:

1. All 288 symbols were typed from browser screenshots of pages 4 and 5 of MICRON-UDIMM-CORE-B, row by row.
   The plain text of the table in MICRON-ATF16C2GX64AZ-F had already been seen by then, so the two readings are
   not blind to each other.
2. The same table in MICRON-ATF16C2GX64AZ-F was rebuilt by a script from the text layer. The script uses the
   position of each word (`pdftotext -bbox`, Poppler 24.04.0), because the plain text output mixes the columns.
3. The two lists were compared without spaces: 288 pins each, 0 differences.
4. Pages 5 and 6 of MICRON-ATF16C2GX64AZ-F were rendered with `pdftoppm` 24.04.0 at 150 dpi and looked at,
   to see that its text layer agrees with its print.
5. Pages 3 and 4 of MICRON-ASF18C2GX72AZ-D, the module with ECC, were read by eye against the table. All 288 pins
   are there. No difference was seen.

Ball table:

1. The 78 labels of the 8 Gb figure were typed from a picture of its page 24.
2. A script rebuilt each figure from the word positions in its text layer. For 8 Gb there are 0 differences from
   the typed labels. (The font of that figure has no Unicode map and every character code is 29 too low. The
   script adds 29.)
3. For 16 Gb the script found ten labels that differ from the 8 Gb ones. Then the 16 Gb figure on page 23 was read
   at 300 dpi and its 78 labels were written down. So this reading was not blind: the ten differences were
   already known. Compared with the script's output: 78 balls, 0 differences. `dram_balls_x8.csv` comes from this list.
4. For 4 Gb the script found seven labels that differ from the 8 Gb ones. They were checked in the picture of page 19.

What this does not prove: the three module documents come from one publisher and have the same unusual
symbols, so the other two find copying errors, not errors by Micron. An independent publisher has to do that.

## Counts, as found

| Table | Count |
|---|---|
| Edge | 288 rows, pins 1 to 288, none twice |
| Edge, each exactly once | DQ0 to DQ63, CB0 to CB7, DQS0_t/_c to DQS8_t/_c |
| Edge supplies | VSS 94, VDD 26, VPP 5, VTT 2, VDDSPD 1, VREFCA 1 |
| Edge, plain `NC` | 19 |
| Balls | 78 rows, A1 to N9, none twice |
| Ball supplies | VDD 8, VDDQ 6, VSS 9, VSSQ 4, VPP 2, VREFCA 1 |
