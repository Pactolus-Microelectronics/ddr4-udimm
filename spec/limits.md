<!-- SPDX-License-Identifier: CC-BY-SA-4.0 -->
# Pass limits

These numbers decide later whether the version 2 module passes. They were written on 1 January 2027, before any simulation or measurement. Nothing has been simulated, built or measured yet.

**A limit changes only through a pull request that is merged before the run it judges.** A failed run is published too.

The same rows are in [limits.csv](limits.csv): 193 rows, of which 117 are sourced, 2 derived and 74 proposed.

| Status | Meaning |
|---|---|
| sourced | The page we opened gives this number for this quantity and this speed. |
| derived | Calculated from sourced numbers. The arithmetic is below. |
| proposed | No public source gives it for a module. **It waits for a decision and is not settled.** |

Short names of the sources: **M8** Micron 8Gb chip, **I8** ISSI 8Gb chip, **MU** Micron 4GB UDIMM, **HU** SK hynix UDIMM. The full list is at the end. Where one value is given for both speeds, it is the same for both.

## How a limit is applied

- **Every chip.** A limit must hold at each of U1 to U9. An average, or the best and worst chip only, is not a result.
- **Every corner.** The worst of the 18 runs in SET-03 counts, with and without U9.
- **At the ball.** Micron's notes place the DQ offsets at the chip balls (M8 p. 266). So we judge there, with the package and die model connected. The waveform at the die is published as well.
- **The mask.** The sheet prints VdIVW and TdIVW as the largest mask. For the board they are the smallest opening: the signal must stay outside. The mask is centred on one trained VREFDQ per chip, not one per pin.
- **Simulation input.** Rows marked this way describe the DRAM or the host. They go into the run. They do not judge the board.

| Id | Quantity | 2400 | 3200 | Unit | Condition | Source | Status |
|---|---|---|---|---|---|---|---|
| SET-01 | Modules in the simulated channel | 1 | 1 | modules | this module alone on the channel | - | proposed |
| SET-02 | Main-board trace, controller to socket | 200 to 700 | 200 to 700 | ps | run both ends of the range; socket model included; every signal group; our judgement, no source | - | proposed |
| SET-03 | Corner runs per speed and build | ≥ 18 | ≥ 18 | runs | chip model slow/typical/fast (1.14/1.20/1.26 V; 85/25/0 degC case) times board impedance -10/0/+10 % times both traces of SET-02 | - | proposed |
| SET-04 | Builds that must pass | 2 | 2 | builds | with and without U9: the fly-by load differs | - | proposed |
| SET-05 | Driver and termination settings | 1 | 1 | sets | one set per speed for all chips; from the DRAM's own menu; published before the judged run | - | proposed |
| SET-06 | DQ pattern length | ≥ 1000000 | ≥ 1000000 | UI | pseudo-random; all other DQ and DM of the byte and the nearest lane of the next byte switch too | - | proposed |
| SET-07 | Bit error rate of the judged eye | ≤ 1e-16 | ≤ 1e-16 | ratio | extrapolated with the dual-Dirac method; the mask's own rate | - | proposed |
| SET-08-2400, SET-08-3200 | Transmit uncertainty DQ to DQS added to every eye | ≤ 0.1 | ≤ 0.1 | UI | peak to peak at the rate of SET-07; our judgement, no source | - | proposed |
| SET-09-2400, SET-09-3200 | Command rate used for the verdict | 1 | 1 | tCK | 2N is run and reported as well | - | proposed |
| SET-10 | Command/address pattern length | ≥ 1000000 | ≥ 1000000 | tCK | pseudo-random on every line, a new value each tCK; the lines on both sides switch too | - | proposed |

## Impedance

