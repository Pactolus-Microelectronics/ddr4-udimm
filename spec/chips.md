<!-- SPDX-License-Identifier: CC-BY-SA-4.0 -->
# DRAM chips for the version 2 module

State of the sources: 1 January 2027. The data is in [chips.csv](chips.csv); this page explains it.

The module needs x8 DDR4 chips of 4, 8 or 16 Gb that fit one 78-ball footprint and work as one rank with
the address lines A0 to A16. The first module runs at DDR4-2400. The design goal is DDR4-3200.

## Result in short

- One footprint works for all three densities. Eighteen of the 34 listed parts fit by a ball map that was read.
- A0 to A16 is enough for 4, 8 and 16 Gb x8. Only the 16 Gb **x4** chip needs A17.
- First chip, recommended: **Winbond W664GG8RB-06** (4 Gb). Second source: **Nanya NT5AD1024M8C3-JR** (8 Gb).
  16 Gb option: **Micron MT40A2G8SA-062E:F**. The final choice is the owner's
  (see the cards at the end).
- The largest fitting body is 14.0 x 10.0 mm (ISSI, 2666 at most). Among the parts that reach 3200, the
  longest is 12.0 mm and the widest is 10.0 mm.
  The greatest height is 1.20 mm.

## Method

1. A part is in the list only if a page or data sheet that names it was opened. Search summaries were not used
   as a source.
2. `fits_footprint` is `yes` only if all 78 ball names were seen, in the data sheet picture or in the pin list of
   the maker's IBIS file, and agree with the common map, apart from the
   differences listed under "Differences that touch the shared board". `no` means the ball map shows a second rank. All
   other parts are `not verified`, even if the page says "78-ball".
3. `die` is `monolithic` if a document of the maker says so. `monolithic (deduced)` means: the ball map has
   one CS_n, one CKE, one ODT and no chip ID ball. That proves one rank. It does not prove one die.
4. `body_mm` is width x length, nominal. Length is along the ball rows A to N. Every drawing that was read
   gives a tolerance of 0.1 mm. `height_max_mm` is the maximum with the balls.
5. Documents marked "confidential" were not used. This removes the data sheets of CXMT, Alliance Memory and
   Etron. Their rows come from public web pages and, for Alliance Memory, from its public IBIS files. Copies on
   sites that are neither the maker's nor a distributor's were not used either (SK hynix 16 Gb, ISSI 81024B).
6. `supply_status` is what the page showed on the date in `supply_date`. A shop with 0 in stock says nothing
   about the maker's plans. Mouser and DigiKey product pages asked for a browser check and were **not checked**.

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
| First module | Winbond W664GG8RB-06, 4 Gb, 3200 | Data sheet and IBIS file are open to everybody, without a login. The IBIS file has models for 2400 and 3200. The maker's 2026 selection guide (printed p. 54) marks it as in mass production. | Eight chips give only 4 GB. LCSC lists it with 0 in stock. |
| Second source | Nanya NT5AD1024M8C3-JR, 8 Gb, 3200 | Maker shows "Available". Ball map and drawing were read. | Simulation model needs a login from the sales office. |
| Same body, 8 Gb | Winbond W668GG8TB-06, 3200 | Same package as the first choice, open data sheet of March 2026. The same guide gives 2026 for mass production. | No IBIS file is listed yet. LCSC lists it with 0 in stock. |
| 16 Gb | Micron MT40A2G8SA-062E:F, 3200 | Open data sheet (distributor copy) with rows, ball map and drawing. Maker shows "Production". Same 7.5 x 11 mm body as the first choice. | Simulation model needs a login. LCSC lists it with 0 in stock. A letter of 2025 ends it for compute and data centre customers. |
| 16 Gb, fallback | Alliance Memory AS4C2G8D4A-62BCN, 3200 | Open IBIS file with all 78 balls and 3200 models. | Its data sheet is marked confidential. No height, no stock found. |
| 16 Gb, other | Nanya NT5AD2048M8A3-JR | Maker shows "Available". | No data sheet is listed, so the ball map was not read. |

**16 Gb, Micron against Alliance Memory.** The Micron SA part is better documented: its sheet gives the row
addresses, the ball map, the body and the 1.20 mm height, and the maker lists it as in production. For the Alliance
part no usable sheet was found, but its IBIS file is open, so it is the fallback. Neither was found in stock. The other
single-die Micron parts fit too, but are weaker choices: the maker marks JC as "End of Life", the status of VA was not
checked, and JE is an automotive grade for which the maker's page showed no status.

