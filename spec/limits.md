<!-- SPDX-License-Identifier: CC-BY-SA-4.0 -->
# Pass limits

These numbers decide later whether the version 2 module passes. They were written on 1 January 2027, before any simulation or measurement. Nothing has been simulated, built or measured yet.

**A limit changes only through a pull request that is merged before the run it judges.** A failed run is published too.

The same rows are in [limits.csv](limits.csv): 244 rows, of which 159 are sourced, 2 derived and 83 proposed.

| Status | Meaning |
|---|---|
| sourced | The page we opened gives this number for this quantity and this speed. |
| derived | Calculated from sourced numbers. The arithmetic is below. |
| proposed | No public source gives it for a module. The owner accepted all of them on 1 January 2027. Accepted means decided, not proven. |

Short names of the sources: **M8** Micron 8Gb chip, **I8** ISSI 8Gb chip, **N8** Nanya 8Gb chip, **MU** Micron 4GB UDIMM, **HU** SK hynix UDIMM. The full list is at the end. Where one value is given for both speeds, it is the same for both.

## How a limit is applied

- **Every chip.** A limit must hold at each of U1 to U9. An average, or the best and worst chip only, is not a result.
- **Every corner.** The worst run counts, with and without U9: the 18 runs of SET-03 and the 36 runs of SET-11, 54 for each speed and build.
- **At the ball.** Micron's notes place the DQ offsets at the chip balls (M8 p. 266). So we judge there, with the package and die model connected. The waveform at the die is published as well.
- **The mask.** The sheet prints VdIVW and TdIVW as the largest mask. For the board they are the smallest opening: the signal must stay outside. The mask is centred on one trained VREFDQ per chip, not one per pin.
- **Simulation input.** Rows marked this way describe the DRAM or the host. They go into the run. They do not judge the board.

| Id | Quantity | 2400 | 3200 | Unit | Condition | Source | Status |
|---|---|---|---|---|---|---|---|
| SET-01 | Modules in the simulated channel | 1 | 1 | modules | this module alone on the channel | Accepted by the owner, 1 January 2027 | proposed |
| SET-02 | Main-board trace, controller to socket | 200 to 700 | 200 to 700 | ps | run both ends of the range; socket model included; every signal group; our judgement, no source | Accepted by the owner, 1 January 2027 | proposed |
| SET-03 | Corner runs per speed and build | ≥ 18 | ≥ 18 | runs | chip model of the simulated chip (Winbond W664GG8RB-06) slow/typical/fast (1.14/1.20/1.26 V; 85/25/0 degC case) times board impedance -10/0/+10 % times both traces of SET-02 | Accepted by the owner, 1 January 2027 | proposed |
| SET-04 | Builds that must pass | 2 | 2 | builds | with and without U9: the fly-by load differs | Accepted by the owner, 1 January 2027 | proposed |
| SET-05 | Driver and termination settings | 1 | 1 | sets | one set per speed for all chips; from the DRAM's own menu; published before the judged run | Accepted by the owner, 1 January 2027 | proposed |
| SET-06 | DQ pattern length | ≥ 1000000 | ≥ 1000000 | UI | pseudo-random; all other DQ and DM of the byte and the nearest lane of the next byte switch too | Accepted by the owner, 1 January 2027 | proposed |
| SET-07 | Bit error rate of the judged eye | ≤ 1e-16 | ≤ 1e-16 | ratio | extrapolated with the dual-Dirac method; the mask's own rate | Accepted by the owner, 1 January 2027 | proposed |
| SET-08-2400, SET-08-3200 | Transmit uncertainty DQ to DQS added to every eye | ≤ 0.1 | ≤ 0.1 | UI | peak to peak at the rate of SET-07; our judgement, no source | Accepted by the owner, 1 January 2027 | proposed |
| SET-09-2400, SET-09-3200 | Command rate used for the verdict | 1 | 1 | tCK | 2N is run and reported as well | Accepted by the owner, 1 January 2027 | proposed |
| SET-10 | Command/address pattern length | ≥ 1000000 | ≥ 1000000 | tCK | pseudo-random on every line, a new value each tCK; the lines on both sides switch too | Accepted by the owner, 1 January 2027 | proposed |
| SET-11 | Extra corner runs per speed and build, with the build chip's load | ≥ 36 | ≥ 36 | runs | the 18 runs of SET-03 with the pad and package load of the build chip at the low end, and again at the high end; the same replaced value in all three model corners; they count for the verdict like SET-03 | Accepted by the owner, 1 January 2027 | proposed |

### The simulated chip is not the built chip

Decided by the owner on 1 January 2027. **Simulated:** Winbond W664GG8RB-06 (4 Gb), because its model is open to everybody. **Built:** Nanya NT5AD1024M8C3-JR (8 Gb) as the first choice, Alliance AS4C1G8D4D-62BCN (8 Gb) as the fallback, if there is a data sheet we may cite. Every report names both chips.

All corners are run again with the load of the build chip (SET-11), once at the low end and once at the high end. The load is the pad of the die plus the package. These are Nanya's limits:

| Id | Quantity | 2400 | 3200 | Unit | Condition | Source | Status |
|---|---|---|---|---|---|---|---|
| BLD-01-2400, BLD-01-3200 | DQ, DQS, DM capacitance (CIO) | 0.55 to 1.15 | 0.55 to 1 | pF | Nanya NT5AD1024M8C3-JR; pad of the die, package not counted; simulation input for SET-11 | N8 p. 268 | sourced |
| BLD-02-2400, BLD-02-3200 | CK capacitance (CCK) | 0.2 to 0.7 | 0.2 to 0.7 | pF | Nanya NT5AD1024M8C3-JR; pad of the die, package not counted; simulation input for SET-11; 3200: use at most 0.65 with BLD-03 at 0.55, because of BLD-05 | N8 p. 268 | sourced |
| BLD-03-2400, BLD-03-3200 | Command, address, control capacitance (CI) | 0.2 to 0.7 | 0.2 to 0.55 | pF | Nanya NT5AD1024M8C3-JR; pad of the die, package not counted; simulation input for SET-11 | N8 p. 268 | sourced |
| BLD-04-2400, BLD-04-3200 | DQ or DM minus the mean of DQS_t and DQS_c (CDIO) | ±0.1 | ±0.1 | pF | Nanya NT5AD1024M8C3-JR; pad of the die, package not counted; simulation input for SET-11 | N8 p. 268 | sourced |
| BLD-05-2400, BLD-05-3200 | Command, address or control minus the mean of CK_t and CK_c (CDI) | ±0.1 | ±0.1 | pF | Nanya NT5AD1024M8C3-JR; pad of the die, package not counted; simulation input for SET-11 | N8 p. 268 | sourced |
| BLD-06-2400, BLD-06-3200 | Package impedance, data (DQ, DQS, DM) | 45 to 85 | 48 to 85 | ohm | Nanya NT5AD1024M8C3-JR; x8 package only; simulation input for SET-11 | N8 p. 269 | sourced |
| BLD-07-2400, BLD-07-3200 | Package delay, data (DQ, DQS, DM) | 14 to 42 | 14 to 40 | ps | Nanya NT5AD1024M8C3-JR; x8 package only; simulation input for SET-11 | N8 p. 269 | sourced |
| BLD-08-2400, BLD-08-3200 | Package inductance, data (DQ, DQS, DM) | ≤ 3.3 | ≤ 3.3 | nH | Nanya NT5AD1024M8C3-JR; x8 package only; simulation input for SET-11 | N8 p. 269 | sourced |
| BLD-09-2400, BLD-09-3200 | Package capacitance, data (DQ, DQS, DM) | ≤ 0.78 | ≤ 0.78 | pF | Nanya NT5AD1024M8C3-JR; x8 package only; simulation input for SET-11 | N8 p. 269 | sourced |
| BLD-10-2400, BLD-10-3200 | Package impedance, address and command | 50 to 90 | 50 to 90 | ohm | Nanya NT5AD1024M8C3-JR; x8 package only; simulation input for SET-11 | N8 p. 269 | sourced |
| BLD-11-2400, BLD-11-3200 | Package delay, address and command | 14 to 45 | 14 to 40 | ps | Nanya NT5AD1024M8C3-JR; x8 package only; simulation input for SET-11 | N8 p. 269 | sourced |
| BLD-12-2400, BLD-12-3200 | Package inductance, address and command | ≤ 3.6 | ≤ 3.6 | nH | Nanya NT5AD1024M8C3-JR; x8 package only; simulation input for SET-11 | N8 p. 269 | sourced |
| BLD-13-2400, BLD-13-3200 | Package capacitance, address and command | ≤ 0.74 | ≤ 0.74 | pF | Nanya NT5AD1024M8C3-JR; x8 package only; simulation input for SET-11 | N8 p. 269 | sourced |
| BLD-14-2400, BLD-14-3200 | Package impedance, control | 50 to 90 | 50 to 90 | ohm | Nanya NT5AD1024M8C3-JR; x8 package only; simulation input for SET-11 | N8 p. 269 | sourced |
| BLD-15-2400, BLD-15-3200 | Package delay, control | 14 to 42 | 14 to 40 | ps | Nanya NT5AD1024M8C3-JR; x8 package only; simulation input for SET-11 | N8 p. 269 | sourced |
| BLD-16-2400, BLD-16-3200 | Package inductance, control | ≤ 3.4 | ≤ 3.4 | nH | Nanya NT5AD1024M8C3-JR; x8 package only; simulation input for SET-11 | N8 p. 269 | sourced |
| BLD-17-2400, BLD-17-3200 | Package capacitance, control | ≤ 0.7 | ≤ 0.7 | pF | Nanya NT5AD1024M8C3-JR; x8 package only; simulation input for SET-11 | N8 p. 269 | sourced |
| BLD-18-2400, BLD-18-3200 | Package impedance, CK | 50 to 90 | 50 to 90 | ohm | Nanya NT5AD1024M8C3-JR; x8 package only; simulation input for SET-11 | N8 p. 269 | sourced |
| BLD-19-2400, BLD-19-3200 | Package delay, CK | 14 to 42 | 14 to 42 | ps | Nanya NT5AD1024M8C3-JR; x8 package only; simulation input for SET-11 | N8 p. 269 | sourced |
| BLD-20-2400, BLD-20-3200 | Package inductance, CK | ≤ 3.4 | ≤ 3.4 | nH | Nanya NT5AD1024M8C3-JR; x8 package only; simulation input for SET-11 | N8 p. 269 | sourced |
| BLD-21-2400, BLD-21-3200 | Package capacitance, CK | ≤ 0.7 | ≤ 0.7 | pF | Nanya NT5AD1024M8C3-JR; x8 package only; simulation input for SET-11 | N8 p. 269 | sourced |

**What is put into the model.** In the Winbond model these values replace `C_comp` of the die and the L and C of every pin in the `[Pin]` table. The pin values count before the `[Package]` values, so a change of `[Package]` alone would do nothing. Die and package go to the same end together. The same replaced value goes into all three corners of the model (slow, typical, fast). The pin resistance stays as in the Winbond file.

| | Winbond model: die; package of the pins | Low run: die; package | High run at 2400 | High run at 3200 |
|---|---|---|---|---|
| DQ, DQS, DM | 0.795 / 0.829 / 0.845 pF; 0.49 to 0.68 pF, 1.76 to 2.19 nH | 0.55 pF; 0.165 pF, 1.19 nH | 1.15 pF; 0.78 pF, 2.26 nH | 1.00 pF; 0.78 pF, 2.05 nH |
| Address, command | 0.447 / 0.458 / 0.468 pF; 0.47 to 0.59 pF, 1.83 to 2.93 nH | 0.20 pF; 0.156 pF, 1.26 nH | 0.70 pF; 0.74 pF, 2.74 nH | 0.55 pF; 0.74 pF, 2.16 nH |
| Control | as above; 0.44 to 0.54 pF, 1.85 to 1.90 nH | 0.20 pF; 0.156 pF, 1.26 nH | 0.70 pF; 0.70 pF, 2.52 nH | 0.55 pF; 0.70 pF, 2.29 nH |
| CK | 0.500 / 0.507 / 0.519 pF; 0.63 pF, 2.24 to 2.25 nH | 0.20 pF; 0.156 pF, 1.26 nH | 0.70 pF; 0.70 pF, 2.52 nH | 0.65 pF; 0.70 pF, 2.52 nH |

Die values of the model are minimum / typical / maximum. Package, low: C = shortest delay / highest impedance, L = shortest delay × highest impedance. Example for data: 14 ps / 85 ohm = 0.165 pF. Package, high: C is the printed maximum and L = longest delay² / C. Example for data at 2400: 42² / 0.78 = 2.26 nH. All pairs stay inside the printed limits for impedance, delay and L.

- **Same way of counting.** The die values leave out the package in both sources: `C_comp` in the Winbond file, and "silicon pad" in the Nanya sheet (note 1, p. 268). The Winbond sheet itself gives no pad capacitance.
- **Why both ends.** Winbond's model is one point inside Nanya's limits. For an address line at 3200 it has about 1 pF with its package, and Nanya's limits allow 0.36 to 1.29 pF. Winbond's own sheet prints the same package limits as Nanya's (A03 p. 224), but the simulation uses Winbond's model, not its limits.
- **CK at 3200** uses 0.65 and not 0.70 pF, because command and CK may differ by at most 0.1 pF (BLD-05).
- **Alliance:** its comparison sheet of June 2026 gives only "CIO = 1.0 pF max". That lies inside Nanya's range. Address, clock and package values are missing there.