| Id | Quantity | 2400 | 3200 | Unit | Condition | Source | Status |
|---|---|---|---|---|---|---|---|
| IMP-01 | DQ and DM, single-ended | 36 to 44 | 36 to 44 | ohm | module; whole trace edge to ball | - | proposed |
| IMP-02 | DQS pair, differential | 72 to 88 | 72 to 88 | ohm | module; whole trace edge to ball | - | proposed |
| IMP-03 | Command, address, control: lead-in, single-ended | 36 to 44 | 36 to 44 | ohm | module; edge to first chip | - | proposed |
| IMP-04 | Command, address, control: between chips, single-ended | 45 to 55 | 45 to 55 | ohm | module; bare trace without the chip load | - | proposed |
| IMP-05 | CK pair: lead-in, differential | 72 to 88 | 72 to 88 | ohm | module; edge to first chip | - | proposed |
| IMP-06 | CK pair: between chips, differential | 81 to 99 | 81 to 99 | ohm | module; bare trace without the chip load | - | proposed |
| IMP-07 | Length of the narrow part under a chip | ≤ 17 | ≤ 17 | ps | module; may leave its impedance window; 2.5 mm | - | proposed |

## Delay matching and length

Picoseconds decide. Millimetres are only a help, at 6.67 ps/mm (stripline, 169.5 ps per inch, the value AMD UG583 uses). The copper is the same at both speeds, so DLY-01 to DLY-11 have one value, set by DDR4-3200.

| Id | Quantity | 2400 | 3200 | Unit | Condition | Source | Status |
|---|---|---|---|---|---|---|---|
| DLY-01 | DQ and DM to DQS in one byte | ±5 | ±5 | ps | module share, edge contact to ball, chip package not counted; 0.75 mm | - | proposed |
| DLY-02 | DQS_t to DQS_c | ±1 | ±1 | ps | module share, edge contact to ball, chip package not counted; 0.15 mm | - | proposed |
| DLY-03 | CK_t to CK_c at each chip | ±1 | ±1 | ps | module share, edge contact to ball, chip package not counted; 0.15 mm | - | proposed |
| DLY-04 | Command, address, control to CK at each chip | ±4 | ±4 | ps | module share, edge contact to ball, chip package not counted; 0.6 mm; every chip is checked alone | - | proposed |
| DLY-05 | CK arrival minus DQS arrival at each chip | 0 to 1500 | 0 to 1500 | ps | module share, edge contact to ball, chip package not counted; DQS and CK entering the edge together | - | proposed |
| DLY-06 | Byte to byte | none | none | ps | no limit of its own: each byte is trained alone and DLY-05 bounds it | - | proposed |
| DLY-07 | DQ and DQS, edge to ball | ≤ 250 | ≤ 250 | ps | module; 37.5 mm | - | proposed |
| DLY-08 | Fly-by bus, edge to first chip | ≤ 500 | ≤ 500 | ps | module; 75 mm | - | proposed |
| DLY-09 | Fly-by bus, chip to next chip | ≤ 125 | ≤ 125 | ps | module; 18.7 mm | - | proposed |
| DLY-10 | Stub from the fly-by trace to a ball, via included | ≤ 17 | ≤ 17 | ps | module; 2.5 mm | - | proposed |
| DLY-11 | Last chip to termination resistor | ≤ 125 | ≤ 125 | ps | module; 18.7 mm | - | proposed |
| DLY-12-2400, DLY-12-3200 | tDQSS: DQS rising edge to CK rising edge, 1 tCK preamble | ±0.27 | ±0.27 | tCK | each of U1..U9; after write leveling | M8 p. 363 / 376 | sourced |
| DLY-13-2400, DLY-13-3200 | tDSS, tDSH: DQS falling edge to CK, setup and hold | ≥ 0.18 | ≥ 0.18 | tCK | each of U1..U9; after write leveling | M8 p. 363 / 376 | sourced |
| DLY-14-2400, DLY-14-3200 | tWLS, tWLH: write leveling setup and hold | ≥ 0.13 | ≥ 0.13 | tCK | each of U1..U9 | M8 p. 371 / 384 | sourced |

