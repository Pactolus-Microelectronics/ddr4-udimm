<!-- SPDX-License-Identifier: CC-BY-SA-4.0 -->
# DRAM chips for the version 2 module

State of the sources: 1 January 2027. The data is in [chips.csv](chips.csv); this page explains it.

The module needs x8 DDR4 chips of 4, 8 or 16 Gb that fit one 78-ball footprint and work as one rank with
the address lines A0 to A16. The first module runs at DDR4-2400. The design goal is DDR4-3200.

## Result in short

- One footprint works for all three densities. Eighteen of the 34 listed parts fit by a ball map that was read.
- A0 to A16 is enough for 4, 8 and 16 Gb x8. Only the 16 Gb **x4** chip needs A17.
- **The simulated chip and the built chip are different parts** (decided by the owner on 1 January 2027).
  Simulate with **Winbond W664GG8RB-06** (4 Gb), because its model is open. Build with an 8 Gb chip: first choice
  **Nanya NT5AD1024M8C3-JR**, fallback **Alliance Memory AS4C1G8D4D-62BCN** only with a data sheet that may be cited.
  No such sheet was found.
- The space for each chip is 12.1 x 10.1 mm (accepted on the same day). At least 14 parts fit the ball pattern **and**
  this space **and** are rated for 3200. Their greatest known height is 1.20 mm.

## Method

1. A part is in the list only if a page or data sheet that names it was opened. Search summaries were not used
   as a source.
2. `fits_footprint` is `yes` only if all 78 ball names were seen, in the data sheet picture or in the pin list of
   the maker's IBIS file, and agree with the common map, apart from the
   differences listed under "Differences that touch the shared board". `no` means the ball map shows a second rank. All
   other parts are `not verified`, even if the page says "78-ball".
   **The word is about the ball pattern only.** `yes` does not say that the body fits the space on the board. Three
   parts marked `yes` are too long for that space; their `note` says so, and "Body size" lists them.
3. `die` is `monolithic` if a document of the maker says so. `monolithic (deduced)` means: the ball map has
   one CS_n, one CKE, one ODT and no chip ID ball. That proves one rank. It does not prove one die.
4. `body_mm` is width x length, nominal. Length is along the ball rows A to N. Every drawing that was read
   gives a tolerance of 0.1 mm. `height_max_mm` is the maximum with the balls.
5. Documents marked "confidential" were not used. This removes the data sheets of CXMT, Alliance Memory and
   Etron. Their rows come from public web pages and, for Alliance Memory, from its public IBIS files. Copies on
   sites that are neither the maker's nor a distributor's were not used either (SK hynix 16 Gb, ISSI 81024B).
6. `supply_status` is what the page showed on the date in `supply_date`. A shop with 0 in stock says nothing
   about the maker's plans. Mouser and DigiKey product pages asked for a browser check and were **not checked**.
   What a price comparison site shows for Mouser is marked as such.

### The marking on the Nanya data sheet

Nanya's 8 Gb C-die sheet carries the box "NTC Proprietary / Level: Property" at the top of its pages
and "All Rights Reserved" at the bottom.
The word "confidential" does not appear in it. The copy is on uttc.com.tw, the site of Union Trillion Tech. That
company describes itself as a distributor of electronic parts and lists Nanya among its brands (seen 1 January
2027). Whether Nanya has authorised it was not checked. The sheet is cited here, not copied.

## Addresses: why A0 to A16 is enough

Column address is A0 to A9 and there are 4 bank groups of 4 banks in every x8 case.

| Density, x8 | Rows | Row address | Read in |
|---|---|---|---|
| 4 Gb | 32K | A0 to A14 | Winbond W664GG8RB A03 p. 6; ESMT M16U4G8512A 1.0 p. 2 |
| 8 Gb | 64K | A0 to A15 | Winbond W668GG8TB A01 p. 6; Micron 8Gb Rev T p. 2; SK hynix H5AN8G8NDJR 1.2 p. 11 |
| 16 Gb | 128K | A0 to A16 | Micron 16Gb Rev H (8/2021) p. 2; Micron 16Gb automotive Rev D p. 2 |

Check: rows x 1024 columns x 16 banks x 8 bits. 2^17 x 2^10 x 2^4 x 2^3 = 2^34 bits = 16 Gb.