**What the extra runs don't show:**

- The drivers, the termination inside the chip, the receiver and the timing of the build chip. Nanya's model is behind a login. For a read, a changed load is only an approximation: the driver tables still belong to the Winbond die.
- Differences from pin to pin inside Nanya's package, and from chip to chip. All pins of a group get the same value.
- Address lines that are heavier than the clock. BLD-05 allows 0.1 pF. That is about 2 ps for each chip (38.5 ohm × 0.1 pF / 2) and about 15 ps at the ninth, more than CA-08. The host's clock phase takes away only the part that all chips share. In the low and high runs both move together.

## Impedance

| Id | Quantity | 2400 | 3200 | Unit | Condition | Source | Status |
|---|---|---|---|---|---|---|---|
| IMP-01 | DQ and DM, single-ended | 36 to 44 | 36 to 44 | ohm | module; whole trace edge to ball | Accepted by the owner, 1 January 2027 | proposed |
| IMP-02 | DQS pair, differential | 72 to 88 | 72 to 88 | ohm | module; whole trace edge to ball | Accepted by the owner, 1 January 2027 | proposed |
| IMP-03 | Command, address, control: lead-in, single-ended | 36 to 44 | 36 to 44 | ohm | module; edge to first chip | Accepted by the owner, 1 January 2027 | proposed |
| IMP-04 | Command, address, control: between chips, single-ended | 45 to 55 | 45 to 55 | ohm | module; bare trace without the chip load | Accepted by the owner, 1 January 2027 | proposed |
| IMP-05 | CK pair: lead-in, differential | 72 to 88 | 72 to 88 | ohm | module; edge to first chip | Accepted by the owner, 1 January 2027 | proposed |
| IMP-06 | CK pair: between chips, differential | 81 to 99 | 81 to 99 | ohm | module; bare trace without the chip load | Accepted by the owner, 1 January 2027 | proposed |
| IMP-07 | Length of the narrow part under a chip | ≤ 17 | ≤ 17 | ps | module; may leave its impedance window; 2.5 mm | Accepted by the owner, 1 January 2027 | proposed |

## Delay matching and length

Picoseconds decide. Millimetres are only a help, at 6.67 ps/mm (stripline, 169.5 ps per inch, the value AMD UG583 uses). The copper is the same at both speeds, so DLY-01 to DLY-11 have one value, set by DDR4-3200.

| Id | Quantity | 2400 | 3200 | Unit | Condition | Source | Status |
|---|---|---|---|---|---|---|---|
| DLY-01 | DQ and DM to DQS in one byte | ±5 | ±5 | ps | module share, edge contact to ball, chip package not counted; 0.75 mm | Accepted by the owner, 1 January 2027 | proposed |
| DLY-02 | DQS_t to DQS_c | ±1 | ±1 | ps | module share, edge contact to ball, chip package not counted; 0.15 mm | Accepted by the owner, 1 January 2027 | proposed |
| DLY-03 | CK_t to CK_c at each chip | ±1 | ±1 | ps | module share, edge contact to ball, chip package not counted; 0.15 mm | Accepted by the owner, 1 January 2027 | proposed |
| DLY-04 | Command, address, control to CK at each chip | ±4 | ±4 | ps | module share, edge contact to ball, chip package not counted; 0.6 mm; every chip is checked alone | Accepted by the owner, 1 January 2027 | proposed |
| DLY-05 | CK arrival minus DQS arrival at each chip | 0 to 1500 | 0 to 1500 | ps | module share, edge contact to ball, chip package not counted; DQS and CK entering the edge together | Accepted by the owner, 1 January 2027 | proposed |
| DLY-06 | Byte to byte | none | none | ps | no limit of its own: each byte is trained alone and DLY-05 bounds it | Accepted by the owner, 1 January 2027 | proposed |
| DLY-07 | DQ and DQS, edge to ball | ≤ 250 | ≤ 250 | ps | module; 37.5 mm | Accepted by the owner, 1 January 2027 | proposed |
| DLY-08 | Fly-by bus, edge to first chip | ≤ 500 | ≤ 500 | ps | module; 75 mm | Accepted by the owner, 1 January 2027 | proposed |
| DLY-09 | Fly-by bus, chip to next chip | ≤ 125 | ≤ 125 | ps | module; 18.7 mm | Accepted by the owner, 1 January 2027 | proposed |
| DLY-10 | Stub from the fly-by trace to a ball, via included | ≤ 17 | ≤ 17 | ps | module; 2.5 mm | Accepted by the owner, 1 January 2027 | proposed |
| DLY-11 | Last chip to termination resistor | ≤ 125 | ≤ 125 | ps | module; 18.7 mm | Accepted by the owner, 1 January 2027 | proposed |
| DLY-12-2400, DLY-12-3200 | tDQSS: DQS rising edge to CK rising edge, 1 tCK preamble | ±0.27 | ±0.27 | tCK | each of U1..U9; after write leveling | M8 p. 363 / 376 | sourced |
| DLY-13-2400, DLY-13-3200 | tDSS, tDSH: DQS falling edge to CK, setup and hold | ≥ 0.18 | ≥ 0.18 | tCK | each of U1..U9; after write leveling | M8 p. 363 / 376 | sourced |
| DLY-14-2400, DLY-14-3200 | tWLS, tWLH: write leveling setup and hold | ≥ 0.13 | ≥ 0.13 | tCK | each of U1..U9 | M8 p. 371 / 384 | sourced |

Write leveling is done by the host. Its range is a property of the host, and no DRAM sheet gives it. DLY-05 is our number for what the module may ask of it. The owner accepted it.

## DQ and DM, write

| Id | Quantity | 2400 | 3200 | Unit | Condition | Source | Status |
|---|---|---|---|---|---|---|---|
| DQ-01-2400, DQ-01-3200 | VdIVW: mask height the signal must stay out of | ≥ 130 | ≥ 110 | mV | each of U1..U9; every DQ and DM; at the ball; centred on the trained VREFDQ of that chip; the sheet prints it as the largest mask, so it is the smallest opening for the board | M8 p. 265-266 | sourced |
| DQ-02-2400, DQ-02-3200 | TdIVW: mask width the signal must stay out of | ≥ 0.2 | ≥ 0.23 | UI | each of U1..U9; every DQ and DM; at the ball; the sheet prints it as the largest mask, so it is the smallest opening for the board | M8 p. 265-266 | sourced |
| DQ-03-2400, DQ-03-3200 | VIHL(AC): swing, peak to peak | ≥ 160 | ≥ 140 | mV | each of U1..U9; every DQ and DM; at the ball | M8 p. 265-266 | sourced |
| DQ-04-2400, DQ-04-3200 | TdIPW: pulse width at the mask centre | ≥ 0.58 | ≥ 0.58 | UI | each of U1..U9; every DQ and DM; at the ball | M8 p. 265-266 | sourced |
| DQ-05-2400, DQ-05-3200 | tDQS2DQ: DQS to DQ offset the controller must train out | ±0.17 | ±0.22 | UI | each of U1..U9; property of the chip, simulation input | M8 p. 265-266 | sourced |
| DQ-06-2400, DQ-06-3200 | tDQ2DQ: DQ to DQ offset inside the chip | ≤ 0.1 | ≤ 0.125 | UI | each of U1..U9; property of the chip, simulation input | M8 p. 265-266 | sourced |
| DQ-07-2400, DQ-07-3200 | Slew rate across the mask | 1.25 to 9 | 1.25 to 9 | V/ns | each of U1..U9; every DQ and DM; at the ball | M8 p. 265-266 | sourced |
| DQ-08-2400, DQ-08-3200 | Slew rate from mask edge to VIHL(AC) | 0.2*DQ-07 to 9 | 0.2*DQ-07 to 9 | V/ns | each of U1..U9; every DQ and DM; at the ball; minimum is 0.2 times the measured DQ-07 value | M8 p. 265-266 | sourced |
| DQ-09-2400, DQ-09-3200 | Bit error rate the mask stands for | ≤ 1e-16 | ≤ 1e-16 | ratio | each of U1..U9 | M8 p. 266 | sourced |
| DQ-12-2400, DQ-12-3200 | Spread between slowest and fastest DQ slew rate, per edge direction | ≤ 1.7 | ≤ 1.7 | V/ns | each of U1..U9; every DQ and DM; at the ball; slew rate as in DQ-07 | M8 p. 266 | sourced |
| DQ-10-2400, DQ-10-3200 | Eye height for a pass: mask plus 20 mV | ≥ 150 | ≥ 130 | mV | each of U1..U9; every DQ and DM; at the ball | Accepted by the owner, 1 January 2027 | proposed |
| DQ-11-2400, DQ-11-3200 | Eye width for a pass: mask plus 0.05 UI | ≥ 0.25 | ≥ 0.28 | UI | each of U1..U9; every DQ and DM; at the ball; the 0.05 UI is our judgement, no source | Accepted by the owner, 1 January 2027 | proposed |

Without write training the mask width grows by 2 × tDQS2DQ (M8 p. 225). We assume a host that trains.

## DQS, write

| Id | Quantity | 2400 | 3200 | Unit | Condition | Source | Status |
|---|---|---|---|---|---|---|---|
| DQS-01-2400, DQS-01-3200 | Differential peak, high and low (absolute value) | ≥ 160 | ≥ 140 | mV | each of U1..U9; at the ball | M8 p. 277 | sourced |
| DQS-02-2400, DQS-02-3200 | Differential level for timing and slew, high and low (absolute value) | ≥ 130 | ≥ 110 | mV | each of U1..U9; at the ball; no step back between the levels | M8 p. 280 / 281 | sourced |
| DQS-03-2400, DQS-03-3200 | Differential slew rate | 3 to 18 | 2.5 to 18 | V/ns | each of U1..U9; at the ball | M8 p. 280 / 281 | sourced |
| DQS-04-2400, DQS-04-3200 | Crossing point ratio VIX_DQS | ≤ 25 | ≤ 25 | % | each of U1..U9; at the ball | M8 p. 279 | sourced |
| DQS-05-2400, DQS-05-3200 | Middle of DQS to the DQ mask centre | ≤ 50 | ≤ 50 | mV | each of U1..U9; at the ball; smaller of 50 mV and the minimum of DQS-02, which is 50 mV at both speeds | M8 p. 279-280 | sourced |
| DQS-06-2400, DQS-06-3200 | tDQSH, tDQSL: high and low pulse width | 0.46 to 0.54 | 0.46 to 0.54 | tCK | each of U1..U9; at the ball | M8 p. 363 / 376 | sourced |

## Clock

| Id | Quantity | 2400 | 3200 | Unit | Condition | Source | Status |
|---|---|---|---|---|---|---|---|
| CK-01-2400, CK-01-3200 | Differential level for slew, high and low (absolute value) | ≥ 135 | ≥ 110 | mV | each of U1..U9; at the ball; no step back between the levels | M8 p. 273 | sourced |
| CK-02-2400, CK-02-3200 | Differential AC level, high and low (absolute value) | ≥ 200 | ≥ 180 | mV | each of U1..U9; at the ball | Arithmetic | derived |
| CK-03-2400, CK-03-3200 | Single-ended VSEH above and VSEL below VDD/2 | ≥ 95 | ≥ 85 | mV | each of U1..U9; at the ball | M8 p. 274 | sourced |
| CK-04-2400 | tDVAC: time beyond the differential AC level of 200 mV | ≥ 120 | - | ps | each of U1..U9; at the ball; 120 ps covers every slew rate; the sheet allows less at lower ones, 80 ps up to 1 V/ns | M8 p. 273 | sourced |
| CK-04-3200 | tDVAC: time beyond the differential AC level of 180 mV | - | none | ps | each of U1..U9; at the ball; no public number (M8 p. 273 prints TBD); publish the value, no verdict | Accepted by the owner, 1 January 2027 | proposed |
| CK-05-2400, CK-05-3200 | Crossing point from VDD/2, full swing | ±120 | ±110 | mV | each of U1..U9; at the ball; VSEH at least 145 mV above VDD/2 | M8 p. 276 | sourced |
| CK-06-3200 | Crossing point from VDD/2, full swing | - | ±110 | mV | each of U1..U9; at the ball; VSEH at least 135 mV above VDD/2 (Micron prints 145 mV) | I8 p. 214 | sourced |
| CK-08-2400, CK-08-3200 | tCH, tCL: high and low pulse width, average | 0.48 to 0.52 | 0.48 to 0.52 | tCK | each of U1..U9; at the ball; host clock and module together | M8 p. 361 / 374 | sourced |
| CK-09-2400, CK-09-3200 | tCH, tCL: high and low pulse width, any single pulse | ≥ 0.45 | ≥ 0.45 | tCK | each of U1..U9; at the ball; host clock and module together | M8 p. 361 / 374 | sourced |
| CK-07-2400, CK-07-3200 | Crossing point, rule to apply | ±120 | ±110 | mV | each of U1..U9; at the ball; 2400: smaller of 120 mV and swing-25 mV; 3200: smaller of 110 mV and swing-30 mV; swing = VSEH-VDD/2 | Accepted by the owner, 1 January 2027 | proposed |