Write leveling is done by the host. Its range is a property of the host, and no DRAM sheet gives it. DLY-05 is our proposal for what the module may ask of it.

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
| DQ-10-2400, DQ-10-3200 | Eye height for a pass: mask plus 20 mV | ≥ 150 | ≥ 130 | mV | each of U1..U9; every DQ and DM; at the ball | - | proposed |
| DQ-11-2400, DQ-11-3200 | Eye width for a pass: mask plus 0.05 UI | ≥ 0.25 | ≥ 0.28 | UI | each of U1..U9; every DQ and DM; at the ball; the 0.05 UI is our judgement, no source | - | proposed |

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
| CK-02-2400, CK-02-3200 | Differential AC level, high and low (absolute value) | ≥ 200 | ≥ 180 | mV | each of U1..U9; at the ball | - | derived |
| CK-03-2400, CK-03-3200 | Single-ended VSEH above and VSEL below VDD/2 | ≥ 95 | ≥ 85 | mV | each of U1..U9; at the ball | M8 p. 274 | sourced |
| CK-04-2400 | tDVAC: time beyond the differential AC level of 200 mV | ≥ 120 | - | ps | each of U1..U9; at the ball; 120 ps covers every slew rate; the sheet allows less at lower ones, 80 ps up to 1 V/ns | M8 p. 273 | sourced |
| CK-04-3200 | tDVAC: time beyond the differential AC level of 180 mV | - | none | ps | each of U1..U9; at the ball; no public number (M8 p. 273 prints TBD); publish the value, no verdict | - | proposed |
| CK-05-2400, CK-05-3200 | Crossing point from VDD/2, full swing | ±120 | ±110 | mV | each of U1..U9; at the ball; VSEH at least 145 mV above VDD/2 | M8 p. 276 | sourced |
| CK-06-3200 | Crossing point from VDD/2, full swing | - | ±110 | mV | each of U1..U9; at the ball; VSEH at least 135 mV above VDD/2 (Micron prints 145 mV) | I8 p. 214 | sourced |
| CK-08-2400, CK-08-3200 | tCH, tCL: high and low pulse width, average | 0.48 to 0.52 | 0.48 to 0.52 | tCK | each of U1..U9; at the ball; host clock and module together | M8 p. 361 / 374 | sourced |
| CK-09-2400, CK-09-3200 | tCH, tCL: high and low pulse width, any single pulse | ≥ 0.45 | ≥ 0.45 | tCK | each of U1..U9; at the ball; host clock and module together | M8 p. 361 / 374 | sourced |
| CK-07-2400, CK-07-3200 | Crossing point, rule to apply | ±120 | ±110 | mV | each of U1..U9; at the ball; 2400: smaller of 120 mV and swing-25 mV; 3200: smaller of 110 mV and swing-30 mV; swing = VSEH-VDD/2 | - | proposed |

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
| CA-08-2400, CA-08-3200 | Setup and hold margin left after CA-03 and CA-04 | ≥ 16.7 | ≥ 12.5 | ps | each of U1..U9; at the ball; one clock phase for the whole module; 0.02 tCK | - | proposed |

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
| RD-06-2400, RD-06-3200 | Read eye height at the controller end | ≥ 150 | ≥ 130 | mV | every DQ of each of U1..U9 | - | proposed |
| RD-07-2400, RD-07-3200 | Read eye width at the controller end, DRAM output loss already taken off | ≥ 0.25 | ≥ 0.28 | UI | every DQ of each of U1..U9; holds the 0.05 UI of DQ-11, our judgement, no source | - | proposed |

## Jitter

