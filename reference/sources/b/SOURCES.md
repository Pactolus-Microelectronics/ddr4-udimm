<!-- SPDX-License-Identifier: CERN-OHL-S-2.0 -->

# Reference data, reading B: Samsung and SK hynix

Two tables, copied from public data sheets of DRAM makers other than Micron. The symbols stand here as
they are printed, also where the print looks wrong. Nothing was corrected.

| File | Rows | Document | Page |
|---|---|---|---|
| `edge_pins.csv` | 288, pins 1 to 288 | `SAMSUNG-M391A-8GB-B-R1.1` | 5 |
| `dram_balls_x8.csv` | 78, balls A1 to N9 | `SKHYNIX-H5AN8G8NCJR-R1.4` | 6 |

Every row of a file comes from the one document and page named in it. Page numbers are the numbers printed
at the foot of the page. (Samsung's own table of contents lists the pin table on page 6. The printed number is 5.)

## Look at these first

1. **Pins 1 and 145 are printed "1.2V,NC". Don't connect them to VDD.** The same document describes a
   "12 V" supply that is not used on UDIMMs (pages 6 and 8), and no pin in its table is labelled 12 V. So
   "1.2V" may be a misprint for "12V". That is our reading, not a correction by Samsung. SK hynix prints "NC"
   on both pins (`SKHYNIX-UDIMM-8GB-D-R1.3`, page 9) and also says 12 V is not used on UDIMMs (page 8).
2. **Pin 30 is printed "TDQS11_t,DQS11_t,NC".** Pin 29 carries the same two `_t` names, and DQS11_c is nowhere
   in the table. The eight other pins of this kind (8, 19, 41, 52, 100, 111, 122, 133) print `_c`, so this
   looks like a misprint. It does not matter for a UDIMM with x8 chips: page 8 says TDQS is not valid for
   UDIMMs, and SK hynix prints "NC" on pin 30.
3. **The colour that note 1 on page 5 speaks of is not in the file.** See "Notes that change the meaning".

## Documents used for the tables

### SAMSUNG-M391A-8GB-B-R1.1
- Title: "288pin ECC Unbuffered DIMM based on 8Gb B-die", data sheet
- Publisher: Samsung Electronics. Revision 1.1, April 2018
- Parts: M391A1K43BB1, M391A1K43BB2, M391A2K43BB1 (x72 ECC UDIMM). Chips on them: Samsung K4A8G085WB (page 4)
- Original URL: https://download.semiconductor.samsung.com/resources/data-sheet/ECC_DDR4_8Gb_B_die_Unbuffered_DIMM_Rev1.1_Apr.18.pdf
  (answered "not found" on 2027-01-01)
- Read from the archived copy of that URL, made on 2024-07-03:
  https://web.archive.org/web/20240703153311id_/https://download.semiconductor.samsung.com/resources/data-sheet/ECC_DDR4_8Gb_B_die_Unbuffered_DIMM_Rev1.1_Apr.18.pdf
- SHA-256: `f1e0128acdb19d9c798a1bfed6494235318dbdd6288aebc1ba229aa231f7af9f` (80 pages)
- Pages used: 5 (table), 4, 6, 7 and 8 (parts, pin descriptions, notes)

### SKHYNIX-H5AN8G8NCJR-R1.4
- Title: "8Gb DDR4 SDRAM", data sheet
- Publisher: SK hynix. Revision 1.4, October 2018
- Parts: H5AN8G4NCJR (x4), H5AN8G8NCJR (x8), H5AN8G6NCJR (x16)
- URL (copy at the distributor LCSC): https://atta.szlcsc.com/upload/public/pdf/source/20220111/B4B18416A3805FBAC024E959426E8602.pdf
- SHA-256: `88fb8191ecc72ee9746688091b06dd8d9cad1dee2c605d72224cc58764ebc806` (47 pages)
- Pages used: 6 (x8 ball table), 5 (x4 ball table), 9 to 11 (descriptions, addresses), 46 (package drawing)
- Revision 1.5 of March 2019 (SHA-256 `e6228de3b7b4b2014e99b980d0437ff363c946c92276d4ec64f52e71528cf299`) has the
  same text on page 6, except the footer. That copy carries the stamp of a data-sheet website, so the unstamped
  Revision 1.4 was used.

## Documents used only as a second look

| Id | Document | Pages | URL and SHA-256 |
|---|---|---|---|
| `SKHYNIX-UDIMM-8GB-D-R1.3` | SK hynix, "DDR4 SDRAM UDIMM, Based on 8Gb D-die", Rev. 1.3, January 2020, x64 and x72 | 3, 5, 8 to 10 | https://assets.sourcengine.com/datasheets/7e3f2db7-98b9-53cd-99d0-e35bb3c9f247.pdf `88af916b4e844725c122d7677497c54f5b74630e376fc00b209ff76c99a20338` |
| `SKHYNIX-H5ANAG8NCJR-R1.5` | SK hynix, "16Gb DDR4 SDRAM", Rev. 1.5, September 2020 | 6, 9 to 11 | https://pdf.jiepei.com/h5anag6ncjr-vkc-45779262.html?page=6 (web viewer: only the text of the pages could be read, there is no file to hash) |
| `IM-IM4G08D4GAB-V2.0` | Intelligent Memory, 4 Gbit DDR4 SDRAM x8, version 2.0 | 3, 4, 7, 8 | https://csi.pl/wp-content/uploads/2024/06/DS_DDR4_4Gb_512Mx8_IM4G08D4GAB.pdf `610d596c2de4cab992cb26a66514dadf9e0f3559877b62243bcfd713f11eee37` |

## How the rows were copied and checked

1. The table pages were rendered with pdftoppm (Poppler 24.04.0): the edge table at 300 dpi, cut into eight strips, and the
   ball table at 130 dpi (Revision 1.5 at 200 dpi). All 288 pins and 78 balls were typed from the pictures.
   **The CSV files are this reading.**
2. Separately, a script rebuilt both tables from the position of every word on the page (`pdftotext -bbox`, same
   Poppler). It puts each word in the cell where it stands and does not use the typed list.
3. The two were compared by script. The final result is 0 differences in 288 pins and 0 in 78 balls. The first run showed
   2 differences, at pins 144 and 288: the script had added the text of the note below the table to these cells.
   The pictures show "RFU" and "VPP". The script's lower table edge was corrected, not the typed list.

Limits of this check: one reader typed both tables and wrote the script. The plain text of the ball page had been seen
before its picture was read. An error in the print itself can't be found this way.

Spelling: where a long name is broken over lines inside a cell, the parts are joined ("TDQS9_t,DQS" + "9_t" is
"TDQS9_t,DQS9_t"). Where two names stand one above the other in a ball cell with no sign between them (A7, H2, H7, H8, J3,
J7), one space stands for the line break.

### Second look at the edge table
The pictures of the SK hynix UDIMM table (pages 9 and 10) were looked at, and its words, rebuilt by position like above,
were compared by script with the Samsung table.
- The functions agree, apart from names that SK hynix leaves out because a UDIMM doesn't use them: TDQS and DQS9 to
  DQS17, C0 to C2, CS2_n, CS3_n, A17, SAVE_n, and "1.2V".
- SK hynix prints wrong pin numbers on page 10. The four rows after 211 are numbered 213, 214, 215, 215, so 212 is
  missing and 215 is there twice. Counted by position (212, 213, 214, 215) the rows are VDD, A5, A4, VDD, like Samsung's.
  This is why the table was not taken from SK hynix.

### Counts, as seen
Edge:
- 288 rows, no pin missing or double.
- Exactly once each: DQ0 to DQ63, CB0 to CB7, DQS0_t/_c to DQS8_t/_c, DM0_n to DM8_n, A0 to A16, BA0, BA1, BG0, BG1.
- Not exactly once: DQS11_t (twice) and DQS11_c (never). See pin 30 above.
- VSS 94, VDD 26, VPP 5, VTT 2, VDDSPD 1, VREFCA 1, RFU 3 (pins 144, 205, 227), "1.2V,NC" 2 (pins 1, 145).
- Pin 239 is printed VSS, by both Samsung and SK hynix.

Balls:
- 78 rows, no ball missing or double.
- Exactly once each: DQ0 to DQ7, DQS_t, DQS_c, CK_t, CK_c, A0 to A16, BA0, BA1, BG0, BG1.
- VSS 9, VSSQ 4, VDD 8, VDDQ 6, VPP 2, VREFCA 1, NC 4 (F2, G2, G8, N7).

## Notes that change the meaning (edge)

- **Note 1, page 5:** names in a light colour are not for UDIMM wiring, for example A17 on pin 234. In this file all
  text in the table is black (checked in the page's drawing commands and in the pixels), so the table alone does not
  show which names are meant. The descriptions in the same document do say it for these:
  - TDQS names: not valid for UDIMMs (pages 6 and 8).
  - A17 (pin 234): the pin is NC on UDIMMs (page 6, note 1).
  - CS2_n (pin 93), CS3_n (pin 237), C0 (pin 93), C1 (pin 237), C2 (pin 235): not used on UDIMMs (page 7).
  - DQS9 to DQS17 and SAVE_n (pin 230): this document gives no statement. SK hynix leaves these names out.
- **CB0 to CB7 and DM8_n** are printed with ",NC". The table is for x72 modules. The document does not say in words
  when NC applies.
- **RAS_n, CAS_n, WE_n** share their pins with A16, A15, A14 (page 6, notes 2 to 4).

## Orientation of the ball table

It is a **top view**: looking down on the chip on the board, through the package, with A1 at the top left. Three signs:
- The table on page 6 is headed "Top view", with column 1 on the left.
- The drawing on page 46 has the A1 index mark at the top left in the view called TOP.
- In the view of the same drawing called BOTTOM the columns run 9, 8, 7, 3, 2, 1 from left to right, which is the
  mirror image.

So a footprint drawn from the component side has A1 at the top left and needs no mirroring.

## Balls that differ between densities (x8)

| Ball | 4 Gb (Intelligent Memory) | 8 Gb (SK hynix) | 16 Gb (SK hynix) |
|---|---|---|---|
| G9 | NC (page 4) | TEN (page 6) | TEN (page 6) |
| H7 | CAS only, no A15 (page 4) | CAS_n A15 (page 6) | CAS_n A15 (page 6) |
| H8 | RAS only, no A16 (page 4) | RAS_n A16 (page 6) | RAS_n A16 (page 6) |
| Row address | A0 to A14 (page 3) | A0 to A15 (page 11) | A0 to A16 (page 11) |

- The 4 Gb document is not consistent about TEN. Its ball table has no TEN ball (G9 is NC, page 4), but its state
  diagram names TEN (page 7) and its power-up steps say to hold TEN low (page 8). Ask the maker before this part is used.
- TEN is optional on x4 and x8 chips of 8 Gb and more (SK hynix 8 Gb and 16 Gb, page 10).
- A17 exists only on x4 chips (SK hynix 8 Gb and 16 Gb, page 9). Ball N7 is NC in the 8 Gb x8 table.
- On H8 the 8 Gb x8 chip prints A16 but does not use it as a row address. The 16 Gb x8 chip does.
- The 8 Gb and 16 Gb tables of SK hynix have exactly the same set of names. For the 16 Gb part only the text was
  readable, not the picture, so **the place of each name on the 16 Gb part was not checked**.
- The 4 Gb column is one maker's part. Other makers' 4 Gb chips may differ. Apart from the three balls above, its table
  was compared by eye with the SK hynix table, and the same functions stand on the same balls.

## Independence

- **Who published:** the edge table is by Samsung, for Samsung modules with Samsung chips. The ball table is by SK hynix, for
  SK hynix chips. Both companies make their own DRAM. They are not module makers that print another maker's table.
- **Signs of a reprint of Micron's table:** none found inside these documents. The name Micron does not occur in the
  text, and no Micron part is listed. We opened no Micron document for this reading, so we can't say how close
  the wording is to Micron's. Whoever compares reading A with reading B should look at that.
- **Signs of a common origin:** there are some. Samsung and SK hynix describe several module pins in the same words
  (for example the 12 V line), and both repeat the same explanations of the signals. Samsung's note 1 speaks of
  "this specification". The likely common source is the JEDEC standard. So Samsung and SK hynix are not two fully
  separate witnesses, and the same may be true of any DRAM maker.
- **What agreement can't show:** all publishers build to the same JEDEC standard. Agreement between A and B shows
  that the copying is right. It would not show an error in the standard itself.

## Not used

- Three Nanya data sheets (8 Gb A, C and H die) were downloaded, and only their cover text and page headings were seen. They are marked "NTC Proprietary,
  Level: Property" on the pages seen, so nothing was taken from them.
- Two more sheets were downloaded and nothing was taken from them: "8G bits DDR4 SDRAM" (D1028AN9..., from the
  distributor DigiKey) and Samsung's x16 sheet K4A8G165WC.
- Samsung's component data sheet for K4A8G085WB was not found at a place that could be opened.