Micron's 16 Gb table gives A0 to A17 for x4 and A0 to A16 for x8 and x16 (Rev H p. 2). SK hynix writes that A17 is
defined only for the x4 organisation (H5AN8G8NDJR 1.2, p. 9). On an
x8 chip its ball, N7, is NC, NF or RFU.

## Shortlist

| Role | Part | Why | Against it |
|---|---|---|---|
| **Simulation** | Winbond W664GG8RB-06, 4 Gb, 3200 | Data sheet and IBIS file are open to everybody, without a login, so a stranger can repeat the simulation. The file covers the 2400 and 3200 grades. | **Not for the build:** eight chips give only 4 GB, and no stock was found (LCSC: 0). |
| **Build, first choice** | Nanya NT5AD1024M8C3-JR, 8 Gb, 3200 | Ball map, drawing, timings and capacitance were read. The sheet says "Mono". Maker shows "Available". Eight chips give 8 GB. | Simulation model needs a login from the sales office. |
| **Build, fallback** | Alliance Memory AS4C1G8D4D-62BCN, 8 Gb, 3200 | Open IBIS file with all 78 balls. 210 pieces at a large distributor. Eight chips give 8 GB. | **Blocked today:** its data sheet is marked confidential, and no unmarked one was found. |
| Same body as the simulated chip, 8 Gb | Winbond W668GG8TB-06, 3200 | Open data sheet of March 2026. The maker's 2026 guide gives 2026 for mass production. | No IBIS file is listed yet. LCSC lists it with 0 in stock. |
| 16 Gb | Micron MT40A2G8SA-062E:F, 3200 | Open data sheet (distributor copy) with rows, ball map and drawing. Maker shows "Production". | Simulation model needs a login. LCSC lists it with 0 in stock. A letter of 2025 ends it for compute and data centre customers. |
| 16 Gb, fallback | Alliance Memory AS4C2G8D4A-62BCN, 3200 | Open IBIS file with all 78 balls and 3200 models. | Its data sheet is marked confidential. No stock found. |
| 16 Gb, other | Nanya NT5AD2048M8A3-JR | Maker shows "Available". | No data sheet is listed, so the ball map was not read. |