| Id | Quantity | 2400 | 3200 | Unit | Condition | Source | Status |
|---|---|---|---|---|---|---|---|
| JIT-01-2400, JIT-01-3200 | Clock period jitter, total | ±42 | ±32 | ps | host clock; simulation input, not a judgement of the module | M8 p. 361 / 374 | sourced |
| JIT-02-2400, JIT-02-3200 | Clock period jitter, deterministic | ±21 | ±16 | ps | host clock; simulation input, not a judgement of the module | M8 p. 361 / 374 | sourced |
| JIT-03-2400, JIT-03-3200 | Cycle to cycle jitter, total | ≤ 83 | ≤ 62 | ps | host clock; simulation input, not a judgement of the module | M8 p. 361 / 374 | sourced |
| JIT-04-3200 | Cycle to cycle jitter while the DLL locks | - | ≤ 62 | ps | host clock; simulation input, not a judgement of the module | M8 p. 374 | sourced |
| JIT-05-3200 | Cycle to cycle jitter while the DLL locks | - | ≤ 50 | ps | host clock; simulation input, not a judgement of the module; differs from JIT-04 | I8 p. 264 | sourced |
| JIT-06-2400, JIT-06-3200 | Jitter put on the clock in every command/address run | ±42 | ±32 | ps | total period jitter of JIT-01 | - | proposed |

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
| PWR-09 | VDD/VDDQ: host share, slow error at the edge | ±18 | ±18 | mV | assumed, not controlled by the module; 1.5 % | - | proposed |
| PWR-10 | VDD/VDDQ: DC drop edge to ball, supply and ground added | ≤ 12 | ≤ 12 | mV | each of U1..U9; at the balls; 1 %; at the current of PWR-16 | - | proposed |
| PWR-11 | VDD/VDDQ: noise above 250 kHz | ±30 | ±30 | mV | each of U1..U9; at the balls | - | proposed |
| PWR-12 | VPP: DC drop edge to ball | ≤ 12.5 | ≤ 12.5 | mV | each of U1..U9; at the balls; at the current of PWR-17; host share 37.5 mV | - | proposed |
| PWR-13 | VPP: noise above 250 kHz | ±75 | ±75 | mV | each of U1..U9; at the balls | - | proposed |
| PWR-14 | VTT noise above 250 kHz | ±20 | ±20 | mV | at the termination resistors | - | proposed |
| PWR-15 | VDDSPD noise | 2.25 to 3.6 | 2.25 to 3.6 | V | at the SPD device; inside PWR-08, no limit of its own | - | proposed |
| PWR-16-2400, PWR-16-3200 | VDD/VDDQ load current for PWR-10, nine chips | ≥ 3.99 | ≥ 5.11 | A | write burst plus half of the data termination; 3200 extrapolated | - | proposed |
| PWR-17 | VPP load current for PWR-12, nine chips | ≥ 0.51 | ≥ 0.51 | A | highest public data sheet | - | proposed |

PWR-03 is not extra room. The noise may use ±60 mV only while the voltage stays inside PWR-01. At 1.20 V the whole room is 60 mV, and it also has to hold the host's error and the drop on the board.

The makers draw the line between DC and AC at different places: 250 kHz in M8 p. 256, a 20 MHz bandwidth in I8 p. 203. We propose 250 kHz, because it counts more as noise.

## Target impedance of the supply

| Id | Quantity | 2400 | 3200 | Unit | Condition | Source | Status |
|---|---|---|---|---|---|---|---|
| PDN-01-2400, PDN-01-3200 | VDD/VDDQ current step, nine chips | ≥ 3.38 | ≥ 4.25 | A | write burst minus standby plus data termination, highest public data sheet; 3200 extrapolated; the supply must carry at least this | - | proposed |
| PDN-02-2400, PDN-02-3200 | VDD/VDDQ impedance seen from all nine chips together | ≤ 8.9 | ≤ 7.1 | mohm | 250 kHz to 50 MHz; the 50 MHz end is our judgement, no source | - | proposed |
| PDN-03-2400, PDN-03-3200 | VDD/VDDQ impedance seen from one chip | ≤ 80 | ≤ 64 | mohm | each of U1..U9; 250 kHz to 50 MHz; the 50 MHz end is our judgement, no source | - | proposed |
| PDN-04 | VPP impedance seen from all nine chips together | ≤ 160 | ≤ 160 | mohm | 250 kHz to 50 MHz; the 50 MHz end is our judgement, no source | - | proposed |

## Temperature and refresh