**Left out on purpose:** tERR over several cycles, jitter while the DLL locks at 2400, write preamble and postamble (tWPRE, tWPST), the values for the 2 tCK preamble, and the DRAM's own output times to the clock (tDQSCK, tLZ, tHZ). The host or the DRAM makes them, not the board. We assume the 1 tCK preamble.

## Command, address and control

| Id | Quantity | 2400 | 3200 | Unit | Condition | Source | Status |
|---|---|---|---|---|---|---|---|
| CA-01-2400, CA-01-3200 | VIH(AC), VIL(AC) from VREFCA (absolute value) | ≥ 100 | ≥ 90 | mV | each of U1..U9; at the ball | M8 p. 260-261 / 261 | sourced |
| CA-02-2400, CA-02-3200 | VIH(DC), VIL(DC) from VREFCA (absolute value) | ≥ 75 | ≥ 65 | mV | each of U1..U9; at the ball | M8 p. 260-261 / 261 | sourced |
| CA-03-2400, CA-03-3200 | tIS base, to the AC level | ≥ 62 | ≥ 40 | ps | each of U1..U9; at the ball; at 1 V/ns and CK at 2 V/ns; otherwise add the correction of pages 262-264 | M8 p. 263 | sourced |
| CA-04-2400, CA-04-3200 | tIH base, to the DC level | ≥ 87 | ≥ 65 | ps | each of U1..U9; at the ball; at 1 V/ns and CK at 2 V/ns; otherwise add the correction of pages 262-264 | M8 p. 263 | sourced |
| CA-05-2400, CA-05-3200 | tIS and tIH measured at VREFCA | ≥ 162 | ≥ 130 | ps | each of U1..U9; at the ball; at 1 V/ns and CK at 2 V/ns; the same demand as CA-03 and CA-04, not a second verdict | M8 p. 364 / 377 | sourced |
| CA-06-2400, CA-06-3200 | tIPW: pulse width | ≥ 410 | ≥ 340 | ps | each of U1..U9; at the ball | M8 p. 364 / 377 | sourced |
| CA-07-2400, CA-07-3200 | Slew rate | 1 to 7 | 1 to 7 | V/ns | each of U1..U9; at the ball | M8 p. 261 | sourced |
| CA-08-2400, CA-08-3200 | Setup and hold margin left after CA-03 and CA-04 | ≥ 16.7 | ≥ 12.5 | ps | each of U1..U9; at the ball; one clock phase for the whole module; 0.02 tCK | Accepted by the owner, 1 January 2027 | proposed |

The base values hold for 1 V/ns on the signal and 2 V/ns on the clock. For other slew rates use the correction tables in the sheet (M8 p. 262-264). We don't copy them here.

## Overshoot and undershoot

Micron and ISSI print the areas in "V/ns". An area is volts times time, and Samsung's ECC UDIMM sheet (Rev. 1.1, p. 17) prints "V-ns" for the same numbers at 2400. We use V*ns.

| Id | Quantity | 2400 | 3200 | Unit | Condition | Source | Status |
|---|---|---|---|---|---|---|---|
| OSH-CA1 | Command, address, control: peak above the absolute maximum | ≤ 0.06 | ≤ 0.06 | V | each of U1..U9; same at DDR4-2400 and DDR4-3200 | M8 p. 282 | sourced |
| OSH-CA2 | Command, address, control: peak between VDD and the absolute maximum | ≤ 0.24 | ≤ 0.24 | V | each of U1..U9; same at DDR4-2400 and DDR4-3200 | M8 p. 282 | sourced |
| OSH-CA3 | Command, address, control: peak below VSS | ≤ 0.3 | ≤ 0.3 | V | each of U1..U9; same at DDR4-2400 and DDR4-3200 | M8 p. 282 | sourced |
| OSH-CA4 | Command, address, control: area above the absolute maximum, per tCK | ≤ 0.0055 | ≤ 0.0055 | V*ns | each of U1..U9; same at DDR4-2400 and DDR4-3200 | M8 p. 282 | sourced |
| OSH-CA5 | Command, address, control: area between VDD and the absolute maximum, per tCK | ≤ 0.1699 | ≤ 0.1699 | V*ns | each of U1..U9; same at DDR4-2400 and DDR4-3200 | M8 p. 282 | sourced |
| OSH-CA6 | Command, address, control: area below VSS, per tCK | ≤ 0.1762 | ≤ 0.1762 | V*ns | each of U1..U9; same at DDR4-2400 and DDR4-3200 | M8 p. 282 | sourced |
| OSH-CK1 | CK: peak above the absolute maximum | ≤ 0.06 | ≤ 0.06 | V | each of U1..U9; same at DDR4-2400 and DDR4-3200 | M8 p. 283 | sourced |
| OSH-CK2 | CK: peak between VDD and the absolute maximum | ≤ 0.24 | ≤ 0.24 | V | each of U1..U9; same at DDR4-2400 and DDR4-3200 | M8 p. 283 | sourced |
| OSH-CK3 | CK: peak below VSS | ≤ 0.3 | ≤ 0.3 | V | each of U1..U9; same at DDR4-2400 and DDR4-3200 | M8 p. 283 | sourced |
| OSH-CK4 | CK: area above the absolute maximum, per UI | ≤ 0.0025 | ≤ 0.0025 | V*ns | each of U1..U9; same at DDR4-2400 and DDR4-3200 | M8 p. 283 | sourced |
| OSH-CK5 | CK: area between VDD and the absolute maximum, per UI | ≤ 0.075 | ≤ 0.075 | V*ns | each of U1..U9; same at DDR4-2400 and DDR4-3200 | M8 p. 283 | sourced |
| OSH-CK6 | CK: area below VSS, per UI | ≤ 0.0762 | ≤ 0.0762 | V*ns | each of U1..U9; same at DDR4-2400 and DDR4-3200 | M8 p. 283 | sourced |
| OSH-DQ1 | DQ, DQS, DM: peak above the absolute maximum | ≤ 0.16 | ≤ 0.16 | V | each of U1..U9; same at DDR4-2400 and DDR4-3200 | M8 p. 284 | sourced |
| OSH-DQ2 | DQ, DQS, DM: peak between VDDQ and the absolute maximum | ≤ 0.24 | ≤ 0.24 | V | each of U1..U9; same at DDR4-2400 and DDR4-3200 | M8 p. 284 | sourced |
| OSH-DQ3 | DQ, DQS, DM: peak from VSSQ to the absolute minimum | ≤ 0.3 | ≤ 0.3 | V | each of U1..U9; same at DDR4-2400 and DDR4-3200 | M8 p. 284 | sourced |
| OSH-DQ4 | DQ, DQS, DM: peak below the absolute minimum | ≤ 0.1 | ≤ 0.1 | V | each of U1..U9; same at DDR4-2400 and DDR4-3200 | M8 p. 284 | sourced |
| OSH-DQ5 | DQ, DQS, DM: area above the absolute maximum, per UI | ≤ 0.01 | ≤ 0.01 | V*ns | each of U1..U9; same at DDR4-2400 and DDR4-3200 | M8 p. 284 | sourced |
| OSH-DQ6 | DQ, DQS, DM: area between VDDQ and the absolute maximum, per UI | ≤ 0.07 | ≤ 0.07 | V*ns | each of U1..U9; same at DDR4-2400 and DDR4-3200 | M8 p. 284 | sourced |
| OSH-DQ7 | DQ, DQS, DM: area from VSSQ to the absolute minimum, per UI | ≤ 0.07 | ≤ 0.07 | V*ns | each of U1..U9; same at DDR4-2400 and DDR4-3200 | M8 p. 284 | sourced |
| OSH-DQ8 | DQ, DQS, DM: area below the absolute minimum, per UI | ≤ 0.01 | ≤ 0.01 | V*ns | each of U1..U9; same at DDR4-2400 and DDR4-3200 | M8 p. 284 | sourced |

The absolute minimum pin voltage differs: −0.4 V in M8 p. 255, −0.3 V in HU p. 20. The rows above are Micron's.

## Reference voltages

| Id | Quantity | 2400 | 3200 | Unit | Condition | Source | Status |
|---|---|---|---|---|---|---|---|
| REF-01 | VREFCA, DC | 0.49 to 0.51 | 0.49 to 0.51 | x VDD | each of U1..U9; average over 1 s | M8 p. 261 | sourced |
| REF-02 | VREFCA, AC noise around the DC value | ±1 | ±1 | % of VDD | each of U1..U9 | M8 p. 257 | sourced |
| REF-03 | VREFDQ training range 1 | 60 to 92 | 60 to 92 | % of VDDQ | each of U1..U9; the DQ mask is defined for this range | M8 p. 258 | sourced |

VREFDQ is made inside the chip. Micron says its numbers on p. 258 are estimates and not pass limits.

## Read

| Id | Quantity | 2400 | 3200 | Unit | Condition | Source | Status |
|---|---|---|---|---|---|---|---|
| RD-01-2400, RD-01-3200 | tDQSQ: DQS to DQ skew | ≤ 0.17 | ≤ 0.2 | UI | DRAM output into its reference load; simulation input, not a judgement of the board | M8 p. 362 / 375 | sourced |
| RD-02-2400, RD-02-3200 | tQH: DQ hold from DQS | ≥ 0.74 | ≥ 0.7 | UI | DRAM output into its reference load; simulation input, not a judgement of the board | M8 p. 362 / 375 | sourced |
| RD-03-2400, RD-03-3200 | tDVWp: valid window per pin | ≥ 0.72 | ≥ 0.72 | UI | DRAM output into its reference load; simulation input, not a judgement of the board | M8 p. 363 / 376 | sourced |
| RD-04-2400, RD-04-3200 | Single-ended output slew rate | 4 to 9 | 4 to 9 | V/ns | DRAM output into its reference load; simulation input, not a judgement of the board; 12 V/ns in two cases on the page | M8 p. 286 | sourced |
| RD-05-2400, RD-05-3200 | Differential output slew rate | 8 to 18 | 8 to 18 | V/ns | DRAM output into its reference load; simulation input, not a judgement of the board | M8 p. 288 | sourced |
| RD-06-2400, RD-06-3200 | Read eye height at the controller end | ≥ 150 | ≥ 130 | mV | every DQ of each of U1..U9 | Accepted by the owner, 1 January 2027 | proposed |
| RD-07-2400, RD-07-3200 | Read eye width at the controller end, DRAM output loss already taken off | ≥ 0.25 | ≥ 0.28 | UI | every DQ of each of U1..U9; holds the 0.05 UI of DQ-11, our judgement, no source | Accepted by the owner, 1 January 2027 | proposed |

## Jitter

| Id | Quantity | 2400 | 3200 | Unit | Condition | Source | Status |
|---|---|---|---|---|---|---|---|
| JIT-01-2400, JIT-01-3200 | Clock period jitter, total | ±42 | ±32 | ps | host clock; simulation input, not a judgement of the module | M8 p. 361 / 374 | sourced |
| JIT-02-2400, JIT-02-3200 | Clock period jitter, deterministic | ±21 | ±16 | ps | host clock; simulation input, not a judgement of the module | M8 p. 361 / 374 | sourced |
| JIT-03-2400, JIT-03-3200 | Cycle to cycle jitter, total | ≤ 83 | ≤ 62 | ps | host clock; simulation input, not a judgement of the module | M8 p. 361 / 374 | sourced |
| JIT-04-3200 | Cycle to cycle jitter while the DLL locks | - | ≤ 62 | ps | host clock; simulation input, not a judgement of the module | M8 p. 374 | sourced |
| JIT-05-3200 | Cycle to cycle jitter while the DLL locks | - | ≤ 50 | ps | host clock; simulation input, not a judgement of the module; differs from JIT-04 | I8 p. 264 | sourced |
| JIT-06-2400, JIT-06-3200 | Jitter put on the clock in every command/address run | ±42 | ±32 | ps | total period jitter of JIT-01 | Accepted by the owner, 1 January 2027 | proposed |

## Supply voltage and noise