**16 Gb, Micron against Alliance Memory.** The Micron SA part is better documented: its sheet gives the row
addresses, the ball map, the body and the 1.20 mm height, and the maker lists it as in production. Alliance's
[comparison sheet](https://www.alliancememory.com/wp-content/uploads/16Gb-DDR4-MT40A2G8SA-062EF-vs-AS4C2G8D4A-62BCN.pdf)
(June 2025, p. 1) says "Micron Die, Rev.F" for both parts, so the fallback is not an independent second source. Neither
was found in stock. The other single-die Micron parts fit too, but are weaker choices: the maker marks JC as "End of
Life", the status of VA was not checked, and JE is an automotive grade for which the maker's page showed no status.

## The simulated chip is not the built chip

What this means, in plain words:

- **A pass in simulation is a pass with the Winbond chip.** It does not prove the module with the Nanya or the
  Alliance chip. Every simulation report must name the chip that was simulated and the chip that is fitted.
- The two chips load the lines differently. So the corners are also run with the capacitance of the build chip
  (decided by the owner). This covers the load. It does not cover the drivers, the termination inside the chip or its
  package, because Nanya's model is behind a login.
- The chips also differ in density. The 8 Gb chip uses A15 as a row address and needs 350 ns for a refresh (tRFC1), the
  4 Gb chip 260 ns. So **the SPD data must be written for the fitted chip**, never for the simulated one.
- The board stays the same: same ball pattern, same space.

| Capacitance at the pad, pF, without package | Winbond W664GG8RB, in its model (minimum / typical / maximum) | Nanya C-die, limits at 2400 | Nanya C-die, limits at 3200 | Alliance D-die |
|---|---|---|---|---|
| Data: DQ, DQS, DM | 0.795 / 0.829 / 0.845 | 0.55 to 1.15 | 0.55 to 1.00 | limit 1.0 at most; 0.65 to 0.72 in its model |
| Address, command, control | 0.447 / 0.458 / 0.468 | 0.2 to 0.7 | 0.2 to 0.55 | 0.349 to 0.378 in its model |
| Clock | 0.500 / 0.507 / 0.519 | 0.2 to 0.7 | 0.2 to 0.7 | 0.352 to 0.356 in its model |

Sources: Winbond IBIS file revision 001, `C_comp`, and Alliance IBIS file 1.0, `C_comp`; Nanya 2.8 p. 268 (`CIO`, `CI`,
`CCK`); Alliance comparison sheet of June 2026 (`CIO`). The Winbond data sheet gives no pad capacitance, only the
package (p. 224).
The Winbond values lie inside the Nanya limits, but the Nanya limits reach higher **and** lower. So run both ends.
The package comes on top: Nanya gives its limits for x8 on p. 269, with notes on p. 270.

## The two chips for the build, side by side

| | Nanya NT5AD1024M8C3-JR (first choice) | Alliance AS4C1G8D4D-62BCN (fallback) |
|---|---|---|
| Organisation | 1G x 8, 8 Gb | 1G x 8, 8 Gb |
| Highest rate | 3200 (p. 3) | 3200 (C) |
| At 3200 | CL-nRCD-nRP 22-22-22; tAA, tRCD, tRP 13.75 ns; tRAS 32 ns; tRC 45.75 ns (p. 243) | 22-22-22; tAA, tRCD, tRP 13.75 ns (C). tRAS, tRC: not found |
| At 2400 | CL 17 or 18, CWL 12 or 16 (p. 243). With 13.75 ns and a clock of 0.833 ns: 17-17-17 (calculated). Not tested in production at this rate (p. 245, note 10) | Not found in an unmarked document |
| tRFC1 | 350 ns (p. 54) | Not found |
| Body, width x length | 7.5 x 12.0 mm (p. 5) | 7.5 x 10.5 mm (C) |
| Height | 1.20 mm at most (p. 5) | 1.2 mm (C). The sheet does not say if this is the maximum |
| Fits 12.1 x 10.1 and 12.1 x 9.1 mm | Yes, both | Yes, both |
| F2, G2, G8, N7 | All four NC (p. 5), defined as no connection inside (p. 9) | All four NC in the pin list of the IBIS file. No definition of NC |
| Single die in words | Yes, "M=Mono" (p. 3) | Not found. The owner's condition is **not** met |
| Row address | A0 to A15 (p. 1) | A15 is a pin in the IBIS file. Number of rows: not found |
| Simulation model | Exists, behind a login | [IBIS 1.0](https://www.alliancememory.com/wp-content/uploads/AS4C1G8D4D-62BCN.ibs) of March 2026, open. Its header forbids unauthorised use, so read the terms first |
| Data sheet | 2.8 of March 2025, distributor copy, not marked confidential | 1.0 of March 2026, marked confidential: **not used** |
| What is missing | The simulation model; a check that the distributor copy is authorised | A data sheet that may be cited: ball map, drawing, timings at 2400, tRFC1, die |

Nanya pages are those of data sheet 2.8. (C) is Alliance's own, unmarked one-page
[comparison of the B-die and D-die](https://www.alliancememory.com/wp-content/uploads/8Gb-DDR4-AS4C1G8D4B-62BCN-vs-AS4C1G8D4D-62BCN-Comparison.pdf),
file of 4 June 2026. The same page gives the supply currents of the D-die, for example IDD2N 79 mA, IDD4R 222 mA,
IDD4W 246 mA and IDD7 231 mA at 0 to 95 C. It does not name the data rate for them.

**Is there an Alliance data sheet that may be used? No.** Checked on 1 January 2027: the maker's
[part page](https://www.alliancememory.com/as4c1g8d4d/) and ShopMemory both link the version 1.0 of March 2026, which is
the marked one. Two searches found no other copy. The pages of Mouser, TME, DigiKey and Farnell were blocked for an
automatic reader, so a copy there cannot be excluded. The comparison sheet is no data sheet: it has no ball map, no
drawing and no timing table.

### Stock and price on 1 January 2027

Only information. The owner chooses by stock and price when the order is made. Prices are for one chip, in US dollars,
without tax and shipping. A module needs 8 chips, or 9 with ECC.

| Part | Seller, and where it was seen | Stock | Price |
|---|---|---|---|
| Nanya -JR | [LCSC](https://www.lcsc.com/product-detail/C2943069.html) | Out of stock | 41.95 from 1, 40.08 from 30 ("Reference Only"). LCSC files it under "Oscillators", so check the listing |
| Nanya -JR | Win Source, seen on [OEMsTrade](https://www.oemstrade.com/search/NT5AD1024M8C3-JR) | 4000 | 81.40 for 1, 67.65 from 5. Win Source's own page showed only "Get a Quote" |
| Nanya -JR | [Fusion Worldwide](https://www.fusionww.com/shop/product/4317606/NT5AD1024M8C3-JR) | 64,000 | Not shown. The page prints a wrong supply voltage (1.425 to 1.575 V) |
| Nanya -JR | [Sunhokey](https://sunhokey.cn/products/nt5ad1024m8c3-jr-ddr4-3200-1gmx8-ic-chip) | Number not shown | 25.99 |
| Alliance -62BCN | Mouser, seen on [OEMsTrade](https://www.oemstrade.com/search/AS4C1G8D4D-62BCN) | 210 | 147.53 from 1, 135.97 from 10, 131.49 from 25 |
| Alliance -62BCN | TME, seen on OEMsTrade | 0 | 89.15, 210 pieces at least |
| Alliance -62BCN | [ShopMemory](https://www.shopmemory.com/product/as4c1g8d4d-62bcn/) | "In stock", no number | On request |
| Alliance -62BCN | LCSC | Not listed | - |

OEMsTrade marks Mouser and TME as authorised distributors. It shows no such mark for Win Source. **No authorised
distributor with the Nanya -JR part in stock was found.** Chips from other sellers carry a risk of false or used parts.
The prices of one Nanya part range from 26 to 81 dollars, which is a reason for care, not a bargain. OEMsTrade does not
say how old its numbers are.

### DDR4-3200 chips at DDR4-2400

The first module runs at 2400. Both the simulated and the first-choice chip allow the clock period of 0.833 ns with CL 17
or 18 in their 3200 grade (Winbond W664GG8RB A03 p. 204; Nanya 2.8 p. 243). Both makers say that lower rates are verified
but not tested in production (Winbond p. 205, note 9; Nanya p. 245, note 10).

## Body size

**Accepted by the owner, 1 January 2027: 12.1 x 10.1 mm for each chip** (length x width of the largest body, before
clearance). If capacitors then get too far from the chip, 12.1 x 9.1 mm is the fallback.

At least these 14 parts **fit the ball pattern and the space and are rated for 3200**:

| Density | Parts |
|---|---|
| 4 Gb | Winbond W664GG8RB-06; ESMT M16U4G8512A-QLBG2Z (at 24-24-24) |
| 8 Gb | Winbond W668GG8TB-06; Nanya NT5AD1024M8C3-JR; Micron MT40A1G8SA-062E:R; SK hynix H5AN8G8NDJR-XNC; Kingston D1028AN9CPGXN-U; UniIC SCB12Q8G800BF-06S; Alliance Memory AS4C1G8D4D-62BCN |
| 16 Gb | Alliance Memory AS4C2G8D4A-62BCN; Micron MT40A2G8SA-062E:F, MT40A2G8JE-062E AIT:E, MT40A2G8JC-062E:E and MT40A2G8VA-062E:B |

With the fallback of 12.1 x 9.1 mm the list loses one part, MT40A2G8VA-062E:B (10.0 mm wide).

The other four parts marked `yes`:

| Part | Body, width x length | Why it is not in the list |
|---|---|---|
| ISSI IS43QR85120B-075UBL and IS43QR81024A-075VBL | 10.0 x 14.0 mm | **Too long for the space**, and rated for 2666 only |
| Micron MT40A1G8PM (Rev A) | 9.0 x 13.2 mm | **Too long for the space**; rate not checked |
| Micron MT40A1G8WE (Rev B D G) | 8.0 x 12.0 mm | **Fits the space.** Current limits at 3200 are printed for these dies (Micron 8Gb Rev T p. 325, 327, 334), but no order code with -062E was checked. Page 1 lists the codes and says that not all can be combined, so it does not settle the rate. This is why the list says "at least" |

The sizes behind this decision:

| Group | Largest length | Largest width | Largest height |
|---|---|---|---|
| All parts marked `yes` | 14.0 mm (ISSI A-die, 4 and 8 Gb) | 10.0 mm (same) | 1.20 mm |
| Without the ISSI A-die parts | 13.2 mm (Micron 8 Gb Rev A, PM package) | 10.0 mm (Micron 16 Gb Rev B, VA package) | 1.20 mm |
| Parts marked `yes` that reach 3200 | 12.0 mm (Nanya, Kingston, UniIC) | 10.0 mm (Micron 16 Gb Rev B, VA package) | 1.20 mm |
| The same, without the VA part | 12.0 mm | 9.0 mm (Micron 16 Gb, JC and JE packages) | 1.20 mm |

For the two Alliance Memory parts marked `yes` the maker's comparison sheets print 1.2 mm, but do not say that this is
the maximum.

Add 0.1 mm to length and width for the maximum body. Placement tolerance and rework space come on top. They
are the layout's decision.

All drawings show the same grid: pitch 0.8 mm, 6.4 mm between columns 1 and 9, 9.6 mm between rows A and N.
No drawing that was read has support balls or mechanical balls outside the 78.

Winbond suggests a board land of 0.40 mm or less (W664GG8RB A03, p. 251).

## Differences that touch the shared board

| Ball or value | What the sources say | Result for the board |
|---|---|---|
| G9, TEN | TEN on most parts, with a weak pull-down that the chip *may* have (Winbond A03 p. 10; SK hynix 8Gb 1.2 p. 10). NC on ISSI 4 Gb (p. 2) and Kingston 8 Gb (p. 4). | Tie to VSS. This is right in both cases. |
| F2, G2, G8 | NC on the single-rank parts. On stacked parts they are ODT1, CKE1 and CS1_n (Micron TwinDie Rev H p. 5; ISSI 16 Gb Rev C p. 2), or chip ID balls (Micron 8Gb Rev T p. 24). | Leave open, but only for a single-die chip (next section). |
| N7 | NC, NF or RFU on x8. A17 on 16 Gb x4. | Leave open, under the same condition. |
| H7, CAS_n/A15 and H8, RAS_n/A16 | H7 is a row address bit from 8 Gb up, H8 only at 16 Gb. They are command pins at every density. | Always wire both. |
| L9, ALERT_n | An output, active low. If the ball is **not connected as a signal**, it must be tied to VDD (Winbond A03 p. 10; Nanya 2.8 p. 8; ISSI 4 Gb Rev F p. 5). | Here it is a signal: join it on all chips and wire it to edge pin 208. The pull-up is on the host, none on the module (line S-ALERT of the specification). |
| N3, PAR | Present on every part that was read. | Wire it. |
| B1 and M9, VPP | 2.375 V min, 2.5 V typical, 2.75 V max (SK hynix 8Gb 1.2 p. 13; Winbond 4 Gb A03 p. 179; Nanya 2.8 p. 9; Micron 16Gb Rev H p. 1). Outlier: p. 6 of the Winbond 4 Gb sheet says 2.5 V +/- 0.125 V, against its own p. 10, 179 and 205. | 2.375 to 2.75 V. The host makes this supply, so the module cannot limit it. |
| B9, ZQ | 240 ohm to ground (Nanya 2.8 p. 8; Micron 8Gb Rev T p. 28); ISSI gives 1 % (p. 1). | One resistor for each chip. |
| tRFC1 | 260 ns at 4 Gb and 350 ns at 8 Gb (Winbond p. 233 of each data sheet). 350 ns at 16 Gb (Micron 16Gb Rev H p. 146, table 52). | No change on the board, but the SPD data differs for each density. |

Decoupling: the searched data sheets give no capacitor values for the board. The Winbond DDR4 layout guide 1.0
(p. 14) gives general advice: if possible one capacitor for every pair of power and ground pins, placed close, with
mixed values. It names 0.1 uF, 0.01 uF, several nF, and tens or hundreds of pF as common. It gives no count and is
not a pass limit.

## Is it a single die?

The owner's condition of 1 January 2027: F2, G2, G8 and N7 stay open only if the data sheet of the chosen chip confirms
a single die. If the chip is stacked, the owner is asked again. Later on the same day the owner accepted the Winbond
W664GG8RB sheet as enough: it prints all four balls as NC, without the words "single die". This is what the four data
sheets print:

| Part | F2, G2, G8 and N7 | What the sheet says about the die | Single die in words? |
|---|---|---|---|
| Winbond W664GG8RB-06 (A03) | All four NC (p. 8). NC is "No internal electrical connection" (p. 10). | Nothing about this part. "Monolithic" is only in general notes (for example p. 224, note 5). | **No, only NC** |
| Nanya NT5AD1024M8C3-JR (2.8) | All four NC (p. 5). NC is "No internal electrical connection" (p. 9). | The part number guide, drawn for 1024M8, says "M=Mono" (p. 3). | **Yes, as "Mono"** |
| Winbond W668GG8TB-06 (A01) | All four NC (p. 8). NC is "No internal electrical connection" (p. 10). | Same as the 4 Gb sheet: general notes only. | **No, only NC** |
| Micron MT40A2G8SA-062E:F (Rev H) | One map for several packages (p. 23): C2/ODT1/NC, C0/CKE1/NC, C1/CS1_n/NC. N7 is NF/NC on x8. | The first three are "NC on the x4/x8 SDP" (p. 25). The sheet does not spell out SDP (single-die package) and does not say that this part is one. | **No, not for this part** |

- For Micron the evidence is outside the data sheet: the maker's part page says "Number of Components 1".
  The part list in Micron's letter PCN 35751 also shows a 1 for this part, and a 2 for the 32 Gb part MT40A2G16TBB.
  That column has no title, so it is only a hint.
  N7 is not settled as NC: NF means a connection inside without a function (p. 27). Page 25 says that
  the A17 connection depends on the part number. The x8 chip has no A17 in its address table (p. 2).
- NC on all four balls means that they can stay open. It does not prove how many dies are inside.
- **For the build:** the Nanya chip meets the condition in words. For the Alliance chip AS4C1G8D4D-62BCN only the pin
  list of the IBIS file shows NC on the four balls, and no usable data sheet confirms it. So the condition is open
  for the fallback.

## Stacked parts: traps

- Micron uses the base number MT40A2G8 for single-die and TwinDie parts. The package letters decide. FSE, NRE
  and NEA are TwinDie with two ranks and do **not** fit (TwinDie Rev H, p. 1). NEA has the same 7.5 x 11 body.
- SK hynix H5ANAG8N**C**JR is single die, H5ANAG8N**CM**R and N**DM**R are two dies (product list of 2 February 2021).
- ISSI IS43QR8K02S2A is 16 Gb x8 in 78 balls, but has two ranks.

## 16 Gb plans of Winbond and Nanya

| Date | Maker | What the maker's page says |
|---|---|---|
| 2025-12-03 | Winbond | [Release](https://www.winbond.com/hq/about-winbond/news-and-events/news/2025_1203_winbond_8gb_ddr4_dram_16nm_industrial_embedded.html?__locale=en) on its 8 Gb DDR4: a 16 Gb DDR4 is in development on the same 16 nm process. |
| 2026-11-04 | Winbond | [Release](https://www.winbond.com/hq/about-winbond/news-and-events/news/2026_1104_winbond_16nm_dram_ddr4_lpddr4?__locale=en): 16 Gb DDR4 available by the end of 2026, mass production planned for the second quarter of 2027. It names no x8 version. |
| 2026-08 (file date) | Nanya | [Sustainability report chapter](https://www.nanya.com/ESG/storage/file/f738fac7-d7ab-469d-880e-35e9d009e318?v=1786946617), p. 12: product validation of a 16 Gb DDR4 on its 1B process is planned for 2026. |
| 2026-10-12 | Nanya | [Investor presentation](https://www.nanya.com/Content/InvestorCalendar/6729_20261012_3Q26_Investor%20Conference_EN.pdf), p. 16: DDR4 stays in the portfolio. It does not mention 16 Gb DDR4. |
| seen 2027-01-01 | Nanya | [Part page](https://www.nanya.com/en/Product/4689/NT5AD2048M8A3-JR): NT5AD2048M8A3-JR, 16 Gb x8, 78-ball, 3200, "Available". No data sheet is listed. |

Winbond's [search page](https://www.winbond.com/hq/search/?__locale=en&q=DDR4) (seen 1 January 2027) also lists a 16 Gb part,
W66AGG6TB. It is x16, in 96 balls, with two dies. It does not fit.
Winbond's 2026 selection guide (printed p. 54) lists no 16 Gb DDR4. No page or data sheet of a Winbond 16 Gb
**x8** chip was found.

## End-of-life notices

| Maker | First-hand | Press only |
|---|---|---|
| Micron | [Prepared remarks, fiscal Q3 2025](https://s25.q4cdn.com/621799436/files/doc_financials/2025/q3/Micron_FY25_Q3_Prepared_Remarks.pdf), p. 6: notices sent to mobile, client, data centre and consumer customers, last shipments two to three quarters later. Automotive, industrial, defence and networking customers are to be supplied for several years. The [PCN 35751 letter](https://mm.digikey.com/Volume0/opasdata/d220001/medias/docus/6586/PCN35751_DCL.pdf) of 30 January 2025 ends listed parts for compute and data centre customers. For embedded customers it says there are no plans to end them. | |
| Samsung | No notice from Samsung was found. An [Innodisk notice](https://www.rosch-computer.de/file.jsp?aid=44019&piid=506) of 1 January 2025 names one 16 Gb part as end of life and its successor. | [The Elec, 6 August 2025](https://www.thelec.net/news/articleView.html?idxno=5382): production extended to December 2026. Nothing newer was found, so the status in 2027 is open. |
| SK hynix | No notice from SK hynix was found. | [TrendForce, 9 July 2025](https://www.trendforce.com/news/2025/07/09/news-ddr4-exit-timeline-unfolds-for-top-memory-makers-plans-for-samsung-sk-hynix-and-micron/): last shipments April 2026. [TrendForce, 2 September 2025](https://www.trendforce.com/news/2025/09/02/news-samsung-sk-hynix-reportedly-delay-phase-out-to-2026-as-ddr4-becomes-unexpected-cash-cow/), quoting a Korean newspaper: production continues through 2026. |

This is why the shortlist does not start with a Samsung or SK hynix chip.

## Gaps

- Samsung: no readable public data sheet of a current component was found. The 8 Gb part K4A8G085WG-BCWE is not in the
  table, because no document that was opened names it. Zentel and Intelligent Memory: one
  search each found no public x8 DDR4 data sheet.
- The ball maps of Nanya's 4 Gb, 8 Gb H-die and 16 Gb parts, and of the Etron, GigaDevice and CXMT parts,
  were not read.
- SK hynix 16 Gb H5ANAG8NCJR and ISSI 81024B: the only data sheets that could be read are copies on sites that are
  neither the maker's nor a distributor's. They are not used, so both parts are `not verified`.
- The row addresses of a 16 Gb x8 chip rest on two data sheets of one maker (Micron) and on the arithmetic above. Alliance
  Memory's comparison sheet says A0 to A16 too, but for a Micron die, so it is not independent.
- The IBIS files were opened and their headers and pin lists were read. No simulation was run, and nothing here
  says that a model is correct.
- Stock and prices are those of one day. Mouser, TME, DigiKey, Farnell and Rutronik could not be opened directly.
- No seller was asked, and nobody checked whether the offered chips are genuine.
- The built chip is not simulated with its own model. Nanya's model needs a login, and the owner decided against accounts
  for release A.

## Decisions of the owner

All four were made on 1 January 2027. They replace the cards that stood here.

**1. Which chip? Two roles, two chips.**
- **Simulate with Winbond W664GG8RB-06**, because its model is open. **Do not build with it:** it gives only 4 GB, the module
  is to have 8 or 16 GB, and the chip cannot be bought in small numbers today.
- **Build with an 8 Gb chip.** First choice: Nanya NT5AD1024M8C3-JR. Fallback: Alliance Memory AS4C1G8D4D-62BCN, only if a
  data sheet is found that may be cited. None was found on 1 January 2027, so the fallback is not usable yet.
- The owner chooses by stock and price at the time of the order.
- The simulated and the built chip differ. Every report says so, and the corners are also run with the capacitance of
  the build chip.
- NC on balls F2, G2, G8 and N7 in the Winbond sheet is enough, without the words "single die".

**2. Space for each chip: 12.1 x 10.1 mm**, length x width of the largest body, before clearance. Fallback if capacitors get
too far away: 12.1 x 9.1 mm. The larger option of 14.1 x 10.1 mm was dropped: it only adds parts that are not shown to
reach 3200.

**3. Data sheets marked "confidential" are not used**, even if the maker itself offers them for open download. This is the
case for Alliance Memory.

**4. No accounts at Micron or Nanya for release A.** Files behind a login cannot be checked by a stranger.