| Id | Quantity | 2400 | 3200 | Unit | Condition | Source | Status |
|---|---|---|---|---|---|---|---|
| TMP-01 | Case temperature, normal | 0 to 85 | 0 to 85 | degC | built module; centre of each DRAM | MU p. 15 | sourced |
| TMP-02 | Case temperature, extended | 85 to 95 | 85 to 95 | degC | what such chips allow, only with TMP-04; release B does not claim it, see TMP-05 | MU p. 15 | sourced |
| TMP-03 | Average refresh interval up to 85 degC | ≤ 7.8 | ≤ 7.8 | us | each DRAM | M8 p. 360 | sourced |
| TMP-04 | Average refresh interval above 85 up to 95 degC | ≤ 3.9 | ≤ 3.9 | us | each DRAM | M8 p. 360 | sourced |
| TMP-05 | Highest case temperature claimed for release B | ≤ 85 | ≤ 85 | degC | the simulation and the tests stop here | - | proposed |

## Tests of the built module (release B)

| Id | Quantity | 2400 | 3200 | Unit | Condition | Source | Status |
|---|---|---|---|---|---|---|---|
| TST-01 | Modules tested | ≥ 3 | ≥ 3 | modules | release B; all from the published files | - | proposed |
| TST-02 | Platforms | ≥ 2 | ≥ 2 | platforms | one Intel and one AMD main board; with U9 fitted one must report ECC errors | - | proposed |
| TST-03 | Hours at room temperature, 1.20 V | ≥ 48 | ≥ 48 | h | each module; split over the platforms | - | proposed |
| TST-04 | Hours at 80 to 85 degC case, 1.20 V | ≥ 24 | ≥ 24 | h | each module | - | proposed |
| TST-05 | Hours at 1.14 V measured on the module | ≥ 12 | ≥ 12 | h | each module | - | proposed |
| TST-06 | Hours at 1.26 V measured on the module | ≥ 12 | ≥ 12 | h | each module | - | proposed |
| TST-07 | Full passes of Memtest86+ in every block above | ≥ 4 | ≥ 4 | passes | each module; the longer of hours and passes counts | - | proposed |
| TST-08 | Errors | 0 | 0 | errors | all modules, all blocks; a corrected ECC error counts | - | proposed |
| TST-09 | Cold starts | ≥ 50 | ≥ 50 | starts | each module; power off at least 10 s | - | proposed |
| TST-10 | Failed or slower starts | 0 | 0 | starts | all modules; a start at another speed counts | - | proposed |
| TST-11 | Data rate of the test | 2400 | 2400 | MT/s | all blocks; DDR4-3200 runs are published but decide nothing in release B | - | proposed |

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

**Current step.** Nine chips go from standby (IDD2N) to writing (IDD4W) at the same time. Public x8 numbers differ by more than four times:

| Sheet, x8 | Speed | IDD4W − IDD2N | Step per chip |
|---|---|---|---|
| Micron 8Gb, die R (M8 p. 340-341) | 3200 | 106 − 38 | 68 mA |
| Nanya 8Gb C-die (p. 265) | 3200 | 253 − 65 | 188 mA |
| ISSI 8Gb (I8 p. 252) | 2400 | 385 − 126 | 259 mA |
| ISSI 8Gb (I8 p. 252) | 2933 | 468 − 145 | 323 mA |
| ISSI, straight line continued | 3200 | 509.6 − 154.5 | 355 mA |

ISSI has no 3200 column. The last line continues its 2400 and 2933 values: 468 + 83 × 267 / 533 = 509.6 mA, and 145 + 19 × 267 / 533 = 154.5 mA.

While writing, the chip's data termination also draws from VDDQ. We add that current on top. If a maker's IDD4W already holds a part of it, our step is too high, which is the safe side. With all eight DQ low it is 8 × 1.2 V / (34 + 48) ohm = 117 mA per chip. 34 ohm (driver) and 48 ohm (termination) are our assumption.

- 2400: 9 × (259 + 117) mA = 3.38 A, and 30 mV / 3.38 A = 8.9 mohm. One chip: 30 / 0.376 = 80 mohm.
- 3200: 9 × (355 + 117) mA = 4.25 A, and 30 mV / 4.25 A = 7.1 mohm. One chip: 30 / 0.472 = 64 mohm.
- Without the termination current it would be 12.9 and 9.4 mohm.
- VPP: ISSI IPP7 − IPP3N = 57 − 5 = 52 mA (I8 p. 252). 9 × 52 mA = 0.468 A, and 75 mV / 0.468 A = 160 mohm.