The -06 part can serve the first module and the final goal. The DDR4-3200 speed table of the Winbond data sheet
allows the DDR4-2400 clock period of 0.833 ns with CL 17 or 18 (W664GG8RB A03, p. 204). Note 9 on p. 205 says
that such lower rates are verified by design and not tested in production. If that matters, the -08 grade is the
DDR4-2400 part.

## Body size

| Group | Largest length | Largest width | Largest height |
|---|---|---|---|
| All parts marked `yes` | 14.0 mm (ISSI A-die, 4 and 8 Gb) | 10.0 mm (same) | 1.20 mm |
| Without the ISSI A-die parts | 13.2 mm (Micron 8 Gb Rev A, PM package) | 10.0 mm (Micron 16 Gb Rev B, VA package) | 1.20 mm |
| Parts marked `yes` that reach 3200 | 12.0 mm (Nanya, Kingston, UniIC) | 10.0 mm (Micron 16 Gb Rev B, VA package) | 1.20 mm |
| The same, without the VA part | 12.0 mm | 9.0 mm (Micron 16 Gb, JC and JE packages) | 1.20 mm |

The height of the two Alliance Memory parts marked `yes` was not found, so the 1.20 mm does not cover them.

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
a single die. If the chip is stacked, the owner is asked again. This is what the four data sheets print:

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
- The row addresses of a 16 Gb x8 chip rest on two data sheets of one maker (Micron) and on the arithmetic above.
- The IBIS files were opened and their headers and pin lists were read. No simulation was run, and nothing here
  says that a model is correct.
- Prices and real stock at the time of an order were not checked.

## Cards for the owner

**1. Which chip goes on the first module?**
- (a) Winbond W664GG8RB-06: gives a **4 GB** module. **No stock was found for it.**
  The owner's condition for balls F2, G2, G8 and N7 is met only in part. The data sheet marks all four as not connected
  (p. 8) and says that this means no electrical connection inside (p. 10). But it never says "single die".
  **Is that enough for the owner to leave the four balls open?**
- (b) Nanya NT5AD1024M8C3-JR: gives an **8 GB** module. The model needs a login.
  Its data sheet marks the four balls as not connected and says "Mono" (p. 3, 5), so the condition is met.
- (c) Winbond W668GG8TB-06: gives an **8 GB** module. No model is listed, and LCSC showed 0 in stock.
  The same question as for (a): not connected, but no word about a single die.

Recommendation: (a). It is the only part found with an open, unmarked data sheet **and** an open IBIS file that
reaches 3200. The maker's guide of December 2025 marks it as in mass production. LCSC showed 0 in stock on
1 January 2027, and no other shop could be checked, so look for stock before the design depends on it.
A stranger can repeat the simulation from public files. The board stays the same for (b), (c) and the 16 Gb option,
Micron MT40A2G8SA-062E:F, which would give a 16 GB module.

On the question in (a), the recommendation is yes: a ball without a connection inside can stay open, however many dies
there are. If the words "single die" are needed, choose (b), or the owner asks Winbond before the design depends on (a).
The Micron sheet does not say it for that part either, so the question comes back if the 16 Gb option is chosen.

**2. How large is the space for each chip?**
All sizes are length x width of the largest body, before clearance.
- (a) 12.1 x 10.1 mm: takes every checked part that reaches 3200.
- (b) 12.1 x 9.1 mm: 1 mm narrower. It leaves out one checked 3200 part, the 16 Gb Micron MT40A2G8VA-062E:B.
- (c) 14.1 x 10.1 mm: also takes the ISSI A-die parts (2666 at most) and Micron's 8 Gb Rev A, whose rate was not checked.

Recommendation: (a). It leaves out no part that is known to reach the goal, and costs 0.5 mm on each side against
(b). If the layout shows that this 0.5 mm keeps capacitors too far from the chip, (b) is the next choice: every part
on the shortlist is 7.5 mm wide, and the VA part is an old die revision with no stock found. (c) is 2 mm longer, for
parts that are not shown to reach 3200.

**3. May data sheets marked "confidential" be read if the maker itself offers them for open download?**
This is the case for Alliance Memory.
Recommendation: no. Use the public IBIS file and product page, and leave the height of its parts open until an unmarked
source exists.

**4. Does the owner want to open accounts at Micron or Nanya for simulation models and newer data sheets?**
Recommendation: not for release A. Files behind a login cannot be checked by a stranger.
