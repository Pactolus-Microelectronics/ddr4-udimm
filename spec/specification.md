<!-- SPDX-License-Identifier: CC-BY-SA-4.0 -->
# Specification of the version 2 module

State: 1 January 2027. Nothing here has been built or measured.

This page says what the module must be: an unbuffered DDR4 module (UDIMM) with 288 pins, one rank of eight x8
chips, and room for a ninth chip for ECC. The same lines, for a program, are in
[requirements.csv](requirements.csv). [rules.json](rules.json) holds the part that the netlist check can test.

**How to read a line**

- **Status.** *sourced*: the document says it on that page. *derived*: we worked it out from the sources, and the
  way is under [Derivations](#derivations). *proposed*: no public source gives it for a module. Where the
  owner has accepted the proposal, the source column says "Accepted by the owner, 1 January 2027". Where the
  owner gave the value, it says "Decided by the owner, 1 January 2027". Four
  lines have no answer yet: D-TOPCORNER, D-HOLE, D-PLATING and D-BEVEL. They wait for JEDEC MO-309, which was not read.
- **Source.** A short key and the page number printed on the page. The keys are under [Sources](#sources).
- **Parts.** J1 is the card edge. U1 to U8 are the DRAMs of bytes 0 to 7. U9 is the ECC DRAM. U10 is the SPD chip.
- Which pin number carries which signal is in `reference/`, and not here.
- Limits for impedance, delay, signal margin and noise are in `limits.csv`, and not here.

**What this page does not prove.** One reader read the sources. A second reader checked a part of the lines. The drawings and block diagrams were read as
pictures. JEDEC's own documents were not read: they need a login. The module sheets come from companies that all
build to the JEDEC standard, so their agreement shows that we copied well, and not that the standard was met.

## Gate before the schematic is released

**Balls F2, G2, G8 and N7 (B-DIE).** They stay open only if the DRAM chip that is **built** on the module has a **single die**.
The simulated chip (N-SIM) does not count here. On a stacked chip they can
be real inputs. The netlist check can't see which chip will be bought, so people must do this:

- [ ] The chip that is built (N-BUILD) is named, with its full part number and the revision of its data sheet.
- [ ] That data sheet says that the chip has one die.
- [ ] F2, G2, G8 and N7 are each confirmed there as balls that may stay open. N7 can be A17 on some part numbers.
- [ ] If the chip is stacked: stop. The owner decides again.

Until all of this is done, the schematic is not released. Decided by the owner, 2027-01-01 (`reference/decisions.csv`).

What we know on 1 January 2027, before the owner has chosen the chip:

- **Nanya NT5AD1024M8C3-JR, first choice.** Its sheet prints NC on all four balls (NA8 5) and explains NC as no connection
  inside (NA8 9). Its part number guide says "M=Mono" (NA8 3). This would meet the gate. The boxes stay empty until this chip,
  with this revision of the sheet, is the one that is ordered.
- **Alliance Memory AS4C1G8D4D-62BCN, fallback.** Its data sheet is marked confidential, so it was not read. The gate can't be met
  without a sheet that may be cited.

## Two builds of one board

| | Without ECC | With ECC |
|---|---|---|
| DRAMs | U1 to U8 | U1 to U9 |
| Parts left out | U9, its 11 series resistors, its ZQ resistor and its capacitors | none |
| Temperature sensor (E-TS, accepted by the owner) | no | yes |
| Pad 7 of the SPD chip | to VSS (E-PIN7-VSS) | to EVENT_n (E-EVENT) |
| EVENT_n at the card edge | open: its trace ends at the empty place of E-EVENT | to pad 7 only |

`rules.json` covers both builds. Its counts are for the board with ECC. Three capacitor rules also have a smaller count
for the board without ECC (`min_count_no_ecc`, see [C-VDD, C-VPP, C-VREFCA](#derivations)).

### How a script reads the values

The lines T-, C-, B-ZQ and B-TEN have a plain form in the columns `value` and `unit`, so that a script can compare them with
`rules.json`. The unit is `ohm` or `uF`.

| Form | Example | Meaning |
|---|---|---|
| `LOW-HIGH` | `33-39` | the smallest and the largest value allowed |
| `VALUE` | `0.1` | only this value: LOW and HIGH are the same |
| `N9/N8 x VALUE` | `45/40 x 2.2` | at least N9 capacitors of this value on the board with nine DRAMs, at least N8 with eight |

- C- lines always have both counts and one value, no range. T- and B- lines have no count. In `rules.json`, N9 is `min_count` and N8 is `min_count_no_ecc`.
  Without `min_count_no_ecc`, N8 is the same as N9.
- In C- lines, `farads_min` and `farads_max` are equal. A capacitor of another value does not count, so the run is red if fewer than
  N9 or N8 have the right value. An **extra** capacitor of another value on the same two nets is not reported. A person must see it.
- As a regular expression: `^(?:(\d+)/(\d+) x )?(\d+(?:\.\d+)?)(?:-(\d+(?:\.\d+)?))?$`
- The `id` in `rules.json` is the id of the line. One line has no rule of its own: T-CK0-C is `farads_min` and `farads_max` of
  the rule T-CK0. B-TEN has only an upper limit in the rules (`ohms_max`), because a direct wire is 0 ohm.

**Series resistors.** Shipped modules have a 15 ohm resistor in every data line (T-DQ). The resistor cuts the line into two
nets. The edge side keeps the name of the signal, for example DQ0. The DRAM side needs another name. The rule `series` in
`rules.json` lists these 99 lines, so that the netlist check can follow a line through its resistor.

On the ECC sheets of Samsung (SAE 10) and SK hynix (HY 14-15), command, address and clock reach the chips in the
order of bytes 0, 1, 2, 3, ECC, 4, 5, 6, 7. Without U9 its place in the middle of the line stays empty. Simulate both builds.

## Signals at the card edge

The S-REF lines give the reference voltage of each group. "Open" means: no copper beyond the pad,
no part, no other net.

| Id | Item | What | Value | Source | Status |
|---|---|---|---|---|---|
| S-CK0 | CK0_t, CK0_c | Input. Clock pair of rank 0. To every DRAM, one after the other (fly-by), then T-CK0. | 2 pins | MU8 8, SAE 10 | sourced |
| S-CK1 | CK1_t, CK1_c | Input. Clock pair of rank 1. Goes to no chip on this module. It is not left open: it ends in T-CK1. | 2 pins | MU8 8, HY 13, HY 15 | sourced |
| S-CKE0 | CKE0 | Input. Clock enable. To every DRAM, then T-CTRL. | 1 pin | MU8 8, SAE 10 | sourced |
| S-CS0 | CS0_n | Input, active low. Chip select. To every DRAM, then T-CTRL. | 1 pin | MU8 8, SAE 10 | sourced |
| S-ODT0 | ODT0 | Input. Turns the on-die termination of the data lines on. To every DRAM, then T-CTRL. | 1 pin | MU8 8, SAE 10 | sourced |
| S-RANK1 | CKE1, CS1_n, ODT1 | Input. They belong to rank 1. This module has one rank, so the pads stay open. The block diagrams of one-rank modules show no chip and no resistor on them. Decided by the owner, 2027-01-01: the pins keep their names and connect to nothing. | 3 pins | MU8 8, MU4 4, SAE 10, DEC pins 89, 91, 203 | derived |
| S-STACK | C0, C1, C2, CS2_n, CS3_n | Not used on UDIMMs. Pads stay open. Pin numbers: see reference/. | 0 nets | SAE 7, HY 6 | sourced |
| S-ACT | ACT_n | Input, active low. Row activate command. To every DRAM, then T-CA. | 1 pin | MU8 8, SAE 10 | sourced |
| S-BA | BA0, BA1 | Input. Bank address. To every DRAM, then T-CA. | 2 pins | MU8 8, SAE 10 | sourced |
| S-BG | BG0, BG1 | Input. Bank group address. To every DRAM, then T-CA. | 2 pins | MU8 8, SAE 10 | sourced |
| S-A | A0 to A16 | Input. Address; A14, A15 and A16 are also WE_n, CAS_n and RAS_n; A10 is also AP and A12 is also BC_n. To every DRAM, then T-CA. All 17 are needed for every density (see N-ROW). | 17 pins | MU8 8, SAE 10 | sourced |
| S-A17 | A17 | Used by x4 chips only. Not connected on a UDIMM. Pad stays open. | 0 nets | SAE 6, MU16 7 | sourced |
| S-PAR | PAR | Input. Even parity of command and address. To every DRAM, then T-PAR. | 1 pin | MU8 8, SAE 10 | sourced |
| S-ALERT | ALERT_n | Output, active low, open drain. CRC or parity error. The pins of all DRAMs are joined and go to the edge. No resistor on the module: the pull-up to 1.2 V is on the host. | 1 pin | MU8 8, MU16 8, NXP 7 | sourced |
| S-RESET | RESET_n | Input, active low, CMOS levels of 80 % and 20 % of VDD. To every DRAM. No resistor on the module. | 1 pin | MU8 8, M8 27 | sourced |
| S-EVENT | EVENT_n | Output, active low, open drain. Only used if the SPD chip has a temperature sensor. Pull-up on the host, to VDDSPD. How to connect it: S-EVENT-NET and E-EVENT. | 1 pin | HY 8, MU16 8, RE 9 | sourced |
| S-EVENT-NET | EVENT_n, where the net may go | Decided by the owner, 2027-01-01: only to the temperature sensor, and open in the build without one. So: to pad 7 of U10 through the resistor E-EVENT, and to nothing else. | U10 pad 7 or open | DEC pin 78 | derived |
| S-SA | SA0, SA1, SA2 | Input. Address of the SPD chip. Wired straight to its address pins; the host sets the level. | 3 pins | MU8 8, MU16 8 | sourced |
| S-SCL | SCL | Input. Clock of the SPD bus. Pull-up on the host. | 1 pin | MU8 8, HY 8 | sourced |
| S-SDA | SDA | Input and output, open drain. Data of the SPD bus. Pull-up on the host. | 1 pin | MU8 8, HY 8 | sourced |
| S-SAVE | SAVE_n | For NVDIMMs (modules that keep their data without power). Not used here. Pad stays open. The sheet of this UDIMM says 'SODIMMs' in this line. | 0 nets | HY 8 | sourced |
| S-NOTERM | RESET_n and ALERT_n, no resistor | Both go straight to every DRAM. Micron's block diagrams draw them as plain lines and leave them out of the list of terminated lines. Samsung and SK hynix don't draw them at all. So this rests on one maker. | 0 resistors | MU8 8, MU4 10, NXP 7 | derived |
| S-RFU | RFU, NC | No connection on the module. | 0 nets | HY 8, MU16 9 | sourced |
| S-12V | 12V, NC (pins 1 and 145) | Not used on UDIMMs. The sheets print different names. Decided by the owner, 2027-01-01: the name is '12V, NC', the pads stay open, and a connection to any net is an error. | 0 nets | SAE 6, SAE 8, HY 8, DEC pins 1, 145 | sourced |
| S-DQ | DQ0 to DQ63 | Input and output. Eight lines to each of U1 to U8, each through T-DQ. Terminated in the chips (ODT) and in the host. | 64 pins | MU8 8, SAE 10 | sourced |
| S-CB | CB0 to CB7 | Input and output. ECC lines. To U9 through T-DQ. In the build without ECC, U9 and its parts are not fitted. | 8 pins | SAE 10, HY 14 | sourced |
| S-DQS | DQS0_t/_c to DQS7_t/_c | Input and output. One strobe pair for each of U1 to U8, each line through T-DQ. | 16 pins | MU8 8, SAE 10 | sourced |
| S-DQS8 | DQS8_t, DQS8_c | Input and output. Strobe pair of U9, each line through T-DQ. Without ECC it ends at the empty place of U9. | 2 pins | SAE 10 | sourced |
| S-DM | DM0_n to DM7_n | Input (data mask) or input and output (DBI, data bus inversion), set by the host. One for each of U1 to U8, through T-DQ. | 8 pins | MU8 8, SAE 10 | sourced |
| S-DM8 | DM8_n | Same for U9, through T-DQ. | 1 pin | SAE 10 | sourced |
| S-TDQS | TDQS and DQS9 to DQS17 names | Not valid for UDIMMs. The _c pads stay open. Pin numbers: see reference/. | 0 nets | SAE 8, HY 6, MU16 9 | sourced |
| S-VSS | VSS | Ground pins at the edge. | 94 pins | SAE 5, MU16 5-6 | derived |
| S-VDD | VDD | Supply pins at the edge. | 26 pins | SAE 5, MU16 5-6 | derived |
| S-VPP | VPP | Supply pins at the edge. | 5 pins | SAE 5, MU16 5-6 | derived |
| S-VTT | VTT | Supply pins at the edge. | 2 pins | SAE 5, MU16 5-6 | derived |
| S-VREFCA | VREFCA | Input. Reference for command, address and control. To every DRAM. | 1 pin | SAE 5, MU8 8 | sourced |
| S-VDDSPD | VDDSPD | Supply pin of the SPD chip. | 1 pin | SAE 5, MU8 8 | sourced |
| S-REF-CA | Reference of command, address and control | VREFCA. This is for S-CKE0, S-CS0, S-ODT0, S-ACT, S-BA, S-BG, S-A and S-PAR. | VREFCA | HY 8, TI 14 | sourced |
| S-REF-CK | Reference of the clock | The crossing of the two lines of the pair. | CK_t / CK_c crossing | HY 6 | sourced |
| S-REF-DQ | Reference of the data lines | VREFDQ, made inside each receiver, so there is no pin for it. The on-die termination goes to VDDQ. This is for S-DQ, S-CB, S-DM and S-DM8. | VREFDQ (internal) | TI 14, M8 296 | sourced |
| S-REF-CMOS | Levels of RESET_n and TEN | High is 80 % of VDD or more, low is 20 % of VDD or less. The values are for VDD = 1.2 V. | 0.96 min; 0.24 max V | M8 27 | sourced |
| S-REF-SPD | Supply of SA0 to SA2, SCL, SDA and EVENT_n | VDDSPD. | VDDSPD | HY 8, RE 9, RE 29 | sourced |

## DRAM balls that need a decision

Every other ball goes to the net of its name.

| Id | Item | What | Value | Source | Status |
|---|---|---|---|---|---|
| B-ZQ | ZQ | Each DRAM has its own resistor from ZQ to VSS: 240 ohm, 1 %. Not shared. | 237.6-242.4 ohm | MU8 8, M8 28, SAE 10 | sourced |
| B-TEN | TEN (G9) | Must be low in normal use. Tie it to VSS (decided by the owner, 2027-01-01). No module sheet shows how. Accepted by the owner: a direct wire, so 0 ohm and no part. The check also lets one resistor of at most 1 kohm pass, the value in ISSI's guide for chips on a board. Exactly one connection for each chip. | 0-1000 ohm | M8 27, M8 257, ISSI 4, DEC ball G9, Accepted by the owner, 1 January 2027 | proposed |
| B-TDQSC | TDQS_c (A3) | Not used on a UDIMM. Leave it open. | 0 nets | SAE 8, M8 24 | sourced |
| B-NC | F2, G2, G8, N7 | No function on an x8 chip with one die. Leave them open, but only under the condition of B-DIE. Winbond and Nanya print NC on all four. ISSI prints RFU on N7, and Micron lists other names beside NC. Chips with two ranks have ODT1, CKE1 and CS1_n on F2, G2 and G8 (N-DDP). | 0 nets | W4 8, W8 8, NA8 5, 9, IS4 2, M16 23 | sourced |
| B-DIE | Gate: F2, G2, G8, N7 and the chip that is built | Decided by the owner, 2027-01-01: the four balls stay open only if the chosen chip has a single die. Confirm all four in the data sheet of the chip that is built (N-BUILD), not of the chip that is simulated, before the schematic is released. If that chip is stacked, the owner decides again. | 1 die | DEC balls F2, G2, G8, N7 | derived |
| B-VDDQ | VDDQ and VDD, VSSQ and VSS | VDDQ is joined to VDD on the module, and VSSQ to VSS. | 1 net each | SAE 58, WBG 6 | sourced |
| B-SWAP | Order of data lines | Lines may change places inside a group of four. The four lines of a group stay together. Shipped modules do this. | 4 lines | MU8 4, MU16 10 | sourced |

## The DRAM chip: simulated and built

The owner split the two roles on 1 January 2027. **The simulated chip and the built chip differ**, so a simulation that
passes speaks for the board with the Winbond model. It does not prove the module with the built chip.

| Id | Item | What | Value | Source | Status |
|---|---|---|---|---|---|
| N-SIM | Chip in the simulation | Winbond W664GG8RB-06, 4 Gb, DDR4-3200, because its simulation model is open. It is not the chip on the built module. Run the corners also with the input capacitance of the chip that is built. | W664GG8RB-06 | W4 6, Decided by the owner, 1 January 2027 | derived |
| N-BUILD | Chip on the built module | A chip of 8 Gb. First choice: Nanya NT5AD1024M8C3-JR. Fallback: Alliance Memory AS4C1G8D4D-62BCN, only if a data sheet is found that may be cited. The owner decides by stock and price when ordering. So the built chip and the simulated chip differ. | 8 Gb | NA8 2-3, Decided by the owner, 1 January 2027 | derived |
| N-SIZE | Memory size of the first built module | Eight chips of 8 Gb (N-BUILD) give 8 GB. The ECC chip does not count. The owner decided on 8 or 16 GB, so 16 GB stays possible, with chips of 16 Gb on the same board. | 8 GB | NA8 2 | derived |
| N-AREA | Space kept free for each DRAM | Takes every checked chip that reaches 3200, at its largest size (spec/chips.md). Room for placement comes on top. If the capacitors then stand too far away: 12.1 x 9.1 mm, which loses one 16 Gb part. | 12.1 x 10.1 mm | NA8 5, Accepted by the owner, 1 January 2027 | proposed |

## Supplies

The limits hold at the edge pins of the module (MU16 page 18). Currents are for the chips only.

| Id | Item | What | Value | Source | Status |
|---|---|---|---|---|---|
| P-HOST | Who makes the supplies | The host makes VDD, VPP, VTT, VREFCA and VDDSPD. The module has capacitors, and no regulator. | 0 regulators | MU8 8, SAE 10 | derived |
| P-VDD | VDD (and VDDQ) | DC limits, 0 Hz to 250 kHz. Nominal 1.2 V. | 1.14 to 1.26 V | M8 256, MU16 16, SAE 13 | sourced |
| P-VDD-AC | VDD noise above 250 kHz | Allowed only while VDD stays inside P-VDD. | -60 to +60 mV | M8 256 | sourced |
| P-VPP | VPP | DC limits, 0 Hz to 250 kHz. Nominal 2.5 V. | 2.375 to 2.75 V | M8 256, MU16 16, SAE 13 | sourced |
| P-VPP-AC | VPP noise above 250 kHz | Allowed only while VPP stays inside P-VPP. | -120 to +120 mV | M8 256 | sourced |
| P-VTT | VTT | Nominal VDD/2. Limits: 0.49 x VDD - 20 mV to 0.51 x VDD + 20 mV. The value is for VDD = 1.2 V. | 0.568 to 0.632 V | MU16 16 | derived |
| P-VREFCA | VREFCA | DC limits: 0.49 x VDD to 0.51 x VDD. The value is for VDD = 1.2 V. It is a reference and feeds no load. | 0.588 to 0.612 V | MU16 16, M8 257 | derived |
| P-VREFCA-AC | VREFCA noise | Largest short deviation from its average: 1 % of VDD. The value is for VDD = 1.2 V. | -12 to +12 mV | M8 257 | derived |
| P-VDDSPD | VDDSPD | Range for the module, as SK hynix prints it and as PWR-08 in limits.csv. Kingston prints 2.2 to 3.6 V for its module. The SPD chips accept 2.2 V too. Micron and Samsung print 2.5 V as nominal; Samsung also allows 3.3 V. | 2.25 to 3.6 V | HY 3, KI 1, MU16 1, SAE 8, ST 6, ON 3, RE 3 | sourced |
| P-ORDER | Ramp order | VPP before VDD or together with it; VDD before VDDQ, VTT and VREFCA or together with them. VPP is never below VDD. | VPP, VDD, VTT and VREFCA | M8 39-40, MU16 16 | sourced |
| P-RAMP | VDD ramp time | From 300 mV to the lower limit of VDD. | 200 max ms | M8 256 | sourced |
| P-SLEW | Slew rate while ramping (VDD, VDDQ, VPP) | Measured from 300 mV to 80 % of the lower limit. | 0.004 to 600 V/ms | M8 39 | sourced |
| P-VTT-RAMP | VTT after the ramp | Upper limit when the ramp is complete. | 0.76 max V | M8 39 | sourced |
| P-LOWPINS | RESET_n and TEN while ramping | Both stay below 0.2 x VDD. TEN stays low for at least 700 us after the supplies are stable. | 0.2 x VDD max V | M8 39 | sourced |
| P-ABS | Absolute maximum, VDD and VPP | Above this the chip can be damaged: VDD 1.5 V, VPP 3.0 V. | 1.5; 3.0 V | MU16 16, SAE 13 | sourced |
| P-IDD-64 | VDD current, 8 chips of 16 Gb | Largest value in this module sheet: burst read (IDD4R) at DDR4-3200, die revision B. Not for the design of the supply: use PWR-16 and PDN-01 in limits.csv, which take higher chip currents. | 1616 mA | MU8 6 | sourced |
| P-IDD-72 | VDD current, 9 chips of 8 Gb | Largest value in the module sheets that were read: burst refresh (IDD5B) at DDR4-2666. At DDR4-2400 the same sheet prints 1791 mA. Not for the design of the supply: use PWR-16 and PDN-01 in limits.csv, which take higher chip currents. | 1944 mA | SAE 58 | sourced |
| P-IDD-72-16 | VDD current, 9 chips of 16 Gb | No sheet was found. P-IDD-64 times 9/8. Not for the design of the supply: use PWR-16 and PDN-01 in limits.csv, which take higher chip currents. | 1818 mA | MU8 6 | derived |
| P-IPP-72 | VPP current, 9 chips of 8 Gb | Largest value in the module sheets that were read: burst refresh (IPP5B). Not for the design of the supply: use PWR-17 in limits.csv. | 473 mA | HY 73 | sourced |
| P-IVTT-MAX | VTT current limit of a module | Between -750 and +750 mA. | 750 mA | MU16 16 | sourced |
| P-IVTT | VTT current of this module, upper bound | 26 lines, all at 0 V, 33 ohm, VDD at 1.26 V, VTT at its upper limit, driver resistance ignored. | 522 mA | MU16 16, ISSI 4 | derived |

## Dimensions

All heights start at the lowest edge, which is the middle part. Datum: the centre of the key and the lowest edge, as in the
TE drawing. JEDEC MO-309 is the real outline. Micron calls its drawing "for reference only".

| Id | Item | What | Value | Source | Status |
|---|---|---|---|---|---|
| D-LEN | Length | Over the two ends. | 133.35 +/-0.13 mm | MU16 24, SAE 79, TE sheet 2 | sourced |
| D-HEIGHT | Height | From the lowest edge to the top. | 31.25 +/-0.15 mm | MU16 24, SAE 79, TE sheet 2 | sourced |
| D-THICK | Board thickness | At the contacts. | 1.40 +/-0.10 mm | SAE 79, HY 77, TE sheet 2, MU16 24 | sourced |
| D-BOW | Bow of the board | Largest bow in the socket drawing's module layout. | 0.40 max mm | TE sheet 2 | sourced |
| D-COUNT | Contacts | 144 on each side: 77 on the long side of the key and 67 on the short side. | 288 contacts | SAE 79, TE sheet 2 | derived |
| D-PITCH | Contact pitch | Centre to centre. | 0.85 mm | MU16 24, SAE 79, TE sheet 2 | sourced |
| D-PAD-W | Contact width | See the item. | 0.60 +/-0.03 mm | SAE 79, HY 77, TE sheet 2 | sourced |
| D-PAD-L | Upper end of the contacts, from the board edge | Measured from the board edge below the contact, so the strip without copper (D-PAD-GAP) is inside this number. 2.60 where the edge is lowest (middle), 2.10 where it is 0.50 higher (ends). TE prints 2.60 and the step of 0.50, but not the 2.10. The upper ends of all contacts are in one line. | 2.60; 2.10 mm | SAE 79, HY 77, TE sheet 2 | sourced |
| D-PAD-CU | Length of the copper of a contact | D-PAD-L minus D-PAD-GAP: 2.25 to 2.40 in the middle, 1.75 to 1.90 at the ends. The larger numbers come from a drawn value (TE), so they are no upper limits. | 2.25-2.40; 1.75-1.90 mm | SAE 79, HY 77, TE sheet 2 | derived |
| D-PAD-GAP | Strip without copper between contact and board edge | TE draws 0.20; that is a drawn value and not a minimum. Samsung prints 0.25 in Detail B,E and 0.35 at most in Detail A. SK hynix prints 0.35 at most. No source prints a minimum. | 0.20 to 0.35 mm | TE sheet 2, SAE 79, HY 77 | sourced |
| D-PIN1 | First contact | Centre of pin 1 from the end of the board. The same for pin 144 from the other end. | 3.35 mm | MU16 24, SAE 79, HY 77 | sourced |
| D-SPAN | Contact groups | Pin 1 to 77, then pin 78 to 144, centre to centre. | 64.60; 56.10 mm | MU16 24, SAE 79, HY 77, TE sheet 2 | sourced |
| D-KEY-PINS | Key notch, between which pins | Between pins 77 and 78 on the front, and between 221 and 222 on the back. | 77/78; 221/222 pins | SAE 5, TE sheet 2, HY 77 | sourced |
| D-KEY-X | Key notch centre, from the pin 1 end | Measured along the lower edge. | 72.25 mm | MU16 24, KI 2 | sourced |
| D-KEY-X2 | Key notch centre, from the pin 144 end | See the item. | 61.10 mm | MU16 24, KI 2 | derived |
| D-KEY-PITCH | Key notch centre, from the contacts beside it | 4.30 from pin 77 and 1.65 from pin 78. It is not in the middle of the gap. | 4.30; 1.65 mm | TE sheet 2, HY 77 | sourced |
| D-KEY-GAP | Gap in the row of contacts at the key | Centre of pin 77 to centre of pin 78. | 5.95 mm | MU16 24, HY 77 | sourced |
| D-KEY-W | Key notch width | This width is datum A of the TE drawing. Kingston prints +/-0.10. | 1.50 +/-0.05 mm | SAE 79, HY 77, TE sheet 2 | sourced |
| D-KEY-H | Key notch height | From the lowest edge. Kingston prints 3.80. Micron prints 3.15 to the centre of the round top, so 3.90 in all. | 3.85 +/-0.10 mm | SAE 79, HY 77, TE sheet 2 | sourced |
| D-KEY-TOP | Key notch top | Full round, half of the width. | R0.75 mm | MU16 24, KI 2 | sourced |
| D-KEY-IN | Key notch, lead-in at the mouth | Chamfer, both sides. Samsung: 0.35 at most. Kingston: radius 0.50. | 0.20 +/-0.15 mm | HY 77, SAE 79 | sourced |
| D-STEP | Height step of the lower edge | The two ends of the edge are higher than the middle. | 0.50 mm | MU16 24, KI 2, TE sheet 2 | sourced |
| D-TAPER | Where the edge slopes | From the pin 1 end: 32.68 to 42.03 and 97.28 to 106.63. Straight lines between. | 32.68-42.03; 97.28-106.63 mm | KI 2 | sourced |
| D-NOTCH-Y | Side notches, height | Two on each end. Lower and upper limit of each, from the lowest edge. | 8.00-11.00; 14.60-17.60 mm | TE sheet 2, KI 2 | sourced |
| D-NOTCH-X | Side notches, depth | From the end of the board. | 2.10 mm | TE sheet 2, KI 2, HY 77 | sourced |
| D-NOTCH-R | Side notches, corner radius | Micron prints 0.75. | 0.65 max mm | KI 2, TE sheet 2 | sourced |
| D-CORNER | Lower corners | Kingston draws a chamfer of 0.50. | R0.60 max mm | HY 77, KI 2 | sourced |
| D-TOPCORNER | Upper corners | Micron draws 1.25 x 45 degrees, Samsung a rounded corner, Kingston, SK hynix and TE a square one. Proposal: 1.25 x 45 degrees. | 1.25 x 45 deg mm | MU16 24 | proposed |
| D-HOLE | Holes near the lower corners | Micron, Samsung, SK hynix and Kingston draw one near each lower corner, and the places they print differ. TE's module layout has none. No source says what they are for. Proposal: no holes, as in the TE layout, until MO-309 is read. | 0 holes | TE sheet 2, MU16 24, KI 2, HY 77, SAE 79 | proposed |
| D-KEEP-LOW | Zone without parts, above the contacts | From the lowest edge upward. | 4.00 min mm | TE sheet 2 | sourced |
| D-KEEP-END | Zone without parts, at the two ends | 2.80 up to a height of 17.60, then 2.50. | 2.80; 2.50 min mm | TE sheet 2 | sourced |
| D-COMP | Height of parts, each side | Measured from the face of the board. The limit counts for the maximum height of a part in its data sheet, not for the typical height. The solder under the part is not included in our check. Parts that fit are in spec/parts.csv, and check_spec.py compares their heights with this line. | 1.20 max mm | TE sheet 2, SAE 79 | sourced |
| D-TOTAL | Thickness with parts on both sides | See the item. | 3.90 max mm | MU16 24, HY 77, TE sheet 2 | sourced |
| D-PLATING | Contact plating | No module sheet gives a thickness with a clear unit. Proposal: hard gold of 0.76 um (30 microinch) over nickel. TE offers this gold thickness for the contacts of the socket. | 0.76 min um | TE sheet 1 | proposed |
| D-BEVEL | Bevel of the lower edge | Not found in a public source. It must come from JEDEC MO-309. No value is proposed. | missing | - | proposed |

## SPD chip

| Id | Item | What | Value | Source | Status |
|---|---|---|---|---|---|
| E-SIZE | Memory size | EE1004 class: four blocks of 128 bytes, in two pages of 256. | 512 bytes | MU16 15, ST 6, ON 1 | sourced |
| E-SPEED | Bus clock | At a supply of 2.2 V or more. | 1 max MHz | ST 6, MU16 15 | sourced |
| E-PAGE | Page select | The host changes the page with the commands SPA0 and SPA1. No wiring. | 2 pages | ST 12, ST 18 | sourced |
| E-ADDR | Address pins | A0, A1, A2 go to SA0, SA1, SA2 without a resistor, and to nothing else. To change the write protection, a tool puts 7 to 10 V on SA0, so no other part may be on that line. | 3 pins | MU8 8, RE 29, ST 26 | sourced |
| E-PKG | Package | 8 pads, 2 x 3 mm. The same size at three makers. Compare the land patterns before the footprint is drawn. | 2 x 3 mm | ON 1, ST 1, RE 1 | sourced |
| E-PADS | Net of each pad of U10 | Direct wires: 1 SA0, 2 SA1, 3 SA2, 4 VSS, 5 SDA, 6 SCL, 8 VDDSPD. Three makers print the same order. The exposed pad is VSS (E-EP). Its number 9 is our name for the footprint; the makers print no number. Pad 7: see E-PIN7. | 1-6, 8, 9 pads | ST 6, RE 8, ON 1, MU8 8 | sourced |
| E-PIN7 | Pad 7 of the package | EVENT (TSE2004 class), NC (ST) or write protect (onsemi). onsemi asks to tie it directly to VCC or GND, so it must not float: see E-EVENT and E-PIN7-VSS. | EVENT; NC; WP | RE 8, ST 6, ON 4 | sourced |
| E-TS | Temperature sensor | Samsung and SK hynix fit one on ECC modules and none on modules without ECC. Accepted by the owner: the same. | ECC build only | SAE 10, HY 13, HY 15, Accepted by the owner, 1 January 2027 | proposed |
| E-EVENT | Pad 7 to EVENT_n, option position 1 | An option resistor from pad 7 to the edge. Fitted only if the SPD chip has a temperature sensor. Samsung and SK hynix do this. Accepted by the owner: 0 ohm. | 0 ohm | SAE 10, HY 13, HY 15, Accepted by the owner, 1 January 2027 | proposed |
| E-PIN7-VSS | Pad 7 to VSS, option position 2 | An option resistor from pad 7 to VSS. Fitted only if the SPD chip has no sensor. On the onsemi chip, low means that writing is allowed. Micron ties this pad to VSS on its module. Fit exactly one of the two positions, never both: both would hold EVENT_n low. Accepted by the owner: 0 ohm. | 0 ohm | MU8 8, ON 4, Accepted by the owner, 1 January 2027 | proposed |
| E-EP | Exposed pad under the package | Connect it to VSS. onsemi prints it as VSS, Renesas says that JEDEC suggests ground, and ST allows VSS or open. | VSS | ON 1, RE 8, ST 30 | sourced |
| E-CONTENT | Contents, needed later | Bytes 0-127: chip and timing data. 128-255: data of this kind of module. 256-319: reserved, 00h. 320-383: maker data. 384-511: free for the user. | 0 to 511 byte | MU16 15 | sourced |
| E-ID | Module maker field (Module Manufacturer's ID Code, bytes 320-321) | 00h in both bytes until the project has its own JEDEC ID. Never the ID of another company. The real name stands in the module part number (bytes 329-348). | 00h | SQR 19, AQD 14, I2C lines 2259-2274, Accepted by the owner, 1 January 2027 | proposed |
| E-ID-DRAM | DRAM maker field (DRAM Manufacturer's ID Code, bytes 350-351) | The ID of the real maker of the fitted DRAM chips, and of nobody else. Write it when the chips are chosen, and change it if the chips change. The SQR sheet does the same: it names the maker of the chips here and the maker of the module in bytes 320-321. This replaces the earlier rule, which allowed no ID of another company in any field. | maker of the fitted chips | SQR 19, AQD 14, I2C lines 2262-2264, Decided by the owner, 1 January 2027 | sourced |

## Termination

The form is sourced: the block diagrams show it. Most values are not. "Proposed" means the value here. The owner
accepted the start values on 1 January 2027. The ranges stay, and the simulation chooses the final value inside them.

| Id | Item | What | Value | Source | Status |
|---|---|---|---|---|---|
| T-CA | A0 to A16, BA0, BA1, BG0, BG1, ACT_n | One resistor from each line to VTT, after the last DRAM. The module sheets show the resistor and no value. ISSI gives 33 to 39 ohm for ODT and PAR only; the proposal uses it for all lines. TI allows 30 to 47 ohm and NXP 25 to 47 ohm. Start value, accepted by the owner: 39 ohm. | 33-39 ohm | MU8 8, ISSI 4, TI 10, NXP 9-10, Accepted by the owner, 1 January 2027 | proposed |
| T-PAR | PAR | Same. Micron's diagram leaves PAR out of the list of terminated lines; ISSI's guide asks for the resistor if parity is used. Start value, accepted by the owner: 39 ohm. | 33-39 ohm | ISSI 4, Accepted by the owner, 1 January 2027 | proposed |
| T-CTRL | CS0_n, CKE0, ODT0 | One resistor from each line to VTT, after the last DRAM. The module sheets show the resistor and no value. Same range as T-CA; ISSI gives it for ODT. Start value, accepted by the owner: 39 ohm. | 33-39 ohm | MU8 8, ISSI 4, TI 10, Accepted by the owner, 1 January 2027 | proposed |
| T-CK0 | CK0_t, CK0_c | One resistor from each line to a common point after the last DRAM. The module sheets show this form and no value. Start value, accepted by the owner: 39 ohm in each line. | 33-47 ohm | MU8 8, ISSI 3, NXP 6, 8, Accepted by the owner, 1 January 2027 | proposed |
| T-CK0-C | Capacitor at the common point of T-CK0 | From the common point to VDD. The value is from guides for chips on a board. Start value, accepted by the owner: 0.1 uF. | 0.01-0.1 uF | MU8 8, ISSI 3, NXP 8, Accepted by the owner, 1 January 2027 | proposed |
| T-CK1 | CK1_t, CK1_c | One resistor between the two lines. SK hynix prints 75 ohm on its module without ECC and 120 ohm on its module with ECC. Micron shows the same form without a value. Start value, accepted by the owner: 75 ohm. | 75-120 ohm | HY 13, HY 15, MU8 8, Accepted by the owner, 1 January 2027 | proposed |
| T-DQ | DQ, CB, DQS, DM | One resistor of 5 % in series in every line, between edge and DRAM: 99 with ECC, 88 without. The printed value is 15 ohm. Micron draws the same resistors without a value. | 14.25-15.75 ohm | SAE 10, SAC 10, HY 12-13 | sourced |

## Capacitors

The place is sourced, count and value are proposed. "45/40 x 2.2 uF" means: at least 45 capacitors of 2.2 uF with ECC
and at least 40 without. Every line has one fixed value and no range. The owner gave the values for VDD and VTT and accepted the
others. The reasons are under [Derivations](#derivations). Parts that fit under D-COMP are in `parts.csv`; none of them is ordered.

- These are **start values**. The simulation with the chosen parts decides. If it needs another value, change it by pull request
  **before** the run that has to pass, and not after it.
- They are **nominal** values, as printed on the part. Tolerance, DC voltage, temperature and age take a part of the capacitance away.
  `limits.md` works this out.
- The exact form is under [How a script reads the values](#how-a-script-reads-the-values).

| Id | Item | What | Value | Source | Status |
|---|---|---|---|---|---|
| C-VDD | VDD to VSS, at each DRAM | The module sheets show where it goes, and no count or value. NXP: about five for each chip; ISSI: at least two, values 0.01, 0.1 or 1 uF. Five for each of 9 chips. Without U9: 40. Value given by the owner: 2.2 uF, X5R, 6.3 V, size 0402. This is above the largest value that ISSI names here; the reason is under Derivations. Keep the vias very short. | 45/40 x 2.2 uF | MU8 8, NXP 7, ISSI 1-2, Decided by the owner, 1 January 2027 | proposed |
| C-VDD-BULK | VDD to VSS, bulk | The module sheets show where it goes, and no count or value. ISSI: 4.7 uF as the bulk value. Four along the board. Value given by the owner: 22 uF. Two spare places come on top (P-SPARE-VDD). Keep the vias very short. | 4/4 x 22 uF | MU8 8, ISSI 2, Decided by the owner, 1 January 2027 | proposed |
| C-VPP | VPP to VSS, at each DRAM | The module sheets show where it goes, and no count or value. ISSI: 2 to 3 uF for each chip, in parts of 1 uF. Two for each of 9 chips. Without U9: 16. Value: 1 uF, the part that ISSI names. Accepted by the owner. | 18/16 x 1 uF | MU8 8, ISSI 1, Accepted by the owner, 1 January 2027 | proposed |
| C-VPP-BULK | VPP to VSS, bulk | The module sheets show where it goes, and no count or value. One near the edge pins. ISSI: 4.7 uF as the bulk value. Value: 4.7 uF. Accepted by the owner. | 1/1 x 4.7 uF | MU8 8, ISSI 2, Accepted by the owner, 1 January 2027 | proposed |
| C-VTT | VTT to VDD, at the resistors | The module sheets show where it goes, and no count or value. They go to VDD. ISSI: 0.1 uF for two resistors; TI: 1 uF for two. 13 for 26 resistors. Value given by the owner: 2.2 uF, the same value as in C-VDD. This is above the values of both guides; the reason is under Derivations. Keep the vias very short, as for VDD (ours). | 13/13 x 2.2 uF | MU8 8, SAE 10, ISSI 1, TI 10, Decided by the owner, 1 January 2027 | proposed |
| C-VTT-BULK | VTT to VDD, bulk | The module sheets show where it goes, and no count or value. ISSI and NXP: at least 4.7 uF at each end of the VTT area. One at each end. Value given by the owner: 22 uF. Our reason: with 4.7 uF the largest current, 0.993 A at 250 kHz, gives more than the 20 mV of PWR-14. NXP also asks for 47 to 220 uF at each end. Not followed here; the reason is under Derivations. One spare place comes on top (P-SPARE-VTT). Keep the vias very short, as for VDD (ours). | 2/2 x 22 uF | MU8 8, ISSI 1, NXP 3, Decided by the owner, 1 January 2027 | proposed |
| C-VREFCA | VREFCA to VDD, at each DRAM | The module sheets show where it goes, and no count or value. It goes to VDD. ISSI, TI and NXP: 0.1 uF at each chip. Without U9: 8. Accepted by the owner. | 9/8 x 0.1 uF | MU8 8, SAE 10, ISSI 1, TI 14, NXP 3, Accepted by the owner, 1 January 2027 | proposed |
| C-VDDSPD | VDDSPD to VSS, at the SPD chip | The module sheets show where it goes, and no count or value. ST: 10 to 100 nF, close to the chip. One. Value: 0.1 uF, the upper end. Accepted by the owner. | 1/1 x 0.1 uF | MU8 8, ST 8, Accepted by the owner, 1 January 2027 | proposed |

## Spare places for capacitors

The owner asked for these on 1 January 2027. They are empty on the first modules. The netlist check does not look for them, so a
person must. A program that checks them is a job for wave 2.

| Id | Item | What | Value | Source | Status |
|---|---|---|---|---|---|
| P-SPARE-VDD | VDD to VSS, spare places for 22 uF | Two empty places for more capacitors like C-VDD-BULK. Draw them in the schematic, mark them "do not populate", and give them copper and vias like the fitted ones. Filled only if the simulation or a measurement asks for it. No program checks today that they are there. | 2 places | Decided by the owner, 1 January 2027 | proposed |
| P-SPARE-VTT | VTT to VDD, spare place for 22 uF | One empty place for a third capacitor like C-VTT-BULK. Draw it in the schematic, mark it "do not populate", and give it copper and vias like a fitted one. Filled only if the simulation or a measurement asks for it. No program checks today that it is there. | 1 place | Decided by the owner, 1 January 2027 | proposed |

## Differences between 4, 8 and 16 Gb chips

Result: one wiring fits all three. Wire all of A0 to A16, and tie G9 to VSS.

| Id | Item | What | Value | Source | Status |
|---|---|---|---|---|---|
| N-ROW | Row address, x8 | 4 Gb: A0-A14. 8 Gb: A0-A15. 16 Gb: A0-A16. The balls of A14, A15 and A16 are also WE_n, CAS_n and RAS_n, so every density needs all 17 lines. | 15; 16; 17 lines | M4 2, M8 2, M16 2 | sourced |
| N-TEN | Ball G9 | 4 Gb: NC at ISSI, RFU/TEN at Micron, TEN at Winbond. 8 Gb: TEN/NF at Micron, TEN at Winbond and Nanya, NC at Kingston. 16 Gb: TEN/NF at Micron. A connection to VSS fits all of them. | TEN, TEN/NF, RFU/TEN or NC | IS4 2, M4 19, W4 8, M8 24, W8 8, NA8 5, K8 4, M16 23 | sourced |
| N-DDP | 16 Gb chips with two dies | Some 16 Gb x8 chips are two ranks of 8 Gb in one package, with CS1_n, CKE1 and ODT1 on G8, G2 and F2. They fit the footprint and do not work on this one-rank board. | not allowed | IS16 1-2 | sourced |
| N-VPP | Time between VPP and VDD | VPP may come up to 10 minutes before VDD. Micron prints this for 16 Gb and, in Rev. T, also for 8 Gb. The host controls it. | 10 max min | M8 39, M16 37 | sourced |

## Derivations

**S-RANK1.** MU8 page 8 and SAE page 10 are block diagrams of one-rank modules. They list every line that goes to
the chips. CKE1, CS1_n and ODT1 are not there. MU4 page 4 prints the three pins as "CS1_n, NC" and so on. The owner decided on 2027-01-01 that they keep their names and connect to nothing.

**S-VSS, S-VDD, S-VPP, S-VTT.** Counted in the pin tables of Samsung (SAE 5) and Micron (MU16 5-6). Both give 94, 26, 5 and 2.

**S-NOTERM.** MU8 page 8 and MU4 page 10 draw RESET and ALERT as plain lines between edge and chips, and their list of lines with a
resistor to VTT has neither of them. Both sheets are from Micron. The diagrams of Samsung (SAE 10) and SK hynix (HY 12-15) don't show
the two signals, so there is no second maker. For ALERT_n, NXP puts the pull-up on the host side of a DIMM (NXP 7, item 43).
ISSI and NXP also ask for a pull-up to VDD after the last DRAM, but that is for chips on a board without a DIMM. Micron writes that
ALERT_n must go to VDD if it is not connected as a signal (MU16 8). Here it is connected as a signal.

**S-EVENT-NET, B-DIE.** No sheet gives these as rules. They are decisions of the owner of 2027-01-01, in
`reference/decisions.csv`. For EVENT_n, pad 7 of the SPD chip has two option resistors: E-EVENT to the edge and E-PIN7-VSS to VSS. With
a sensor only the first is fitted, without a sensor only the second. So EVENT_n reaches pad 7 or it is open, and it never reaches
VSS. The rule `edge_only_to` in `rules.json` describes this.

**N-SIM, N-BUILD, N-SIZE.** N-SIM and N-BUILD are decisions of the owner of 1 January 2027. N-SIZE follows from N-BUILD. The simulated chip has an open model, but it gives only
8 x 4 Gb = 32 Gb = 4 GB, and it could not be bought in small numbers on that day. The built chip gives 8 x 8 Gb = 64 Gb = 8 GB.
The owner decided on 8 or 16 GB; chips of 16 Gb would give 16 GB. The ninth chip holds the ECC bits and does not count. Parts, stock and models are in `chips.md`.

**N-AREA (accepted by the owner).** The largest bodies that reach 3200 are 12.0 mm long (Nanya, NA8 5) and 10.0 mm wide (a Micron 16 Gb part, `chips.md`).
Each has a tolerance of 0.1 mm: 12.1 x 10.1 mm.

**P-HOST.** All five supplies come from the edge in the block diagrams, and no regulator is drawn.

**P-VTT.** 0.49 x 1.2 V - 0.020 V = 0.568 V. 0.51 x 1.2 V + 0.020 V = 0.632 V.

**P-VREFCA.** 0.49 x 1.2 V = 0.588 V. 0.51 x 1.2 V = 0.612 V.

**P-VREFCA-AC.** 1 % x 1.2 V = 12 mV.

**P-IDD-72-16.** 1616 mA x 9 / 8 = 1818 mA.

**P-IVTT.** Lines with a resistor to VTT: A0 to A16 (17), BA (2), BG (2), ACT_n, PAR, CS0_n, CKE0, ODT0 = 26.
The highest VTT is 0.51 x 1.26 V + 0.020 V = 0.6626 V. One line draws at most 0.6626 V / 33 ohm = 20.08 mA.
26 x 20.08 mA = 522 mA. This is below the limit of 750 mA (P-IVTT-MAX). The real current is lower, because the driver of the host also has a resistance.

**D-COUNT.** 64.60 / 0.85 + 1 = 77 contacts. 56.10 / 0.85 + 1 = 67 contacts. 77 + 67 = 144 on one side, 288 on two.

**D-KEY-PINS, D-KEY-X, D-KEY-X2.** Look at the front of the board, contacts down. Pin 1 is at the left and pin 144
at the right. Pin 145 is behind pin 1, and pin 288 is behind pin 144 (MU16 page 24). From the pin 1 end:

| Place | Arithmetic | mm |
|---|---|---|
| Centre of pin 1 | | 3.35 |
| Centre of pin 77 | 3.35 + 64.60 | 67.95 |
| **Centre of the key** | 67.95 + 4.30 | **72.25** |
| Centre of pin 78 | 67.95 + 5.95 | 73.90 |
| Centre of pin 144 | 73.90 + 56.10 | 130.00 |
| End of the board | 130.00 + 3.35 | 133.35 |

- From the pin 144 end: 133.35 - 72.25 = **61.10**. From the middle of the board: 72.25 - 66.675 = 5.575, and TE prints 5.575.
- Check from the other side: 73.90 - 1.65 = 72.25.
- The middle of the gap between pins 77 and 78 is at 70.925. **The key is not there.** It is 1.325 closer to pin 78.
- Samsung's pin table (SAE 5) prints the word KEY between the rows 77/221 and 78/222. By counting we get the same:
  on the back, pin 77 has pin 145 + 76 = 221 behind it, and pin 78 has 222. So the key lies between 221 and 222.
- A mirrored key passes all of this arithmetic. Check the view too: on the front, the long group is at the left.

**D-TAPER.** Both slopes start and end halfway between two contacts. Between 35 and 36: 3.35 + 34 x 0.85 + 0.425 =
32.675. Between 46 and 47: 3.35 + 46 x 0.85 - 0.425 = 42.025. Between 105 and 106: 73.90 + 27 x 0.85 + 0.425 = 97.275.
Between 116 and 117: 73.90 + 39 x 0.85 - 0.425 = 106.625. Kingston prints 32.68, 42.03, 97.28 and 106.63.
The edge is 0.50 higher outside the slopes and lowest between them. Contacts 36 to 46 and 106 to 116, and the contacts
behind them (180 to 190 and 250 to 260), stand on a slope, so their lower ends follow it.

**D-PAD-L.** 2.60 - 2.10 = 0.50, which is the step of the edge (D-STEP).

**D-PAD-CU.** Samsung, SK hynix and TE (TE prints the 2.60 and the step of 0.50, not the 2.10) measure from the edge of the board, not from the lower end of the copper. So
the copper is shorter by the strip D-PAD-GAP (0.20 to 0.35). Middle: 2.60 - 0.35 = 2.25 and 2.60 - 0.20 = 2.40. Ends: 2.10 - 0.35 = 1.75 and
2.10 - 0.20 = 1.90. The tolerances are not added. The 0.20 is a
drawn value of TE and not a minimum, so 2.40 and 1.90 are no upper limits.

**D-NOTCH-Y.** Micron prints the centres 9.5 and 16.1 and a width of 3.0: 8.0 to 11.0 and 14.6 to 17.6. SK hynix
prints 14.10 and 17.10 for the upper notch, measured from the raised corner: plus 0.50 this is 14.60 and 17.60.

**D-TOTAL.** 1.50 + 2 x 1.20 = 3.90.

**B-ZQ.** 240 ohm with 1 % (MU8 8, SAE 10): 240 x 0.99 = 237.6 ohm and 240 x 1.01 = 242.4 ohm.

**B-TEN (proposed limit).** TEN must stay below 20 % of VDD, so 0.24 V (M8 27). Its largest leakage is 10 uA (M8 257). Through 1 kohm
this is 10 uA x 1000 ohm = 10 mV, far below 240 mV. A direct wire gives 0 V and needs no part, which is our reason. The owner accepted
it. The 1 kohm is only the limit of the check.

**T-CK0 (proposed range).** The resistors should match the impedance of the line (NXP 8). The guides give 70 ohm
(ISSI 3) to 95 ohm (NXP 6: clock pair 75 to 95 ohm) for the pair. Half of it is 35 to 47.5 ohm for each line. 33 is the next standard value below.
The start value is 39 ohm in each line, with 0.1 uF to VDD. The owner accepted both.

**T-DQ.** With ECC: 72 data lines + 18 strobe lines + 9 mask lines = 99. Without: 64 + 16 + 8 = 88.
The resistor is 15 ohm with 5 % (SAE 10, SAC 10): 15 x 0.95 = 14.25 ohm and 15 x 1.05 = 15.75 ohm. The netlist check reads
the value written in the schematic. It can't see the tolerance of the part, so the parts list must ask for 5 % or better.

**T-CK1 (proposed range).** The two values that SK hynix prints, 75 and 120 ohm, are the ends. The start value is 75 ohm, accepted by the
owner. It is the one SK hynix prints on the module without ECC (HY 13).

**T-CA, T-PAR, T-CTRL (proposed range).** The start value is 39 ohm, accepted by the owner. 33 to 39 ohm is narrow on purpose. The guides allow more: TI 30 to 47 ohm, NXP
25 to 47 ohm. The check rejects a value outside 33 to 39 ohm, for example 47 ohm. If the simulation needs such a value,
first widen the range here, in `requirements.csv` and in `rules.json`, with the reason, by pull request. Do this **before**
the run that has to pass, and not after it. A new value needs no new copper if the resistor keeps its size.

**C-VDD, C-VPP, C-VREFCA (proposed counts).** These capacitors stand at each DRAM, so the board without U9 needs fewer:

| Id | For each DRAM | With ECC, 9 DRAMs (`min_count`) | Without ECC, 8 DRAMs (`min_count_no_ecc`) |
|---|---|---|---|
| C-VDD | 5 | 5 x 9 = 45 | 5 x 8 = 40 |
| C-VPP | 2 | 2 x 9 = 18 | 2 x 8 = 16 |
| C-VREFCA | 1 | 1 x 9 = 9 | 1 x 8 = 8 |

**How the capacitor values were checked.** A capacitor C has the impedance 1 / (2 x pi x f x C). At 250 kHz this is
0.637 / C ohm, with C in uF. 250 kHz is the lower end of the limits PDN-02 and PDN-04 in `limits.csv`. Three things are left out: the
resistance and inductance of the parts and the board, the tolerance and DC bias of the capacitors, and the main board's supply.
At nominal values there is enough capacitance at 250 kHz. The sums here show nothing for the range up to 50 MHz, where the vias and the
resistance of the parts decide. `limits.md` works out the losses and the peak between the two values.

| Supply | Nominal capacitance | Impedance at 250 kHz | Compare with |
|---|---|---|---|
| VDD, with ECC | 45 x 2.2 + 4 x 22 = 187 uF | 3.4 mohm | PDN-02 |
| VDD, without ECC | 40 x 2.2 + 4 x 22 = 176 uF | 3.6 mohm | PDN-02 |
| VPP, with ECC | 18 x 1 + 1 x 4.7 = 22.7 uF | 28 mohm | 144 mohm (PDN-04), which needs 4.4 uF |
| VPP, without ECC | 16 x 1 + 1 x 4.7 = 20.7 uF | 31 mohm | the same |
| VTT | 13 x 2.2 + 2 x 22 = 72.6 uF | 8.8 mohm | 20.1 mohm, see below |

**The owner's hard case.** Only 0.33 of each 2.2 uF and 0.40 of each 22 uF are left. Then there is **not** enough capacitance at 250 kHz:

| Supply | Left | Impedance at 250 kHz | Limit | With the spare places filled |
|---|---|---|---|---|
| VDD, with ECC | 67.9 uF | 9.4 mohm | 8.8 mohm (PDN-02, DDR4-3200) | 7.4 mohm |
| VDD, without ECC | 64.2 uF | 9.9 mohm | the same | 7.8 mohm |
| VTT | 27.0 uF | 23.5 mohm | 20.1 mohm | 17.8 mohm |

`limits.md` gives up to 0.2 mohm less, because it includes the inductance.

So the spare places have a use. The simulation with the chosen parts decides if they are filled.

**C-VDD, C-VDD-BULK, P-SPARE-VDD (values from the owner).** ISSI names 0.01, 0.1 and 1 uF for the small capacitors. **2.2 uF is above the
largest of them**, and none of the
guides cited in this line names it. The owner chose it on 1 January 2027, after an earlier version of the check in `limits.md` had shown that 45 x 1 uF and
4 x 22 uF miss PDN-02 at DDR4-3200 with all losses at their worst. The owner gave no reason. This is our reading. 22 uF is also more than ISSI's 4.7 uF for the bulk.
The vias must be very short, because their inductance decides the impedance at the peak and above it.

**C-VPP, C-VPP-BULK (accepted by the owner).** ISSI asks for 2 to 3 uF for each chip in parts of 1 uF: two of 1 uF give 2 uF. The bulk
value of ISSI is 4.7 uF. The nominal sum is about five times what PDN-04 needs at 250 kHz, so we start with nothing larger.

**C-VTT, C-VTT-BULK, P-SPARE-VTT (values from the owner).** 26 resistors, one capacitor for two of them: 13. The 26 lines are the same in both
builds. ISSI gives 0.1 uF for two resistors and TI gives 1 uF, so 2.2 uF is above both. The owner chose it because 13 x 1 uF and
2 x 22 uF at their worst give 22.1 mohm, and 20.1 mohm is the limit. It is the same value as in C-VDD, so one part can serve both. Keep the vias very short, as for VDD (ours).

**The VTT sum.** PWR-14 allows 20 mV. The largest change of current is when all 26 lines go from 0 V to VDD at once. One line then changes its
current by at most 1.26 V / 33 ohm = 38.2 mA, and 26 lines by 0.993 A. This is about twice P-IVTT, which counts one direction only. If this
current is a sine at 250 kHz, the impedance must stay below 20 mV / 0.993 A = 20.1 mohm. This needs 32 uF.

| Values, nominal | Sum | Impedance | 0.993 A at 250 kHz gives |
|---|---|---|---|
| 13 x 0.1 + 2 x 4.7 (low end of the first version) | 10.7 uF | 59 mohm | 59 mV, too much |
| 13 x 1 + 2 x 22 (second version) | 57 uF | 11 mohm | 11 mV |
| **13 x 2.2 + 2 x 22** | 72.6 uF | 8.8 mohm | 8.7 mV |

Only the **current** of 0.993 A is an upper bound, because it leaves out the resistance of the host's driver. The voltages are no upper
bounds. They hold for a sine at 250 kHz with ideal capacitors. If the current changes and stays, the capacitors alone hold VTT inside
20 mV for 72.6 uF x 20 mV / 0.993 A = 1.46 us. After that the host's VTT supply must carry the current. This sum does not show that it
does. The simulation must show it, with a model of that supply.

**C-VREFCA (accepted by the owner).** ISSI, TI and NXP all give 0.1 uF at each chip.

**C-VDDSPD (accepted by the owner).** ST gives 10 to 100 nF. We take the upper end, 0.1 uF, the same part as in C-VREFCA and T-CK0-C.
No limit in `limits.csv` asks for more.

**C-VTT-BULK, and NXP's larger capacitor.** NXP asks for two things at each end of the VTT area: at least 4.7 uF (item 8) and a bulk capacitor of 47 to
220 uF (item 9). Our 22 uF meets item 8 and not item 9. NXP's guide is for a board that makes VTT itself: item 10 puts the regulator close to
this area. On a UDIMM the host makes VTT (P-HOST), so we expect the large capacitor there. No module sheet confirms this. The
simulation must show that VTT stays inside PWR-14 in `limits.csv` without it. If it does not, change the value by pull request first.

The other counts (C-VDD-BULK, C-VPP-BULK, C-VTT-BULK, C-VDDSPD) are for the whole module and also stay the same.

## Where the sources differ

| Id | Difference | What we took |
|---|---|---|
| S-12V | Samsung prints "1.2V,NC" on pins 1 and 145 and says in its text that UDIMMs don't use 12 V. Micron and SK hynix print NC. | "12V, NC", open (owner, 2027-01-01) |
| T-CK1 | SK hynix: 75 ohm without ECC, 120 ohm with ECC. | start value 75 ohm for both builds, accepted by the owner. The range 75 to 120 stays. |
| T-PAR | Micron leaves PAR out of the list of terminated lines in three sheets. | resistor fitted, start value 39 ohm, accepted by the owner |
| E-EVENT, E-PIN7-VSS | Micron's modules without a sensor tie the EVENT pad of the SPD chip to VSS (MU8 8). Samsung and SK hynix use an option resistor to the edge. | both positions, one fitted, 0 ohm (accepted by the owner) |
| P-VDDSPD | 2.25 to 3.6 V (SK hynix), 2.2 to 3.6 V (Kingston) | 2.25 to 3.6 V, the narrower one |
| D-KEY-H | 3.85 (Samsung, SK hynix, TE), 3.80 (Kingston), 3.90 (Micron, MU16 24: 3.15 + 0.75). All are inside 3.85 +/-0.10. | 3.85 |
| D-KEY-W | Tolerance 0.05 (Samsung, SK hynix, TE), 0.10 (Kingston) | 0.05 |
| D-KEY-PITCH | Samsung's Detail A (SAE 79) marks 4.30 on the left of the key and points to the back view. On the back, pin 78 is there, not pin 77. TE, SK hynix, Micron and Kingston all agree with 4.30 from pin 77. We read the detail as drawn from the front. | 4.30 from pin 77 |
| D-KEY-IN | Chamfer 0.35 at most (Samsung), 0.20 +/-0.15 (SK hynix), radius 0.50 (Kingston) | 0.20 +/-0.15, which also meets Samsung |
| D-LEN | Tolerance 0.13 (Micron, SK hynix), 0.12 (Kingston), 0.15 (Samsung, TE) | 0.13 |
| D-PAD-GAP | 0.20 (TE, a drawn value), 0.25 in Detail B,E and at most 0.35 in Detail A (Samsung), at most 0.35 (SK hynix) | 0.20 to 0.35 |
| D-NOTCH-X | SK hynix prints 129.55 between the notches. 133.35 - 2 x 2.10 is 129.15, and Kingston's drawing also gives 129.15. We read 129.55 as a misprint. | 2.10 |
| D-NOTCH-R | 0.75 (Micron), 0.65 (Kingston, TE) | 0.65 |
| D-CORNER | Radius 0.60 at most (SK hynix), chamfer 0.50 (Kingston) | radius |
| D-HOLE | Micron: 2.50 wide, 2.20 from the end, 4.8 from the bottom. Kingston: 1.75 and 2.25. SK hynix: 2.70 above the corner. Samsung draws them without a dimension. TE: none. | none (proposed) |
| C-VDD | ISSI prints 25 uF for each DRAM. For nine chips that is 225 uF on one module. It may be a misprint for 2.5 uF. | not used |

## Not found in a public source

| What | Where it should be | Lines that wait for it |
|---|---|---|
| Values of the resistors to VTT and on CK0 for a UDIMM | JEDEC reference design of the raw card ("wiring diagram" and "net structure" in the sheets) | T-CA, T-PAR, T-CTRL, T-CK0, T-CK0-C |
| Which CK1 resistor fits a board with and without ECC | the same | T-CK1 |
| Count and values of the capacitors on a UDIMM | the same | all C- lines |
| How TEN is connected on a module | the same | B-TEN |
| Bevel of the lower edge | JEDEC MO-309, login needed | D-BEVEL |
| Gold thickness of the contacts, with a clear unit | JEDEC MO-309 or the DIMM standard | D-PLATING |
| Holes, upper corners: free or required | JEDEC MO-309 | D-HOLE, D-TOPCORNER |
| Use of SAVE_n on a UDIMM | no UDIMM sheet says it in clear words | S-SAVE (open, decided by the owner) |
| VDDSPD current of a module | not given in the module sheets opened | - |
| VDD current of nine 16 Gb chips | no sheet of such a UDIMM was opened | P-IDD-72-16 |
| What a maker without a JEDEC ID may write into the SPD | JEDEC SPD standard, login needed | E-ID (00h, accepted by the owner) |

MU4 page 10 also shows a small capacitor between CK0_t and CK0_c near the edge, without a value. MU8 page 8, the
sheet closest to this module, does not show it. It is not in the list. The simulation should say if it helps.

## Open point for wave 2: resistor arrays

Wave 2 draws the schematic. It must first choose between single resistors and resistor arrays (several resistors in one
part). The board needs 99 resistors for T-DQ and 26 to VTT, so arrays would save space.

- None of the block diagrams says which of the two the makers use.
- The netlist check of 1 January 2027 follows only single parts with two pins and a reference like R1. With an array it would
  not find the resistor, and the run would be red.
- So: use single resistors, or teach the check about arrays, with a test, before the schematic uses them.

## Sources

All opened on 1 January 2027. The hash is the SHA-256 of the file that was read.

| Key | Document | Revision | Where | SHA-256 |
|---|---|---|---|---|
| MU8 | Micron atf8c2gx64az (UDIMM, 1 rank, 8 x8 chips) | Rev. G 08/2021 | https://mouser.com/datasheet/2/638/96D4_16G3200NN_M_datasheet20211215172654-3371725.pdf | `3f0729721de4965e405a26bc946b185d313bff3d238e42f0061d67cca2974ba7` |
| MU16 | Micron atf16c2gx64az (UDIMM, 2 ranks, x8 chips) | Rev. F 10/18 | https://advdownload.advantech.com/productfile/PIS/96D4-16G3200NN-MI/Product%20-%20Datasheet/96D4-16G3200NN-MI_datasheet20190507193026.pdf | `f4ae0296b152210afc2d49bc7034cf9b6f7fe465e93a05cd8366f613bb974bab` |
| MU4 | Micron atf4c512x64az (UDIMM, 1 rank, x16 chips) | Rev. D 10/18 | https://advdownload.advantech.com/productfile/PIS/96D4-4G3200NN-MI/Product%20-%20Datasheet/96D4-4G3200NN-MI_datasheet20190507191713.pdf | `55f8a060269f6ab1c1f31963f5d6d7a49c906aedb77e1b43b50b2647dcfe3952` |
| SAE | Samsung ECC Unbuffered DIMM, 8Gb B-die (M391A) | Rev. 1.1 Apr. 2018 | https://web.archive.org/web/20240703153311id_/https://download.semiconductor.samsung.com/resources/data-sheet/ECC_DDR4_8Gb_B_die_Unbuffered_DIMM_Rev1.1_Apr.18.pdf | `f1e0128acdb19d9c798a1bfed6494235318dbdd6288aebc1ba229aa231f7af9f` |
| SAC | Samsung Unbuffered DIMM, 8Gb C-die | Rev. 1.4 Apr. 2018 | Archived copy (web.archive.org) of https://download.semiconductor.samsung.com/resources/data-sheet/DDR4_8Gb_C_die_Unbuffered_DIMM_Rev1.4_Apr.18.pdf | `39c2e02fc93b20331146faae984fb41510d4f44272256673375c4c2ef7655dbb` |
| HY | SK hynix DDR4 UDIMM, 8Gb D-die | Rev. 1.3 Jan. 2020 | https://assets.sourcengine.com/datasheets/7e3f2db7-98b9-53cd-99d0-e35bb3c9f247.pdf | `88af916b4e844725c122d7677497c54f5b74630e376fc00b209ff76c99a20338` |
| KI | Kingston VALUERAM1615C (KVR32N22S8/8) | 08/10/20 | https://www.kingston.com/dataSheets/KVR32N22S8_8.pdf | `b2a2357e5f8d805aa5a2113fbdf9f0d28b97e6a23238b05b57990a988b8345b1` |
| TE | TE Connectivity customer drawing C-2199154 | Rev. C8 12APR2019 | https://mouser.com/datasheet/2/418/6/ENG_CD_2199154_C8-903179.pdf | `6674e4f3bb5174c38e39cc67fcb4fb506a31ab4aeae209961d40639ed55481f0` |
| NXP | NXP AN5097 | Rev. 1 07/2016 | https://community.nxp.com/pwmxy87654/attachments/pwmxy87654/imx-processors/188384/1/AN5097.pdf | `c7d4f929e3fe46e6295fcf2fee90fa2f874de6a5ed50e2d19f8aada4ec06528c` |
| TI | Texas Instruments SPRAD06C | March 2025 | https://www.ti.com/lit/pdf/sprad06 | `cfb8615c463d79ce2b8b2d7d011b502c8a1f08b4e5d2d1294ae97c62249d7e72` |
| ISSI | ISSI AN43QR001 | Rev. C 08/23/2023 | https://issi.com.cn/WW/pdf/appnotes/dram/AN43QR001.AN.pdf | `3634e35d979552101419d4ccce57536c18b772ed089fdbd17cb56585ae1c85d1` |
| WBG | Winbond DDR4 Layout Guide | Rev. 1.0 | https://www.winbond.com/resource-files/Winbond%20DDR4%20Layout%20Guide%20ver%201_0.pdf | `4bf4b12d4522e4028eb390d9ff55ce1774fc884457cbbad6973bcdca05a59263` |
| M4 | Micron 4Gb DDR4 SDRAM | Rev. E 11/15 | https://mm.digikey.com/Volume0/opasdata/d220001/medias/docus/2583/MT40A1G4,%20512M8,%20256M16.pdf | `9918a87523afaf5e4f95b875e31f85d57de8d4d1dd25040eea34135967c7358c` |
| M8 | Micron 8Gb DDR4 SDRAM | Rev. T 09/2021 | https://www.farnell.com/datasheets/3576979.pdf | `c26fd0dc062e5803245af715eaf1fe8467a59e5a21bb9da888eb90f3492dcad2` |
| K8 | Kingston 8G bits DDR4 SDRAM (D1028AN9CPG) | 4809540F-01F | https://mm.digikey.com/Volume0/opasdata/d220001/medias/docus/5411/8G%20Bits%20DDR4%20SDRAM.pdf | `f611a1235452396f03fd528e510875f4ca406bf8502086886e0f8a32f6e3121a` |
| M16 | Micron 16Gb DDR4 SDRAM | Rev. H 8/2021 | https://mm.digikey.com/Volume0/opasdata/d220001/medias/docus/8827/16gb-ddr4-sdram.pdf | `e47c5421e1a8417e2d19dd5f3dd38143aff08a99531354f25cbc6d82a5e1a4dc` |
| IS4 | ISSI IS43/46QR85120B (4Gb) | Rev. F 05/24/2024 | https://www.issi.com/WW/pdf/43-46QR85120B-16256B.pdf | `0606a9501dc13de5934856c9d7fbe0310f6a4edacf26b9cf416f4a5bfc2ca727` |
| IS16 | ISSI IS43/46QR8K02S2A (16Gb, 2 ranks) | Rev. C 03/24/2026 | https://www.issi.com/WW/pdf/43-46QR8K02S2A.pdf | `906c72963e7e33be0e5bdcc012c8e72f3d2fc8f604e3a54b051725f4b5a62a70` |
| W4 | Winbond W664GG8RB (4Gb) | A03 Aug. 27, 2025 | https://www.winbond.com/resource-files/W664GG8RB_A03.pdf | `ffee5cc7ecca0ba5fd0c0240ee90c004d33c6229f7acf50b9683774d86fad687` |
| W8 | Winbond W668GG8TB (8Gb) | A01 Mar. 20, 2026 | https://www.winbond.com/resource-files/W668GG8TB_A01.pdf | `3f29f971ae52821b60a3e4daadd31391b7e4ec79b6b1c4073e5478a584e015e1` |
| ST | ST M34E04B (DocID028428) | Rev. 1 Oct. 2015 | https://www.st.com/resource/en/datasheet/m34e04b.pdf | `a488a034c61beb4c3a49baa06232407f9e70c85fbda689235eb5c3c2befdefbe` |
| ON | onsemi N34C04 | Rev. 3 Sept. 2024 | https://www.onsemi.com/pdf/datasheet/n34c04-d.pdf | `d36a790d252d1f923bc0891d7ee0b4f01f60065374b20ce08d1ad9aad6d23c9c` |
| RE | Renesas TSE2004GB2B0 | May 9, 2018 | https://www.renesas.com/en/document/dst/tse2004gb2b0-datasheet | `55473a34dc7acfd057194e470b1eefca60a4f93421cee4041a5f0af1dec606d7` |
| DEC | The owner's decisions on the pin and ball tables | 2027-01-01 | [`reference/decisions.csv`](../reference/decisions.csv) | in this repository |
| NA8 | Nanya 8Gb DDR4 C-Die component data sheet | Version 2.8 03/2025 | https://uttc.com.tw/wp-content/uploads/2025/12/8Gb_DDR4_C_Die_component_Datasheet.pdf | `c1058fda641b4d55391c61679ca970a318a8605c78a8f6881794b26ba3a1f297` |
| SQR | Advantech SQRAM SQR-UD4N16G3K2SNCB (UDIMM) | Rev. 1.0 Sept. 2020 | https://mouser.com/datasheet/2/638/SQR_UD4N16G3K2SNCB_33-3106020.pdf | `797567de17fec3ffb9b92db275be78ec7687b15d7a3525ed0a96a9b1d5f394d5` |
| AQD | Advantech AQD-D4U4GN32-SP1 (UDIMM) | Rev. 1.0 2021-09-29 | https://advdownload.advantech.com/productfile/PIS/AQD-D4U4GN32-SP1/file/AQD-D4U4GN32-SP1_datasheet20211108140445.pdf | `79a4e1db75f69aa3f2ee51d2a8019831e1730a4d163375891e7760c6798070ef` |
| I2C | i2c-tools, eeprom/decode-dimms, function decode_ddr4_mfg_data | commit dcc0e697, 2026-05-29 | https://git.kernel.org/pub/scm/utils/i2c-tools/i2c-tools.git/tree/eeprom/decode-dimms?id=dcc0e697f75014ed44913ff43b44a8a49cbfef94 | `49b101d9c901679ace7955ffd60d6e969f47c3bc9553430d0ee27ff10a2abdff` |

Notes on the sources:

- **SAE** and **SAC**: the maker's address answered "not found" on 1 January 2027, so the archived copy was read.
- **SAE**: from printed page 13 on, the PDF page is one lower than the printed page.
- **"Accepted by the owner"** and **"Decided by the owner"** in a source column are no documents. The answers are listed in
  [the record of this change](../docs/implementations/2027-01-01-v2-spec.md).
- **NA8** is a copy at a distributor. It is stamped "NTC Proprietary" and not confidential.
- **SQR** and **AQD** are both sold by Advantech, so together they count as one source for the SPD bytes. **I2C** is the second one: free
  software from other authors, which decodes the same bytes as module maker, part number and DRAM maker. It names JEDEC's standards as
  its reference, so the root of both is the same.
- **The list of maker IDs** is not copied here. JEDEC publishes it as JEP106 at www.jedec.org. That site refused our tool, so the
  list was not read there. OpenOCD's file
  [`jep106.inc`](https://github.com/openocd-org/openocd/blob/d3e5f5787bea40f5f13c869647deb44b4c051ae0/src/helper/jep106.inc)
  names the same place in its header.
- The guides (NXP, TI, ISSI, WBG) are for chips on a board with a controller, and not for modules. That is why their values
  are only proposals here.
- AMD's guide UG863 (web page, v1.12) gives 39 ohm for the resistors to VTT and no ALERT_n resistor for DIMMs. It was read
  through a tool that shortens pages, so no line rests on it.