**Steady current and DC drop.** For the average, half of the DQ bits are low, so the termination counts half (58.5 mA).

- 2400: 9 × (385 + 58.5) mA = 3.99 A. 12 mV / 3.99 A = 3.0 mohm from edge to ball, supply and ground added.
- 3200: 9 × (509.6 + 58.5) mA = 5.11 A. 12 mV / 5.11 A = 2.3 mohm.
- VPP: 9 × 57 mA = 0.51 A. 12.5 mV / 0.51 A = 24 mohm.

2.3 mohm is a hard target for a thin board. The first supply simulation will show whether the split has to change.

**Test time and bit error rate.** With no error in N bits, the error rate is below 3 / N with 95 % confidence. DDR4-2400 on 64 lines moves 153.6 Gbit/s. We assume the test keeps the bus busy half the time: 76.8 Gbit/s. To show 1e-16 we need 3e16 bits, which is 108.5 hours. Three modules for 96 hours each give 288 hours, 8.0e16 bits, and a bound of 3.8e-17 over all lines and modules together. This does not show 1e-16 for one single line.

**Modules and starts.** Three good modules out of three only show that at most 63.2 % of such modules are bad (1 − 0.05^(1/3) = 0.632, 95 % confidence). 150 good starts out of 150 show a failure rate below 2 % (3 / 150).

## Proposed, waiting for a decision

Every row with the status "proposed" is listed here with its reason. We found no public page that gives impedance, matching or test hours for a UDIMM itself. The JEDEC module design documents were not opened. Board guides speak of memory on a main board, or of the main board's half of the path. They don't bind a module.

What the guides say:

| Guide | About | Impedance, single / differential | DQ to DQS | Pair | Command/address to CK |
|---|---|---|---|---|---|
| AMD UG583 v1.29 | FPGA main board | 39-50 / 66-95 ohm, mostly with ±10 % | ±10 ps | 2 ps | ±8 ps |
| TI SPRAD06C p. 5, 12, 19-21 | processor board, up to 1600 MT/s | 40 / 80 ohm, ±10 % | 2 ps | 0.4 ps (CK total 0.8 ps) | 4 ps |
| Winbond DDR4 layout guide p. 7, 12-13 | one controller, one x16 chip, example at 3200 | 50-60 / 100-120 ohm, ±10 % | ±10 ps | 1 ps | ±25 ps |

### Simulation setup

- **SET-01** The easiest honest case: one module alone. Two modules on a channel are not claimed.
- **SET-02** Both ends are a judgement. 200 ps (30 mm) stands for a socket close to the processor, 700 ps (105 mm) for one far away. UG583 lets an FPGA board be longer: 1017 ps for data and 1212 ps (x1) or 1296 ps (x2) for command/address. We read those as the length up to the socket. So a pass here says nothing about boards longer than 700 ps.
- **SET-03** Three chip corners, three board corners and two main-board traces: 18 runs. ±10 % is the tolerance of all three guides.
- **SET-04** The ninth chip changes the load on the bus, so both builds are separate designs.
- **SET-05** Real hosts choose these settings by training. One published set stops a different setting being picked for each failing chip.
- **SET-06, SET-10** One million bits is a judgement: long enough for the slow part of the signal. The rest is extrapolated.
- **SET-07** The rate Micron and ISSI name for the mask. ISSI p. 273 names the dual-Dirac method.
- **SET-08** No public number for a desktop host. **0.10 UI rests on judgement alone.**
- **SET-09** 1N is harder than 2N. A module that passes 1N is not tied to one host setting. Nine loads at 3200 may fail it. Then the failure is published and the question comes back.

### Impedance