| Id | Quantity | 2400 | 3200 | Unit | Condition | Source | Status |
|---|---|---|---|---|---|---|---|
| PWR-01 | VDD and VDDQ | 1.14 to 1.26 | 1.14 to 1.26 | V | each of U1..U9; at the balls; noise must stay inside too (M8 p. 256) | I8 p. 203 | sourced |
| PWR-02 | VPP | 2.375 to 2.75 | 2.375 to 2.75 | V | each of U1..U9; at the balls; noise must stay inside too (M8 p. 256) | I8 p. 203 | sourced |
| PWR-03 | VDD and VDDQ noise above 250 kHz | ±60 | ±60 | mV | each of U1..U9; at the balls; only while PWR-01 still holds | M8 p. 256 | sourced |
| PWR-04 | VPP noise above 250 kHz | ±120 | ±120 | mV | each of U1..U9; at the balls; only while PWR-02 still holds | M8 p. 256 | sourced |
| PWR-05 | VTT, lower limit | ≥ 0.49*VDD-0.020 | ≥ 0.49*VDD-0.020 | V | module; DC; 0.568 V at VDD = 1.2 V | MU p. 14 | sourced |
| PWR-06 | VTT, upper limit | ≤ 0.51*VDD+0.020 | ≤ 0.51*VDD+0.020 | V | module; DC; 0.632 V at VDD = 1.2 V | MU p. 14 | sourced |
| PWR-07 | VTT current | ±750 | ±750 | mA | module | MU p. 14 | sourced |
| PWR-08 | VDDSPD | 2.25 to 3.6 | 2.25 to 3.6 | V | module | HU p. 3 | sourced |
| PWR-09 | VDD/VDDQ: host share, slow error at the edge | ±18 | ±18 | mV | assumed, not controlled by the module; 1.5 % | Accepted by the owner, 1 January 2027 | proposed |
| PWR-10 | VDD/VDDQ: DC drop edge to ball, supply and ground added | ≤ 12 | ≤ 12 | mV | each of U1..U9; at the balls; 1 %; at the current of PWR-16 | Accepted by the owner, 1 January 2027 | proposed |
| PWR-11 | VDD/VDDQ: noise above 250 kHz | ±30 | ±30 | mV | each of U1..U9; at the balls | Accepted by the owner, 1 January 2027 | proposed |
| PWR-12 | VPP: DC drop edge to ball | ≤ 12.5 | ≤ 12.5 | mV | each of U1..U9; at the balls; at the current of PWR-17; host share 37.5 mV | Accepted by the owner, 1 January 2027 | proposed |
| PWR-13 | VPP: noise above 250 kHz | ±75 | ±75 | mV | each of U1..U9; at the balls | Accepted by the owner, 1 January 2027 | proposed |
| PWR-14 | VTT noise above 250 kHz | ±20 | ±20 | mV | at the termination resistors | Accepted by the owner, 1 January 2027 | proposed |
| PWR-15 | VDDSPD noise | 2.25 to 3.6 | 2.25 to 3.6 | V | at the SPD device; inside PWR-08, no limit of its own | Accepted by the owner, 1 January 2027 | proposed |
| PWR-16-2400 | VDD/VDDQ load current for PWR-10, nine chips | ≥ 3.27 | - | A | write burst plus half of the data termination; ESMT M16U4G8512A, 2666 column used as the upper value because the sheet has no 2400 column | Accepted by the owner, 1 January 2027 | proposed |
| PWR-16-3200 | VDD/VDDQ load current for PWR-10, nine chips | - | ≥ 3.77 | A | write burst plus half of the data termination; ESMT M16U4G8512A, the hungriest chip that fits 12.1 x 10.1 mm and is rated for 3200 | Accepted by the owner, 1 January 2027 | proposed |
| PWR-17 | VPP load current for PWR-12, nine chips | ≥ 0.549 | ≥ 0.549 | A | SK hynix H5AN8G8NDJR, the hungriest fitting chip on VPP; burst refresh, IPP5B 61 mA | Accepted by the owner, 1 January 2027 | proposed |

PWR-03 is not extra room. The noise may use ±60 mV only while the voltage stays inside PWR-01. At 1.20 V the whole room is 60 mV, and it also has to hold the host's error and the drop on the board.

The makers draw the line between DC and AC at different places: 250 kHz in M8 p. 256, a 20 MHz bandwidth in I8 p. 203. We take 250 kHz, because it counts more as noise.

## Target impedance of the supply

| Id | Quantity | 2400 | 3200 | Unit | Condition | Source | Status |
|---|---|---|---|---|---|---|---|
| PDN-01-2400 | VDD/VDDQ current step, nine chips | ≥ 2.96 | - | A | write burst minus standby plus data termination; the supply must carry at least this; ESMT M16U4G8512A, 2666 column used as the upper value because the sheet has no 2400 column | Accepted by the owner, 1 January 2027 | proposed |
| PDN-01-3200 | VDD/VDDQ current step, nine chips | - | ≥ 3.4 | A | write burst minus standby plus data termination; the supply must carry at least this; ESMT M16U4G8512A, the hungriest chip that fits 12.1 x 10.1 mm and is rated for 3200 | Accepted by the owner, 1 January 2027 | proposed |
| PDN-02-2400 | VDD/VDDQ impedance seen from all nine chips together | ≤ 10.1 | - | mohm | module alone, edge open for VDD, main board's supply not part of the limit; the run with an assumed main board is published as information, without a verdict; 250 kHz to 50 MHz; the 50 MHz end is our judgement, no source; the build without U9 must meet the same value; ESMT M16U4G8512A, 2666 column used as the upper value because the sheet has no 2400 column | Accepted by the owner, 1 January 2027 | proposed |
| PDN-02-3200 | VDD/VDDQ impedance seen from all nine chips together | - | ≤ 8.8 | mohm | module alone, edge open for VDD, main board's supply not part of the limit; the run with an assumed main board is published as information, without a verdict; 250 kHz to 50 MHz; the 50 MHz end is our judgement, no source; the build without U9 must meet the same value; ESMT M16U4G8512A, the hungriest chip that fits 12.1 x 10.1 mm and is rated for 3200 | Accepted by the owner, 1 January 2027 | proposed |
| PDN-03-2400 | VDD/VDDQ impedance seen from one chip | ≤ 91 | - | mohm | each of U1..U9; module alone, edge open for VDD, main board's supply not part of the limit; the run with an assumed main board is published as information, without a verdict; 250 kHz to 50 MHz; the 50 MHz end is our judgement, no source; ESMT M16U4G8512A, 2666 column used as the upper value because the sheet has no 2400 column | Accepted by the owner, 1 January 2027 | proposed |
| PDN-03-3200 | VDD/VDDQ impedance seen from one chip | - | ≤ 79 | mohm | each of U1..U9; module alone, edge open for VDD, main board's supply not part of the limit; the run with an assumed main board is published as information, without a verdict; 250 kHz to 50 MHz; the 50 MHz end is our judgement, no source; ESMT M16U4G8512A, the hungriest chip that fits 12.1 x 10.1 mm and is rated for 3200 | Accepted by the owner, 1 January 2027 | proposed |
| PDN-04 | VPP impedance seen from all nine chips together | ≤ 144 | ≤ 144 | mohm | 250 kHz to 50 MHz; the 50 MHz end is our judgement, no source; SK hynix H5AN8G8NDJR, burst refresh: IPP5B 61 minus IPP2N 3.2 mA | Accepted by the owner, 1 January 2027 | proposed |

**Is the main board's supply part of PDN-02 and PDN-03? No. The owner accepted this on 1 January 2027.** From 250 kHz up, the module must meet them alone. In the simulation the edge contacts are open for VDD, and only the capacitors and copper of the module carry the current. So the result doesn't depend on a main board that we would have to assume. Below 250 kHz the host answers.

This agrees with the split of the 60 mV: PWR-11 is the module's noise above 250 kHz, PWR-10 the drop on the module, PWR-09 the host's share. One physical reason speaks against it, the third point here. We still chose it, because every other way needs an invented main board. What it leaves out:

- **Below 250 kHz.** PWR-09 must hold the host's error and also its answer to the module's current step. Even if the step may take the whole 18 mV, the host and the socket need 18 mV / 3.40 A = 5.3 mohm. Nobody on the module can check that.
- **Long bursts.** This is a limit over frequency, not over time. With the edge really open, the printed 187 uF lose 30 mV in 1.6 us at 3.40 A. So a run over time needs a host.
- **A resonance between host and module.** The inductance of the socket and the capacitors of the module can ring inside the band. Example with an assumed 0.3 nH and 100 uF: 0.9 MHz. **With a host connected, the impedance at such a point can be higher than with the edge open.** So the open edge is not always the worst case. A second run with an assumed main board is always published too, marked **as information**. It gives no pass and no fail.

The build without U9 has a step of 8/9. The same noise would allow 11.4 mohm at 2400 and 9.9 mohm at 3200. We keep the values for nine chips for both builds: one limit, and the stricter one.