- **IMP-01, IMP-02, IMP-03, IMP-05** 40 and 80 ohm are TI's values and lie close to UG583's main section for chips on the board (39 ohm, and 76 ohm for DQS and CK). Towards a socket UG583 uses 66 ohm for DQS. Winbond's 50-60 ohm is for one chip without a socket.
- **IMP-04, IMP-06** 45-55 and 81-99 ohm come from the loading arithmetic above. UG583 also uses 90 ohm for the clock between chips, against 76 ohm before them. We saw no such pair of numbers for command/address.
- **IMP-07** UG583 allows 0.1 inch for the narrow part under a chip: 2.5 mm, 17 ps.

### Delay matching and length

- **DLY-01** Half of the ±10 ps that UG583 and Winbond give for the whole path to a chip on the board. The main board needs the other half. UG583 also gives ±10 ps for boards with a socket. A main board that uses all of it, plus our ±5 ps, comes to ±15 ps.
- **DLY-02, DLY-03** Winbond's value. TI asks for less, UG583 allows 2 ps.
- **DLY-04** Half of UG583's ±8 ps, for the same reason as DLY-01. TI gives 4 ps for the whole path.
- **DLY-05** UG583 allows the clock to arrive −149 to 1796 ps after DQS, and ±150 ps on the main board up to the socket. That leaves 1 to 1646 ps. We take 0 to 1500 ps.
- **DLY-06** TI p. 21 says matching between bytes is neither needed nor recommended. The values are still published.
- **DLY-07** Chips stand close to the edge. A quarter of the 1017 ps that UG583 allows for data is enough.
- **DLY-08** TI's 500 ps for the same section.
- **DLY-09** TI's 125 ps. UG583's 0.75 inch is 127 ps.
- **DLY-10** TI's 17 ps. UG583's 0.1 inch is also 17 ps.
- **DLY-11** TI gives 75 ps as typical, UG583 up to 1 inch (170 ps). 125 ps lies between and equals DLY-09.

### Margins

- **DQ-10, DQ-11** The model is never exact, so a pass needs more than the bare mask. Height: VREFDQ moves in steps of up to 0.8 % of VDDQ (half a step is 4.8 mV) and is set to ±0.15 % (1.8 mV). That is 6.6 mV on each side, 13 mV in all. We round up to 20 mV. Width: **0.05 UI rests on judgement alone.**
- **CK-04-3200** The sheet gives the time only for the 200 mV level of the slower speeds. We publish the value and give no verdict, because any number would be invented.
- **CK-07** Micron and ISSI differ at 3200 (CK-05, CK-06). The rule takes the stricter result everywhere.
- **CA-08** The same idea as DQ-11. The host can move the clock for the whole module but not for one chip, so all chips are judged with one clock phase.
- **RD-06, RD-07** No public page says what a desktop controller needs. We use the write limits in the other direction. An ideal model hides the chip's own loss, so 1 − 0.72 = 0.28 UI (RD-03) is taken off first.
- **JIT-06** The worst clock the chip allows. The two sheets differ only for jitter while the DLL locks (62 and 50 ps). That row doesn't judge the module.

### Supply

- **PWR-09 to PWR-11** Half of the 60 mV goes to noise, a fifth to the board, the rest to the host. The split is a judgement. The host share is an assumption nobody on the module can check.
- **PWR-12, PWR-13** The same idea for VPP.
- **PWR-16, PWR-17** A drop means nothing without a current. We take the highest public one.
- **PWR-14** No source for VTT noise. 20 mV is the extra room MU p. 14 gives VTT beyond VREFCA.
- **PWR-15** No source for VDDSPD noise.
- **PDN-01** The highest public current, so that any chip that fits the footprint may be used, plus the data termination. IDD is an average over time. Using it as a step is an assumption.
- **PDN-02 to PDN-04** Budget divided by step. 250 kHz is Micron's line between DC and noise. We expect the package and the die to decide above about 50 MHz, not the board. **50 MHz rests on judgement alone.**

### Temperature and tests