Tolerance, DC bias and the other losses of the capacitors are in the check of the start values, [below](#check-of-the-capacitor-start-values).

## Temperature and refresh

| Id | Quantity | 2400 | 3200 | Unit | Condition | Source | Status |
|---|---|---|---|---|---|---|---|
| TMP-01 | Case temperature, normal | 0 to 85 | 0 to 85 | degC | built module; centre of each DRAM | MU p. 15 | sourced |
| TMP-02 | Case temperature, extended | 85 to 95 | 85 to 95 | degC | what such chips allow, only with TMP-04; release B does not claim it, see TMP-05 | MU p. 15 | sourced |
| TMP-03 | Average refresh interval up to 85 degC | ≤ 7.8 | ≤ 7.8 | us | each DRAM | M8 p. 360 | sourced |
| TMP-04 | Average refresh interval above 85 up to 95 degC | ≤ 3.9 | ≤ 3.9 | us | each DRAM | M8 p. 360 | sourced |
| TMP-05 | Highest case temperature claimed for release B | ≤ 85 | ≤ 85 | degC | the simulation and the tests stop here | Accepted by the owner, 1 January 2027 | proposed |

## Tests of the built module (release B)

| Id | Quantity | 2400 | 3200 | Unit | Condition | Source | Status |
|---|---|---|---|---|---|---|---|
| TST-01 | Modules tested | ≥ 3 | ≥ 3 | modules | release B; all from the published files; static-discharge rules of limits.md for every handling | Accepted by the owner, 1 January 2027 | proposed |
| TST-02 | Platforms | ≥ 2 | ≥ 2 | platforms | one Intel and one AMD main board, and with U9 fitted one must report ECC errors | Accepted by the owner, 1 January 2027 | proposed |
| TST-03 | Hours at room temperature, 1.20 V | ≥ 48 | ≥ 48 | h | each module; split over the platforms; part of the accepted 96 h, the split is our judgement | Accepted by the owner, 1 January 2027 | proposed |
| TST-04 | Hours at 80 to 85 degC case, 1.20 V | ≥ 24 | ≥ 24 | h | each module; part of the accepted 96 h, the split is our judgement; heater with its own over-temperature cut-off, never unattended, somebody is there the whole time (our safety judgement); the method must be written down before the test; no note, no test: a person who knows the laboratory signs and dates a safety check first | Accepted by the owner, 1 January 2027 | proposed |
| TST-05 | Hours at 1.14 V measured on the module | ≥ 12 | ≥ 12 | h | each module; part of the accepted 96 h, the split is our judgement | Accepted by the owner, 1 January 2027 | proposed |
| TST-06 | Hours at 1.26 V measured on the module | ≥ 12 | ≥ 12 | h | each module; part of the accepted 96 h, the split is our judgement | Accepted by the owner, 1 January 2027 | proposed |
| TST-07 | Full passes of Memtest86+ in every block above | ≥ 4 | ≥ 4 | passes | each module; the longer of hours and passes counts | Accepted by the owner, 1 January 2027 | proposed |
| TST-08 | Errors | 0 | 0 | errors | all modules, TST-03 to TST-07; a corrected ECC error counts | Accepted by the owner, 1 January 2027 | proposed |
| TST-09 | Starts from power off | ≥ 50 | ≥ 50 | starts | each module; power off at least 10 s; not the cold test (TST-16 to TST-19), so it needs no note | Accepted by the owner, 1 January 2027 | proposed |
| TST-10 | Failed or slower starts | 0 | 0 | starts | all modules; a start at another speed counts | Accepted by the owner, 1 January 2027 | proposed |
| TST-11 | Data rate of the test | 2400 | 2400 | MT/s | TST-03 to TST-10; DDR4-3200 runs are published but decide nothing in release B | Accepted by the owner, 1 January 2027 | proposed |
| TST-12 | Rowhammer: full runs of Memtest86+ v9.20 test 11 | ≥ 6 | ≥ 6 | runs | each module, TST-13 too; half at room temperature, half at 80 to 85 degC case; DDR4-2400; refresh interval of TMP-03; hot runs with the heater rule of TST-04; for the hot runs no note, no test: a person who knows the laboratory signs and dates a safety check first; one run covers only a sample of the rows, so 0 flips does not prove immunity | Accepted by the owner, 1 January 2027 | proposed |
| TST-13 | Rowhammer: bought modules tested in the same way | ≥ 1 | ≥ 1 | modules | same slot, settings and temperature; same DRAM part if one can be bought; for the hot runs no note, no test: a person who knows the laboratory signs and dates a safety check first | Accepted by the owner, 1 January 2027 | proposed |
| TST-14 | Rowhammer: bit flips | none | none | flips | no limit, and no error in the sense of TST-08; publish the count for every module; flips on a built module and none on the bought one: find the cause before the release | Accepted by the owner, 1 January 2027 | proposed |
| TST-15 | Errors in one full pass of the normal tests right after each Rowhammer run | 0 | 0 | errors | each built module; for the hot runs no note, no test: a person who knows the laboratory signs and dates a safety check first | Accepted by the owner, 1 January 2027 | proposed |
| TST-16 | Cold: case temperature just before a cold start | 0 to 3 | 0 to 3 | degC | coldest and warmest DRAM; power off for at least 1 h in cold dry air; never power a wet board (our safety judgement); no note, no test: a person who knows the laboratory signs and dates a safety check first | Accepted by the owner, 1 January 2027 | proposed |
| TST-17 | Cold: starts | ≥ 10 | ≥ 10 | starts | each module; each one from TST-16; no note, no test: a person who knows the laboratory signs and dates a safety check first | Accepted by the owner, 1 January 2027 | proposed |
| TST-18 | Cold: hours of Memtest86+ in air of 0 to 3 degC, 1.20 V | ≥ 12 | ≥ 12 | h | each module; DDR4-2400; at least 4 full passes; starts with a cold start; case temperature is logged; no note, no test: a person who knows the laboratory signs and dates a safety check first | Accepted by the owner, 1 January 2027 | proposed |
| TST-19 | Cold: errors, failed and slower starts | 0 | 0 | events | all modules; counts only if the bought module passes in the same setup; no note, no test: a person who knows the laboratory signs and dates a safety check first | Accepted by the owner, 1 January 2027 | proposed |

### Safety rules

They come before every test. The rules marked **(owner)** were set by the owner on 1 January 2027. All others are our own safety judgement, without a source. They don't replace the rules of the laboratory or the manual of the chamber. If two rules differ, the stricter one counts.

**No note, no test (owner).** Before any hot or cold test, a person who knows that laboratory checks these safety rules there and signs a dated note. Without the note the test doesn't start. This holds for TST-04, TST-12, TST-13, TST-15 to TST-19, and for every other hot or cold test. Three points are ours:

- The note names the laboratory, the test, the equipment and the method of heating or cooling.
- If one of these changes, a new note is needed.
- The published result gives the date of the note. The name is published only if that person agrees.

**Static discharge, for all handling of modules,** not only in the tests. A discharge that nobody feels can damage a chip, and the damage may show only later.

- Wear a grounded wrist strap and work on a grounded mat **(owner)**.
- Dry air raises the risk **(owner)**. So these rules matter most in the cold test, where the air must be dry.
- Use a strap with its built-in resistor, never a plain wire. The resistor limits the current through the person.
- **Never wear the strap while working near open mains voltage.** It connects you to ground. Take it off first, or cut the mains.
- Carry and store modules in shielding bags. Open a bag only at the grounded mat, with the strap on.
- Switch the computer off and cut the mains before a module goes in or comes out.
- With the plug out, the computer has no ground. Connect its bare metal case to the same ground point as the mat and the strap before you touch the board. Use a ground point made for static control, never your own connection to a wall socket. (Our own judgement.)
- Never switch on a bare main board while it lies on the conductive mat or on a shielding bag. Use an insulating support. (Our own judgement.)
- Test the strap before each session. (Our own judgement.)

**Dry air is the method for the cold test, not nitrogen.** Nitrogen pushes the oxygen out of a room, and people lose consciousness without warning. Use it only in a chamber made for it, with the exhaust led outside, an oxygen monitor in the room and a trained operator. Never use it in a walk-in chamber or a closed room.

**Mains and water.** The computer's power supply stays outside the cold space, or is rated for it. It is connected through a residual-current device. If anything is wet, don't switch it on and don't touch it. Cut the mains first, away from the wet place, and let everything dry.

**Heat, 80 to 85 °C.** Surfaces at this temperature burn skin. Use a controlled heater with its own over-temperature cut-off, and never leave it unattended: somebody is there the whole time, for example in shifts. This also holds for the 24 hours of TST-04. The heating method is still to be written down, before the test and before the note is signed.

## Arithmetic

Time units: at 2400 tCK = 833.3 ps and UI = 416.7 ps. At 3200 tCK = 625 ps and UI = 312.5 ps.

| Quantity | 2400 | 3200 |
|---|---|---|
| TdIVW | 0.20 × 416.7 = 83.3 ps | 0.23 × 312.5 = 71.9 ps |
| Eye width for a pass, DQ-11 | 0.25 × 416.7 = 104.2 ps | 0.28 × 312.5 = 87.5 ps |
| TdIPW | 0.58 × 416.7 = 241.7 ps | 0.58 × 312.5 = 181.3 ps |
| tDQSS | 0.27 × 833.3 = 225 ps | 0.27 × 625 = 168.8 ps |
| tWLS, tWLH | 0.13 × 833.3 = 108.3 ps | 0.13 × 625 = 81.3 ps |
| CK-02, 2 × CA-01 (rule in M8 p. 273) | 2 × 100 = 200 mV | 2 × 90 = 180 mV |
| CA-08 | 0.02 × 833.3 = 16.7 ps | 0.02 × 625 = 12.5 ps |

**Loaded impedance.** Chips hanging on a trace lower its impedance: Z = Z0 / √(1 + C / (c0 × p)). Here c0 is the trace capacitance per mm (delay / Z0), C is the load of one chip and p is the distance between chips.

- Load: up to 0.7 pF in the die (M8 p. 304, DDR4-2400) plus about 0.4 pF in the package (27 ps / 70 ohm, middle of the ranges in M8 p. 301), together 1.1 pF.
- This mixes two speeds: 0.7 pF is the 2400 maximum, 27 ps the middle of the 3200 range (14-40 ps). For 3200 it is conservative. With 3200 values only, the die has at most 0.55 pF, the load is 0.94 pF and command/address comes to 39.7 ohm instead of 38.5. With 2400 values only (14-45 ps) the load is 1.12 pF and the result 38.3 ohm. The clock has the same 0.7 pF and 14-42 ps at both speeds, so its result doesn't change.
- Distance: 12 mm, our assumption for nine chips in a row.
- Command/address at 50 ohm: c0 × p = 6.67 / 50 × 12 = 1.60 pF, so Z = 50 / √(1 + 1.1 / 1.60) = 38.5 ohm.
- Clock at 90 ohm differential, 45 ohm per side: 6.67 / 45 × 12 = 1.78 pF, so Z = 45 / √(1 + 1.1 / 1.78) = 35.4 ohm per side, 71 ohm differential.

Command/address lands inside its lead-in window (36-44 ohm). The clock lands just below its window (72-88 ohm). So the trace between chips should have a higher impedance than the lead-in, and the simulation has to show that the clock is good enough.

**Supply budget for VDD/VDDQ.** 1.20 − 1.14 = 60 mV = 18 mV host + 12 mV drop on the board + 30 mV noise. For VPP: 2.5 − 2.375 = 125 mV = 37.5 + 12.5 + 75 mV.

### Which chip sets the supply

The owner's rule: the hungriest chip that fits the decided space of 12.1 x 10.1 mm and is rated for 3200. All parts marked "yes" in `chips.csv` were read, always the x8 column. Currents are in mA for one chip, first at 2400 and then at 3200. "2666:" means that the sheet has no 2400 column and the 2666 value is shown.

| Part | Body, mm | Fits | Rated 3200 | IDD2N | IDD4W | IDD4W − IDD2N at 3200 | IPP7 / IPP5B at the highest rate | Case temperature of the values | Page |
|---|---|---|---|---|---|---|---|---|---|
| Winbond W664GG8RB-06, 4 Gb (simulated) | 7.5 x 11 | yes | yes | 23 / 26 | 100 / 129 | 103 | 11 / 17 | up to 85 °C | 222-223 |
| **ESMT M16U4G8512A, 4 Gb** | 7.5 x 10.5 | yes | yes, 24-24-24 | 2666: 93 / 99 | 2666: 305 / **360** | **261** | 54 / 33 | whole range | 258-259 |
| ISSI IS43QR85120B, 4 Gb | 10 x 14 | **no** | **no**, 2666 | 100 / - | 242 / - | - | 27 / - | 0 to 95 °C | 252 |
| Winbond W668GG8TB-06, 8 Gb | 7.5 x 11 | yes | yes | 2666: 26 / 28 | 2666: 132 / 162 | 134 | 4 / 16 | up to 85 °C | 222-223 |
| Nanya NT5AD1024M8C3-JR, 8 Gb (build) | 7.5 x 12 | yes | yes | 2666: 55 / 65 | 2666: 208 / 253 | 188 | 26 / 49 | 95 °C | 265-266 |
| Alliance AS4C1G8D4D, 8 Gb (fallback) | 7.5 x 10.5 | yes | yes | 79, rate not stated | 246, rate not stated | 167 | not given | 0 to 95 °C | comparison sheet, 1 |
| Micron MT40A1G8SA:R, 8 Gb | 7.5 x 11 | yes | yes | 35 / 38 | 85 / 106 | 68 | 8 / - | −40 to 85 °C | 340-342 |
| Micron MT40A1G8WE, die B, 8 Gb | 8 x 12 | yes | not confirmed | 34 / 37 | 123 / 150 | 113 | 15 / - | 0 to 85 °C | 325-326 |
| Micron MT40A1G8WE, die D, 8 Gb | 8 x 12 | yes | not confirmed | 34 / 37 | 132 / 160 | 123 | 15 / - | 0 to 85 °C | 327-328 |
| Micron MT40A1G8WE, die G, 8 Gb | 8 x 12 | yes | not confirmed | 34 / 37 | 128 / 155 | 118 | 15 / - | 0 to 85 °C | 334-335 |
| Micron MT40A1G8PM, die A, 8 Gb | 9 x 13.2 | **no** | not confirmed | 50 / - | 160 / - | - | 15 / - | 0 to 85 °C | 323-324 |
| SK hynix H5AN8G8NDJR-XNC, 8 Gb | 7.5 x 11 | yes | yes | 2666: 28 / 30 | 2666: 105 / 121 | 91 | 18 / **61** | whole range | 31-32 |
| ISSI IS43QR81024A, 8 Gb | 10 x 14 | **no** | **no**, 2666 | 126 / - | 385 / - | - | 57 / - | 0 to 95 °C | 252 |
| Kingston D1028AN9CPGXN-U, 8 Gb | 7.5 x 12 | yes | yes | 2666: 55 / 65 | 2666: 208 / 253 | 188 | 26 / 49 | 95 °C | 27-28 |
| UniIC SCB12Q8G800BF-06S, 8 Gb | 7.5 x 12 | yes | yes | 71 / 79 | 166 / 198 | 119 | 19 / - | whole range | 59-60 |
| Alliance AS4C2G8D4A, 16 Gb | 7.5 x 11 | yes | yes | 45, rate not stated | 112, rate not stated | 67 | not given | −40 to 85 °C | comparison sheet, 2 |
| Micron MT40A2G8SA:F, 16 Gb | 7.5 x 11 | yes | yes | 42 / 45 | 97 / 112 | 67 | 8 / - | −40 to 85 °C | 324-326 |
| Micron MT40A2G8VA:B, 16 Gb | 10 x 11 | yes | yes | 49 / 52 | 158 / 183 | 131 | 10 / - | −40 to 85 °C | 320-321 |
| Micron MT40A2G8JC:E, 16 Gb | 9 x 11 | yes | yes | 42 / 45 | 112 / 128 | 83 | 8 / - | −40 to 85 °C | 322-323 |
| Micron MT40A2G8JE AIT:E, 16 Gb | 9 x 11 | yes | yes | 47 / 50 | 112 / 128 | 78 | 8 / - | up to 85 °C; 151 / 173 for IDD4W at 105 to 125 °C | 323-325, 327 |

- **Result for 3200:** the ESMT chip is the hungriest for the step and also for the steady current. Nanya's and Kingston's come next, with 188 and 253 mA.
- **Micron MT40A1G8WE:** the sheet prints 3200 currents for its dies, but we could not confirm an order code with the 3200 grade (-062E). None of them is hungrier than ESMT's chip, so the question doesn't matter here.
- **Alliance:** its two data sheets are marked confidential and were not opened. The comparison sheets don't name the data rate. 167 and 246 mA would not change the result.
- **Temperature:** the columns are not all for the same temperature. Winbond's sheet adds 20 % to IDD4W and 50 % to IDD2N between 85 and 95 °C, Micron's 8Gb sheet 3 %. That changes nothing in the order at the top.
- **Result for 2400, accepted by the owner.** ESMT prints no 2400 column. We use its 2666 column, 305 − 93 = 212 mA. Every sheet here with two or more rates shows more write current at the higher rate, so this is an upper value. The strict way, only sheets with a 2400 column, gives 158 − 49 = 109 mA (Micron VA) for the step and 166 mA (UniIC) for the steady current. Then PDN-02 would be 14.7 mohm. But that would not cover Nanya's chip, the first choice for the build: 208 − 55 = 153 mA and 208 mA at 2666.
- **Still higher numbers exist.** At 3200 ESMT also prints 417 mA for IDD4WA (writing with additive latency) and 465 mA for IDD7 (reading from all banks in turn). With 417 mA in place of 360 mA, the step would be 3.92 A and 7.7 mohm, and the steady current 4.28 A and 2.8 mohm. The owner fixed 360 − 99, so the rule uses IDD4W.
- **Seen and not used:** UniIC p. 60 prints 79 to 100 mA for IPP6. These look like a misprint of the IDD6 values.

**Current step.** Nine chips go from standby (IDD2N) to writing (IDD4W) at the same time. While writing, the chip's data termination also draws from VDDQ. We add that current on top. If a maker's IDD4W already holds a part of it, our step is too high, which is the safe side. With all eight DQ low it is 8 × 1.2 V / (34 + 48) ohm = 117 mA per chip. 34 ohm (driver) and 48 ohm (termination) are our assumption.

- 2400: 9 × (212 + 117) mA = 2.96 A, and 30 mV / 2.96 A = 10.1 mohm. One chip: 30 / 0.329 = 91 mohm.
- 3200: 9 × (261 + 117) mA = 3.40 A, and 30 mV / 3.40 A = 8.8 mohm. One chip: 30 / 0.378 = 79 mohm.
- VPP: SK hynix IPP5B − IPP2N = 61 − 3.2 = 57.8 mA. 9 × 57.8 mA = 0.520 A, and 75 mV / 0.520 A = 144 mohm.

**Steady current and DC drop.** For the average, half of the DQ bits are low, so the termination counts half (58.5 mA).

- 2400: 9 × (305 + 58.5) mA = 3.27 A. 12 mV / 3.27 A = 3.7 mohm from edge to ball, supply and ground added.
- 3200: 9 × (360 + 58.5) mA = 3.77 A. 12 mV / 3.77 A = 3.2 mohm.
- VPP: 9 × 61 mA = 0.549 A. 12.5 mV / 0.549 A = 22.8 mohm.

3.2 mohm is a hard target for a thin board. The first supply simulation will show whether the split has to change.

**VPP: which chip and which state.** The owner decided on 1 January 2027 to take the last line:

| Basis | Step, nine chips | Impedance | Steady, nine chips | Edge to ball |
|---|---|---|---|---|
| Before: ISSI, IPP7 57 − IPP3N 5. The chip doesn't fit | 0.468 A | 160 mohm | 0.51 A | 24 mohm |
| ESMT, bank interleave: IPP7 54 − IPP3N 9 | 0.405 A | 185 mohm | 0.486 A | 25.7 mohm |
| **SK hynix, burst refresh: IPP5B 61 − IPP2N 3.2** | **0.520 A** | **144 mohm** | **0.549 A** | **22.8 mohm** |

A refresh command reaches all chips of the rank at once, so this step can really happen.

### Check of the capacitor start values

The owner's values of 1 January 2027: **45 x 2.2 uF (40 without U9) + 4 x 22 uF** for VDD, all X5R and 6.3 V, with very short vias and two spare places for 22 uF. **2.2 uF is above the largest small value that ISSI names:** 0.01, 0.1 and 1 uF (AN43QR001 p. 2). **The simulation with the chosen parts decides, not this table.**

**A fault of ours.** Our earlier example for 22 uF, KEMET C0805C226M9PACTU, is up to 1.40 mm high (1.25 ± 0.15 mm, p. 1 of its sheet). The limit D-COMP is 1.20 mm. The owner found this, we did not. Its place is taken by C0603C226M9PACTU, which is at most 1.00 mm high. Parts that fit are listed in [parts.csv](parts.csv) with their maximum height, and `check_spec.py` compares each one with D-COMP. The smaller case loses more with DC bias: 11 % instead of 5 %.

This is a hand calculation with all capacitors in parallel at one point. It ignores the copper between them, so it can show that a set is too small, never that it is enough. It speaks only about PDN-02. PDN-03, seen from one chip, needs the layout. To stay below the limit at 250 kHz the bank needs 1 / (2π × 250 kHz × 8.8 mohm) = 72 uF at 3200, and 63 uF for 10.1 mohm at 2400. That is the capacitance that is really left, not the printed one:

| What is left after | 2.2 uF, 0402 | 22 uF, 0603 | 1 uF, 0402 | 4.7 uF, 0603 | Page of the sheet |
|---|---|---|---|---|---|
| DC bias on VDD, 1.2 V | × 0.94 | × 0.89 | | | chart, 2 |
| DC bias on VTT, 0.6 V | × 0.99 | × 0.97 | | | chart, 2 |
| DC bias on VPP, 2.5 V (2.75 V) | | | × 0.83 (0.78) | × 0.83 (0.79) | chart, 2 |
| Small signal: noise of some 10 mV, not the 0.5 or 1.0 V of the capacitance test | × 0.84 | × 0.82 | × 0.67 | × 0.71 | chart, 3 |
| Tolerance | × 0.90 | × 0.80 | × 0.90 | × 0.90 | 1 |
| 85 °C | × 0.85 | × 0.90 | × 0.89 | × 0.87 | chart, 3 |
| Ageing, 5 % per decade of hours, from 48 h to 10,000 h | × 0.88 | × 0.88 | × 0.88 | × 0.88 | 1 |
| **Typical:** bias and small signal | VDD 0.79, VTT 0.83 | VDD 0.73, VTT 0.80 | 0.55 | 0.59 | |
| **Worst of the sheet:** all rows above together, VPP at 2.75 V | VDD 0.54, VTT 0.56 | VDD 0.46, VTT 0.51 | 0.37 | 0.39 | |
| **The owner's hard case** | 0.33 | 0.40 | 0.33 | 0.40 | given by the owner for 2.2 and 22 uF; using it for 1 and 4.7 uF is ours |

The examples are KEMET C0402C225K9PACTU, C0603C226M9PACTU, C0402C105K8PACTU and C0603C475K9PACTU. **The charts are the maker's simulation of a typical part and "not a specification".** Multiplying all losses is our assumption. X5R parts are rated up to 85 °C, and the hot test goes up to 85 °C at the DRAM case, so there is no reserve.

**Two losses are not in this table.**

- **Frequency.** Between the test frequency (120 Hz for 22 uF, 1 kHz for the others) and 250 kHz, the capacitance falls by about 7 %, and by about 8 % for 22 uF (chart, p. 2, read for all four parts). With this loss too, the worst at 250 kHz is 7.3 mohm with U9 and 7.8 without for VDD with 4 x 22 uF, 17.8 mohm for VTT with 2 x 22 uF, and 81 and 89 mohm for VPP. All of these still pass.
- **Voltage.** The worst case of VDD uses the bias loss at 1.20 V. At 1.26 V it is about 1 % more.

**ESR and inductance,** read from the same charts (p. 2), not measured. The losses above don't change them in this calculation.

| One capacitor | ESR at 250 kHz | ESR at 1 MHz | ESR at 2 to 3 MHz | ESR at 50 MHz | Own inductance |
|---|---|---|---|---|---|
| 2.2 uF | 13 mohm | 5.9 mohm | 4.5 mohm | 11 mohm | 0.41 nH |
| 22 uF | 5.1 mohm | 4.6 mohm | 4.5 to 4.9 mohm | 19 mohm | 0.27 nH |

The inductance comes from the impedance at 50 MHz. Pads and vias add 0.5 nH. That is our assumption, and 0.9 nH is the second case.

**VDD, PDN-02.** All values except the first column are in mohm. Bold: above the 8.8 mohm of 3200.

| Bank | Left | At 250 kHz | Peak between the two values | Peak with half the ESR | At 50 MHz | At 50 MHz with 0.9 nH |
|---|---|---|---|---|---|---|
| With U9, 45 + 4, printed | 187 uF | 3.4 | 0.9 at 1.6 MHz | 1.3 | 5.7 | 8.3 |
| With U9, 45 + 4, typical | 143 uF | 4.4 | 1.0 at 1.8 MHz | 1.5 | 5.7 | 8.3 |
| With U9, 45 + 4, worst of the sheet | 94 uF | 6.7 | 1.3 at 2.3 MHz | 2.0 | 5.7 | 8.3 |
| With U9, 45 + 4, owner's hard case | 68 uF | **9.3** | 2.2 at 2.7 MHz | 3.8 | 5.7 | 8.2 |
| Without U9, 40 + 4, printed | 176 uF | 3.6 | 1.0 at 1.6 MHz | 1.5 | 6.4 | **9.2** |
| Without U9, 40 + 4, typical | 134 uF | 4.7 | 1.1 at 1.9 MHz | 1.7 | 6.4 | **9.2** |
| Without U9, 40 + 4, worst of the sheet | 88 uF | 7.2 | 1.4 at 2.3 MHz | 2.3 | 6.3 | **9.2** |
| Without U9, 40 + 4, owner's hard case | 64 uF | **9.8** | 2.5 at 2.7 MHz | 4.3 | 6.3 | **9.2** |
| With U9, 45 + 6, printed | 231 uF | 2.7 | 0.9 at 1.7 MHz | 1.3 | 5.5 | 7.9 |
| With U9, 45 + 6, typical | 175 uF | 3.6 | 1.0 at 2.0 MHz | 1.5 | 5.5 | 7.9 |
| With U9, 45 + 6, worst of the sheet | 114 uF | 5.5 | 1.3 at 2.5 MHz | 2.1 | 5.4 | 7.9 |
| With U9, 45 + 6, owner's hard case | 85 uF | 7.4 | 2.2 at 2.9 MHz | 3.9 | 5.4 | 7.9 |
| Without U9, 40 + 6, printed | 220 uF | 2.9 | 0.9 at 1.8 MHz | 1.5 | 6.1 | 8.8 |
| Without U9, 40 + 6, typical | 166 uF | 3.8 | 1.1 at 2.0 MHz | 1.7 | 6.0 | 8.8 |
| Without U9, 40 + 6, worst of the sheet | 108 uF | 5.8 | 1.4 at 2.5 MHz | 2.3 | 6.0 | 8.8 |
| Without U9, 40 + 6, owner's hard case | 82 uF | 7.7 | 2.5 at 3.0 MHz | 4.4 | 6.0 | 8.7 |

- **Passes:** with 0.5 nH, both builds meet both limits printed, typical and at the worst of the sheet. The worst is 7.2 mohm, without U9, and 7.8 mohm with the loss over frequency.
- **Fails: the owner's hard case with 4 x 22 uF, at 3200.** 9.3 mohm with U9 and 9.8 without, against 8.8. Only 68 and 64 uF are left, and 72 are needed. At 2400 it passes, and without U9 only just (9.8 against 10.1).
- **Both spare places filled:** the hard case passes at 250 kHz, with 7.4 and 7.7 mohm. So the spare places have a use.
- **Fails: 0.9 nH without U9 and with 4 x 22 uF, at 3200, even with the printed capacitance.** 9.2 mohm at 50 MHz, in all four cases. With 6 x 22 uF it is 8.7 to 8.8 mohm: no margin. So the vias decide. Pads and vias of one capacitor may add at most 0.99 nH with U9 and **0.85 nH** without. With six 22 uF it is 1.05 and 0.91 nH. No copper is counted in this.
- With 0.9 nH the peak of the hard case is 3.3 to 3.8 mohm, and 6.0 to 7.1 mohm with half the ESR as well.

**If the fitted parts have less ESR than these charts.** Another maker's part may have less. Our earlier estimate was 2 mohm for 22 uF and 4 mohm for 2.2 uF, at low frequency 5 % and 6 % of the reactance. With it, the peak of the hard case is:

| Bank | This ESR | Half of it | Half of it and 0.9 nH |
|---|---|---|---|
| With U9, 45 + 4 | 3.9 | 7.5 | **11.1** |
| Without U9, 40 + 4 | 4.5 | 8.6 | **12.7** |
| With U9, 45 + 6 | 4.1 | 7.9 | **11.7** |
| Without U9, 40 + 6 | 4.6 | **9.0** | **13.1** |

**So a bank with six 22 uF can still fail if the ESR is low.** Half of the low ESR fails at 3200 without U9 (9.0 mohm), and together with 0.9 nH all four banks fail at 2400 too. More capacitance alone doesn't cure a high peak. With the worst losses of the sheet, the same low ESR gives at most 7.0 mohm at the peak.

ISSI says that 25 uF can be provided for each DRAM (AN43QR001 p. 1). Four 22 uF give 20.8 uF for each of nine chips, and six give 25.7 uF, both printed values.

**VTT, 13 x 2.2 uF + 2 x 22 uF,** one spare place for a third 22 uF. The capacitors go from VTT to VDD and see about 0.6 V. Limit: 20 mV (PWR-14) / 0.993 A = 20.1 mohm at 250 kHz, which needs 32 uF.

| | 2 x 22 uF: left, at 250 kHz | 3 x 22 uF: left, at 250 kHz |
|---|---|---|
| Printed | 72.6 uF, 8.6 mohm | 94.6 uF, 6.6 mohm |
| Typical | 58.9 uF, 10.7 mohm | 76.4 uF, 8.2 mohm |
| Worst of the sheet | 38.4 uF, 16.4 mohm | 49.5 uF, 12.7 mohm |
| The owner's hard case | 27.0 uF, **23.3 mohm: fails** | 35.8 uF, 17.6 mohm |

With 0.9 nH the bank goes above 20.1 mohm from about 38 MHz on. PWR-14 limits the noise there too, but we don't know the current at these frequencies. So this is a warning and no verdict. The simulation must check PWR-14 there.

**VPP, 18 x 1 uF (16 without U9) + 1 x 4.7 uF.** Limit: 144 mohm (PDN-04), which needs 4.4 uF.

| | With U9: left, at 250 kHz | Without U9: left, at 250 kHz |
|---|---|---|
| Printed | 22.7 uF, 28 mohm | 20.7 uF, 31 mohm |
| Typical, 2.5 V | 12.6 uF, 50 mohm | 11.5 uF, 55 mohm |
| Worst of the sheet, 2.75 V | 8.4 uF, 75 mohm | 7.7 uF, 83 mohm |
| The owner's hard case | 7.8 uF, 81 mohm | 7.2 uF, 89 mohm |

VPP passes everywhere, also up to 50 MHz (at most 23 mohm with 0.9 nH). For the 4.7 uF part the worst of the sheet (0.39) is slightly harder than the 0.40 of the hard case. The highest voltage of VPP is 2.75 V. The 1 uF part is rated for 10 V and the 4.7 uF part for 6.3 V.

The sums for VDD and VTT in [specification.md](specification.md) are up to 0.2 mohm higher, because they leave out the inductance. At 250 kHz it cancels a small part of the capacitor's reactance.

### Tests

**Test time and bit error rate.** With no error in N bits, the error rate is below 3 / N with 95 % confidence. DDR4-2400 on 64 lines moves 153.6 Gbit/s. We assume the test keeps the bus busy half the time: 76.8 Gbit/s. To show 1e-16 we need 3e16 bits, which is 108.5 hours. Three modules for 96 hours each give 288 hours, 8.0e16 bits, and a bound of 3.8e-17 over all lines and modules together. This does not show 1e-16 for one single line.

**Modules and starts.** Three good modules out of three only show that at most 63.2 % of such modules are bad (1 − 0.05^(1/3) = 0.632, 95 % confidence). 150 good starts out of 150 show a failure rate below 2 % (3 / 150).

## Proposals, accepted by the owner

Every row with the status "proposed" is listed here with its reason. The owner accepted all of them on 1 January 2027, in two rounds of answers. That makes them the limit. It doesn't give them a public source. Nothing in this file waits for a decision any more. We found no public page that gives impedance, matching or test hours for a UDIMM itself. The JEDEC module design documents were not opened. Board guides speak of memory on a main board, or of the main board's half of the path. They don't bind a module.

What the guides say:

| Guide | About | Impedance, single / differential | DQ to DQS | Pair | Command/address to CK |
|---|---|---|---|---|---|
| AMD UG583 v1.29 | FPGA main board | 39-50 / 66-95 ohm, mostly with ±10 % | ±10 ps | 2 ps | ±8 ps |
| TI SPRAD06C p. 5, 12, 19-21 | processor board, up to 1600 MT/s | 40 / 80 ohm, ±10 % | 2 ps | 0.4 ps (CK total 0.8 ps) | 4 ps |
| Winbond DDR4 layout guide p. 7, 12-13 | one controller, one x16 chip, example at 3200 | 50-60 / 100-120 ohm, ±10 % | ±10 ps | 1 ps | ±25 ps |

### Accepted in the first round

**Impedance, 40/80 ohm up to the first chip and 50/90 ohm between chips, ±10 %**

- **IMP-01, IMP-02, IMP-03, IMP-05** 40 and 80 ohm are TI's values and lie close to UG583's main section for chips on the board (39 ohm, and 76 ohm for DQS and CK). Towards a socket UG583 uses 66 ohm for DQS. Winbond's 50-60 ohm is for one chip without a socket.
- **IMP-04, IMP-06** 45-55 and 81-99 ohm come from the loading arithmetic above. UG583 also uses 90 ohm for the clock between chips, against 76 ohm before them. We saw no such pair of numbers for command/address.

**Delay, ±5 ps for data, ±4 ps for address, 1 ps in pairs**

- **DLY-01** Half of the ±10 ps that UG583 and Winbond give for the whole path to a chip on the board. The main board needs the other half. UG583 also gives ±10 ps for boards with a socket. A main board that uses all of it, plus our ±5 ps, comes to ±15 ps.
- **DLY-02, DLY-03** Winbond's value. TI asks for less, UG583 allows 2 ps.
- **DLY-04** Half of UG583's ±8 ps, for the same reason as DLY-01. TI gives 4 ps for the whole path.

**Data eye, mask plus 20 mV and 0.05 UI, and the same for reads**

- **DQ-10, DQ-11** The model is never exact, so a pass needs more than the bare mask. Height: VREFDQ moves in steps of up to 0.8 % of VDDQ (half a step is 4.8 mV) and is set to ±0.15 % (1.8 mV). That is 6.6 mV on each side, 13 mV in all. We round up to 20 mV. Width: **0.05 UI rests on judgement alone.**
- **RD-06, RD-07** No public page says what a desktop controller needs. We use the write limits in the other direction. An ideal model hides the chip's own loss, so 1 − 0.72 = 0.28 UI (RD-03) is taken off first.

**Supply at 3200**

- **PWR-16-3200, PDN-01-3200, PDN-02-3200, PDN-03-3200** The owner's rule: the hungriest chip that fits the space and is rated for 3200, not the ISSI chip. The part was checked against all others [above](#which-chip-sets-the-supply). IDD is an average over time. Using it as a step is an assumption. Three conditions came from us and were accepted in the second round: the answer about the main board, the 50 MHz end, and that the build without U9 must meet the same value.

**Tests: 3 modules, 2 platforms, 96 hours each, 0 errors**

- **TST-01** One module can be luck. Three is the smallest number that shows a repeat, not a yield.
- **TST-02** Two memory controllers from different makers. The owner accepted two platforms. One Intel and one AMD, and the report of ECC errors, came from us and were accepted in the second round.
- **TST-03 to TST-06** 96 hours per module, chosen so that three modules pass the 108.5 hours calculated above. The owner accepted the 96 hours. How they are split over temperature and voltage is our judgement, accepted in the second round. For comparison: Advantech advertises a 48-hour burn-in for its SQRAM modules. That is a product page, not a test standard. TST-04 is hot: read the [safety rules](#safety-rules) first. No note, no test. How the module is heated must be written down before the test.
- **TST-08** Any error needs an explanation before a release. The owner accepted 0 errors. That a corrected ECC error counts, and that the passes of TST-07 are included, was accepted in the second round.
- **TST-11** The first module runs at DDR4-2400. That runs at 3200 decide nothing was accepted in the second round.

### Accepted in the second round

**Simulation setup**

- **SET-01** The easiest honest case: one module alone. Two modules on a channel are not claimed.
- **SET-02** Both ends are a judgement. 200 ps (30 mm) stands for a socket close to the processor, 700 ps (105 mm) for one far away. UG583 lets an FPGA board be longer: 1017 ps for data and 1212 ps (x1) or 1296 ps (x2) for command/address. We read those as the length up to the socket. So a pass here says nothing about boards longer than 700 ps.
- **SET-03** Three chip corners, three board corners and two main-board traces: 18 runs. ±10 % is the tolerance of all three guides. The choice of the simulated chip is the owner's.
- **SET-04** The ninth chip changes the load on the bus, so both builds are separate designs.
- **SET-05** Real hosts choose these settings by training. One published set stops a different setting being picked for each failing chip.
- **SET-06, SET-10** One million bits is a judgement: long enough for the slow part of the signal. The rest is extrapolated.
- **SET-07** The rate Micron and ISSI name for the mask. ISSI p. 273 names the dual-Dirac method.
- **SET-08** No public number for a desktop host. **0.10 UI rests on judgement alone.**
- **SET-09** 1N is harder than 2N. A module that passes 1N is not tied to one host setting. Nine loads at 3200 may fail it. Then the failure is published and the question comes back.
- **SET-11** The owner decided that the corners are also run with the build chip's capacitance. Running both ends of Nanya's limits for die and package, and so 36 runs, came from us and is accepted too.

**Lengths and narrow parts**

- **IMP-07** UG583 allows 0.1 inch for the narrow part under a chip: 2.5 mm, 17 ps.
- **DLY-05** UG583 allows the clock to arrive −149 to 1796 ps after DQS, and ±150 ps on the main board up to the socket. That leaves 1 to 1646 ps. We take 0 to 1500 ps.
- **DLY-06** TI p. 21 says matching between bytes is neither needed nor recommended. The values are still published.
- **DLY-07** Chips stand close to the edge. A quarter of the 1017 ps that UG583 allows for data is enough.
- **DLY-08** TI's 500 ps for the same section.
- **DLY-09** TI's 125 ps. UG583's 0.75 inch is 127 ps.
- **DLY-10** TI's 17 ps. UG583's 0.1 inch is also 17 ps.
- **DLY-11** TI gives 75 ps as typical, UG583 up to 1 inch (170 ps). 125 ps lies between and equals DLY-09.

**Clock, command/address and jitter**

- **CK-04-3200** The sheet gives the time only for the 200 mV level of the slower speeds. We publish the value and give no verdict, because any number would be invented.
- **CK-07** Micron and ISSI differ at 3200 (CK-05, CK-06). The rule takes the stricter result everywhere.
- **CA-08** The same idea as DQ-11. The host can move the clock for the whole module but not for one chip, so all chips are judged with one clock phase.
- **JIT-06** The worst clock the chip allows. The two sheets differ only for jitter while the DLL locks (62 and 50 ps). That row doesn't judge the module.

**Supply**

- **PWR-09 to PWR-11** Half of the 60 mV goes to noise, a fifth to the board, the rest to the host. The split is a judgement. The host share is an assumption nobody on the module can check.
- **PWR-12, PWR-13** The same idea for VPP.
- **PWR-14** No source for VTT noise. 20 mV is the extra room MU p. 14 gives VTT beyond VREFCA.
- **PWR-15** No source for VDDSPD noise.
- **PWR-16-2400, PDN-01-2400, PDN-02-2400, PDN-03-2400** The owner's rule, but with ESMT's 2666 column in place of the missing 2400 column. The reason is [above](#which-chip-sets-the-supply).
- **PWR-17, PDN-04** SK hynix's chip in burst refresh, the hungriest case on VPP among the chips that fit. The reason is [above](#which-chip-sets-the-supply).
- **The frequency band of the impedance limits** 250 kHz is Micron's line between DC and noise. We expect the package and the die to decide above about 50 MHz, not the board. **50 MHz rests on judgement alone.**

**Temperature and tests**

- **TMP-05** Micron's and SK hynix's module sheets allow up to 95 °C with doubled refresh, and Micron's chip sheet up to 105 °C (M8 p. 255). Our simulation and tests stop at 85 °C, so we claim no more.
- **TST-07** The Memtest86+ README recommends no number of passes. MemTest86, a different program, runs 4 by default, calls one pass enough for constant errors and advises longer runs for rare ones.
- **TST-09, TST-10** 50 starts from power off on 3 modules give the 2 % bound above. A failed start needs an explanation, like an error. This is not the cold test (TST-16 to TST-19), so it needs no note.
- **TST-12 to TST-19** The Rowhammer test and the cold test, in the decision below.

### Decision: Rowhammer test and cold test

The owner asked for both tests on 1 January 2027 and then accepted **A2** and **B2**, with two additions: the signed note and the rules against static discharge. Both are in the [safety rules](#safety-rules), which come first for every test.

**A. Rowhammer.** Opening the same rows of a DRAM very often can flip bits in the rows beside them.

What a limit can judge: almost only the chip and the host, not our board. DDR4 chips have a countermeasure (TRR), but it doesn't stop everything. The Blacksmith authors flipped bits on all 40 DDR4 modules they bought (p. 1, 9). Micron writes that its chips put no limit on the number of activates, and also that attempts to get around TRR "may result in data disturb" (M8 p. 130). In Nanya's sheet we found nothing about it. So "0 flips" could fail a good module. A factor against a bought module doesn't work either: modules of one chip maker ranged from 1,746 to 138,601 flips in the same test (Blacksmith p. 10, table II, modules A3 and A17).

| Option | Method | Pass limit |
|---|---|---|
| A1, not chosen | Memtest86+ v9.20 test 11 on our modules only | 0 flips |
| **A2, accepted** | Memtest86+ v9.20 test 11 on our 3 modules and on at least 1 bought module, 3 runs at room temperature and 3 at 80 to 85 °C case | No limit on flips, but: all runs finish, 0 errors in a normal pass right after each run, and the counts are published. Flips on ours and none on the bought one: find the cause before the release |
| A3, not chosen | A2, and Blacksmith (Intel) or ZenHammer (AMD) for 12 hours on each module | As A2 |

- **Why this tool.** It is open source (GPL-2.0), starts from a USB stick without an operating system, and runs on both platforms. Test 11 uses patterns in the style of Blacksmith and is switched off by default. The README of v9.20 says that a flip it causes doesn't mean a defective cell in normal use. So the flips are not errors in the sense of TST-08.
- **Why not A3.** Blacksmith has the address map of one processor built in, the Intel Core i7-8700K. ZenHammer is for AMD Zen 2 and Zen 3, and found flips on 7 and 6 of 10 DDR4 modules (p. 1). Any other processor needs research first. 12 hours is the time the Blacksmith authors used per module (p. 9). Versions, if somebody runs them later: Blacksmith commit 60bae8e, and ZenHammer branch `ddr4_zen2_zen3_pub` at a commit written down before the run.
- **Why two temperatures.** In tests on 248 DDR4 chips, a weak cell flipped only inside its own range of temperature, and the weakness tended to grow with heat (Orosa et al., p. 1-2).
- **Bought module:** best with the same DRAM part, same slot, same settings. One module is a comparison, not a statistic.
- **With U9:** corrected ECC errors are counted as flips and published.
- **What a run covers.** Test 11 hammers only a time-limited sample of rows, and it has to guess how the rows lie in the chip (README of v9.20). **0 flips doesn't prove that a module is immune.**
- **Time:** the README gives no number. It grows with the size of the memory. So the limit counts runs, not hours.
- **Care:** only on a computer without data on it. For the hot runs, the [safety rules](#safety-rules): no note, no test.

**B. Cold test.** The simulation has a 0 °C corner, and the tests of the first round had none.

The lowest case temperature is 0 °C: that is the limit of the module sheets (TMP-01) and of the build chip (N8 p. 1). Colder would test something that nobody promises.

| Option | Method | Pass limit |
|---|---|---|
| B1, **rejected** | At home: cool the module in a bag in a refrigerator, then put it in and start | None. A cold module gets wet in room air and must not be powered. If it first warms up in the bag, it is no cold start any more |
| **B2, accepted** | Climate chamber with dry air, own or rented. Main board and module inside, at 1.20 V. 10 cold starts and 12 hours of Memtest86+ for each of 3 modules | 0 errors, 0 failed or slower starts. Counts only if the bought module passes in the same setup |
| B3, not chosen | No cold test | None. No claim below room temperature |

- **Cold start and running are two tests.** For a start, power is off for at least 1 hour in the cold air, until the coldest and the warmest chip read 0 to 3 °C. Then the host trains the memory cold. While running, the chips heat themselves. So the air stays at 0 to 3 °C, the case temperature is logged, and nobody tries to hold it at 0 °C.
- **Measuring.** Thin thermocouples glued to the top centre of the first, the middle and the last DRAM. That is the place where Micron defines the operating temperature (M8 p. 255). Check them in ice water **before** they are glued on: connected only to the meter, away from the computer. They must read 0 °C. Dry them afterwards.
- **No water on the board.** Air of 23 °C and 50 % humidity leaves water on everything colder than 12 °C. At 0 °C the surface stays dry only if that air has at most 21 % humidity (26 % for air of 20 °C; calculated with the formula of the US National Weather Service, 21.7 % rounded to the safe side). So: dry air in the chamber. A closed box with a drying agent inside the chamber is the second choice. There, watch the air temperature in the box, because a running computer heats it. Afterwards warm up closed, to at least the temperature of the room, and open only then.
- **The main board gets cold too.** Look up its lowest temperature first. A bought module in the same setup shows whether the host is the one that fails.
- **Hours and starts.** 12 hours equal one of the voltage blocks. 10 starts for each of 3 modules show a failure rate below 10 % (3 / 30), no more. Both are our judgement.
- **Cost:** not asked, because nobody is contacted.

Until somebody has run the cold test, no claim is made below room temperature.

## What these limits don't prove

- A simulated pass shows that the model passes with the named models, host and settings. It doesn't show that a built module works, or that it works in every computer.
- The main board, socket and host in the simulation are assumptions. None of them is on the module.
- The current step is the weakest number here. IDD is an average over time. A real step can be faster or larger, and ESMT itself prints higher currents for other patterns. At 2400 the value comes from the 2666 column.
- A pass is a pass with the Winbond chip's model. It doesn't prove the module with the Nanya or the Alliance chip.
- The capacitor check is a hand calculation with charts of example parts. It is not a supply simulation. The ESR comes from a maker's simulated chart, and it decides if the owner's hard case passes with the spare places filled.
- The values of the 8Gb chips of Micron and ISSI are checked here. Micron's 16Gb sheet (Rev. H, p. 263-264) has the same DQ mask. 4Gb chips and other makers were not compared row by row.
- Meeting these limits is not JEDEC compliance. No JEDEC document was opened for this file.
- ±10 % impedance is a target. No board house has been asked or checked.
- Hours without errors give a bound on the error rate. They don't give a lifetime.

## Sources

All were opened on or before 1 January 2027. Page numbers are the printed ones.

| Short | Document | Link | SHA-256 of our copy, first 16 digits |
|---|---|---|---|
| M8 | Micron, 8Gb: x4, x8, x16 DDR4 SDRAM, Rev. T 09/2021 | [Farnell](https://www.farnell.com/datasheets/3576979.pdf) | c26fd0dc062e5803 |
| I8 | ISSI, IS43/46QR81024A, IS43/46QR16512A, Rev. J 03/23/2026 | [ISSI](https://www.issi.com/WW/pdf/43-46QR81024A-16512A.pdf) | 1045851988afdcd0 |
| MU | Micron, 4GB (x64, SR) 288-Pin DDR4 UDIMM, Rev. D 10/18 | [Advantech](https://advdownload.advantech.com/productfile/PIS/96D4-4G3200NN-MI/Product%20-%20Datasheet/96D4-4G3200NN-MI_datasheet20190507191713.pdf) | 55f8a060269f6ab1 |
| HU | SK hynix, 288-pin DDR4 UDIMM based on 8Gb D-die, Rev. 1.3 Jan. 2020 | [Sourcengine](https://assets.sourcengine.com/datasheets/7e3f2db7-98b9-53cd-99d0-e35bb3c9f247.pdf) | 88af916b4e844725 |
| | Micron, 16Gb: x4, x8, x16 DDR4 SDRAM, Rev. H 8/2021 | [DigiKey](https://mm.digikey.com/Volume0/opasdata/d220001/medias/docus/8827/16gb-ddr4-sdram.pdf) | e47c5421e1a8417e |
| N8 | Nanya, DDR4 8Gb C-die, Version 2.8 03/2025 | [UTTC](https://uttc.com.tw/wp-content/uploads/2025/12/8Gb_DDR4_C_Die_component_Datasheet.pdf) | c1058fda641b4d55 |
| | Winbond, W664GG8RB, Rev. A03, Aug. 27, 2025; model file `w664gg8rb-0x_a001.ibs` | [Winbond](https://www.winbond.com/resource-files/W664GG8RB_A03.pdf) | ffee5cc7ecca0ba5 (sheet) |
| | Winbond, W668GG8TB, Rev. A01, March 2026 | [Winbond](https://www.winbond.com/resource-files/W668GG8TB_A01.pdf) | 3f29f971ae52821b |
| | ESMT, M16U4G8512A (2Z), Rev. 1.0, Apr. 2023 | [Endrich](https://www.endrich.com/Datenbl%C3%A4tter/Aktive%20Komponenten/M16U4G8512A%282Z%29.pdf) | 41c72e3fef50f0ed |
| | ISSI, IS43/46QR85120B, Rev. F 05/24/2024 | [ISSI](https://www.issi.com/WW/pdf/43-46QR85120B-16256B.pdf) | 0606a9501dc13de5 |
| | SK hynix, H5AN8G8NDJR, Rev. 1.2, Nov. 2019 | [LCSC](https://datasheet.lcsc.com/datasheet/pdf/a36196aed9da2cd39054c395aba5ee44.pdf?productCode=C20625716) | 430bb9f404c9585c |
| | Kingston, D1028AN9CPGXN-U, file of June 2023 | [DigiKey](https://mm.digikey.com/Volume0/opasdata/d220001/medias/docus/5411/8G%20Bits%20DDR4%20SDRAM.pdf) | f611a1235452396f |
| | UniIC, SCB12Q8G800BF, Rev. B, Sept. 2024 | [LCSC](https://atta.szlcsc.com/upload/public/pdf/source/20260805/D6D7F4279E127D735804EDC43F0004CB.pdf) | 9a8bdd70cf08b549 |
| | Micron, 16Gb automotive DDR4, Rev. D 07/2020 | [Farnell](https://www.farnell.com/datasheets/3165228.pdf) | f61b3c0ec4e81a8c |
| | Alliance, comparison of AS4C1G8D4B and AS4C1G8D4D, June 2026 | [Alliance](https://www.alliancememory.com/wp-content/uploads/8Gb-DDR4-AS4C1G8D4B-62BCN-vs-AS4C1G8D4D-62BCN-Comparison.pdf) | 7f34cef9c24a9212 |
| | Alliance, comparison of MT40A2G8SA-062E:F and AS4C2G8D4A, June 2025 | [Alliance](https://www.alliancememory.com/wp-content/uploads/16Gb-DDR4-MT40A2G8SA-062EF-vs-AS4C2G8D4A-62BCN.pdf) | feb9fb7dd857d28a |
| | KEMET (Yageo), C0402C225K9PACTU, 2.2 uF, sheet made on 1 Jan. 2027 | [Yageo](https://yageogroup.com/download/specsheet/C0402C225K9PACTU) | made new at each download |
| | KEMET (Yageo), C0603C226M9PACTU, 22 uF, sheet made on 1 Jan. 2027 | [Yageo](https://yageogroup.com/download/specsheet/C0603C226M9PACTU) | made new at each download |
| | KEMET (Yageo), C0402C105K8PACTU, 1 uF, sheet made on 1 Jan. 2027 | [Yageo](https://yageogroup.com/download/specsheet/C0402C105K8PACTU) | made new at each download |
| | KEMET (Yageo), C0603C475K9PACTU, 4.7 uF, sheet made on 1 Jan. 2027 | [Yageo](https://yageogroup.com/download/specsheet/C0603C475K9PACTU) | made new at each download |
| | KEMET (Yageo), C0805C226M9PACTU, 22 uF, too high, no longer used, sheet made on 1 Jan. 2027 | [Yageo](https://yageogroup.com/download/specsheet/C0805C226M9PACTU) | made new at each download |
| | ISSI, DDR4 SDRAM Layout Guide AN43QR001, Rev. C, 08/23/2023 | [ISSI](https://issi.com.cn/WW/pdf/appnotes/dram/AN43QR001.AN.pdf) | 3634e35d97955210 |
| | Jattke et al., Blacksmith, IEEE S&P 2022 | [ETH Zurich](https://comsec.ethz.ch/wp-content/files/blacksmith_sp22.pdf), [code](https://github.com/comsec-group/blacksmith) | 16d30c459b58d5eb |
| | Jattke et al., ZenHammer, USENIX Security 2024 | [ETH Zurich](https://comsec.ethz.ch/wp-content/files/zenhammer_sec24.pdf), [code](https://github.com/comsec-group/zenhammer) | e81387535d3c29b7 |
| | Orosa et al., A Deeper Look into RowHammer's Sensitivities, MICRO 2021 | [arXiv 2110.10291](https://arxiv.org/pdf/2110.10291) | c553886300c47e0a |
| | US National Weather Service, Vapor Pressure | [weather.gov](https://www.weather.gov/media/epz/wxcalc/vaporPressure.pdf) | 74e5a28ee21bde51 |
| | Samsung, 288-pin ECC UDIMM based on 8Gb B-die, Rev. 1.1 Apr. 2018 | [Samsung](https://download.semiconductor.samsung.com/resources/data-sheet/ECC_DDR4_8Gb_B_die_Unbuffered_DIMM_Rev1.1_Apr.18.pdf) | f1e0128acdb19d9c |
| | TI, AM62x, AM62Lx DDR Board Design and Layout Guidelines, SPRAD06C, March 2025 | [TI](https://www.ti.com/lit/pdf/sprad06) | cfb8615c463d79ce |
| | Winbond, DDR4 PCB Layout Guide, rev. 1.0, 8 Oct. 2019 | [Winbond](https://www.winbond.com/resource-files/Winbond%20DDR4%20Layout%20Guide%20ver%201_0.pdf) | 4bf4b12d4522e402 |
| | AMD, UG583 UltraScale Architecture PCB Design, v1.29, 23 Dec. 2025 | [data signals, chips on the board](https://docs.amd.com/r/en-US/ug583-ultrascale-pcb-design/DDR4-SDRAM-Data-Signals-Point-to-Point-for-Fly-by-and-Clamshell-Configurations), [clock](https://docs.amd.com/r/en-US/ug583-ultrascale-pcb-design/DDR4-SDRAM-Clock-Fly-By-and-Clamshell-Termination), [routing limits, chips on the board](https://docs.amd.com/r/en-US/ug583-ultrascale-pcb-design/DDR4-SDRAM-Routing-Constraints), [routing limits, DIMM](https://docs.amd.com/r/en-US/ug583-ultrascale-pcb-design/DDR4-UDIMM/RDIMM/SODIMM/LRDIMM-Routing-Constraints), [data signals, DIMM](https://docs.amd.com/r/en-US/ug583-ultrascale-pcb-design/DDR3/DDR4-DIMM-Data-DQ-and-DQS-Routing) (the pages need JavaScript) | web page |
| | PassMark, MemTest86, "Execution Time" | [memtest86.com](https://www.memtest86.com/tech_execution-time.html) | web page |
| | Memtest86+, README | [v9.20](https://raw.githubusercontent.com/memtest86plus/memtest86plus/v9.20/README.md) | 34b0fbddc1329286 |
| | Advantech, SQRAM product page | [Advantech](https://www.advantech.com/en/embedded-boards-design-in-services/ssd-dram/sq-ram) | web page |