- **TMP-05** Micron's and SK hynix's module sheets allow up to 95 °C with doubled refresh, and Micron's chip sheet up to 105 °C (M8 p. 255). Our simulation and tests stop at 85 °C, so we claim no more.
- **TST-01** One module can be luck. Three is the smallest number that shows a repeat, not a yield.
- **TST-02** Two memory controllers from different makers.
- **TST-03 to TST-06** 96 hours per module, chosen so that three modules pass the 108.5 hours calculated above. For comparison: Advantech advertises a 48-hour burn-in for its SQRAM modules. That is a product page, not a test standard.
- **TST-07** The Memtest86+ README recommends no number of passes. MemTest86, a different program, runs 4 by default, calls one pass enough for constant errors and advises longer runs for rare ones.
- **TST-08, TST-10** Any error needs an explanation before a release.
- **TST-09** 50 starts on 3 modules give the 2 % bound above.
- **TST-11** Decided on 1 January 2027: the first module runs at DDR4-2400.

The simulation has a 0 °C corner, but the tests have none. A cold test needs a climate chamber. Until somebody runs it, no claim is made below room temperature.

## What these limits don't prove

- A simulated pass shows that the model passes with the named models, host and settings. It doesn't show that a built module works, or that it works in every computer.
- The main board, socket and host in the simulation are assumptions. None of them is on the module.
- The current step is the weakest number here. IDD is an average over time, and the 3200 value is extrapolated. A real step can be faster or larger.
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
| | Nanya, DDR4 8Gb C-die, Version 2.8 03/2025 (used only to compare currents) | [UTTC](https://uttc.com.tw/wp-content/uploads/2025/12/8Gb_DDR4_C_Die_component_Datasheet.pdf) | c1058fda641b4d55 |
| | Samsung, 288-pin ECC UDIMM based on 8Gb B-die, Rev. 1.1 Apr. 2018 | [Samsung](https://download.semiconductor.samsung.com/resources/data-sheet/ECC_DDR4_8Gb_B_die_Unbuffered_DIMM_Rev1.1_Apr.18.pdf) | f1e0128acdb19d9c |
| | TI, AM62x, AM62Lx DDR Board Design and Layout Guidelines, SPRAD06C, March 2025 | [TI](https://www.ti.com/lit/pdf/sprad06) | cfb8615c463d79ce |
| | Winbond, DDR4 PCB Layout Guide, rev. 1.0, 8 Oct. 2019 | [Winbond](https://www.winbond.com/resource-files/Winbond%20DDR4%20Layout%20Guide%20ver%201_0.pdf) | 4bf4b12d4522e402 |
| | AMD, UG583 UltraScale Architecture PCB Design, v1.29, 23 Dec. 2025 | [data signals, chips on the board](https://docs.amd.com/r/en-US/ug583-ultrascale-pcb-design/DDR4-SDRAM-Data-Signals-Point-to-Point-for-Fly-by-and-Clamshell-Configurations), [clock](https://docs.amd.com/r/en-US/ug583-ultrascale-pcb-design/DDR4-SDRAM-Clock-Fly-By-and-Clamshell-Termination), [routing limits, chips on the board](https://docs.amd.com/r/en-US/ug583-ultrascale-pcb-design/DDR4-SDRAM-Routing-Constraints), [routing limits, DIMM](https://docs.amd.com/r/en-US/ug583-ultrascale-pcb-design/DDR4-UDIMM/RDIMM/SODIMM/LRDIMM-Routing-Constraints), [data signals, DIMM](https://docs.amd.com/r/en-US/ug583-ultrascale-pcb-design/DDR3/DDR4-DIMM-Data-DQ-and-DQS-Routing) (the pages need JavaScript) | web page |
| | PassMark, MemTest86, "Execution Time" | [memtest86.com](https://www.memtest86.com/tech_execution-time.html) | web page |
| | Memtest86+, README | [GitHub](https://raw.githubusercontent.com/memtest86plus/memtest86plus/main/README.md) | web page |
| | Advantech, SQRAM product page | [Advantech](https://www.advantech.com/en/embedded-boards-design-in-services/ssd-dram/sq-ram) | web page |
