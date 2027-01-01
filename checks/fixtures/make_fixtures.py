# SPDX-License-Identifier: Apache-2.0
"""Write the KiCad 10 test circuits: one good sheet, and five that differ from it by exactly one fault.

  python checks/fixtures/make_fixtures.py          write the six sheets
  python checks/fixtures/make_fixtures.py --check  write nothing; fail if a committed sheet would change

These sheets are TEST CIRCUITS for the checker. They are not the module design, and the values of their parts
are invented. The nets of the card edge and of the one DRAM are taken from the reference tables. So the good
sheet agrees with the reference because it was made from it: that it passes shows that the chain from
KiCad to the checker works, and says nothing about whether the reference is right.

Every pin has a global label on its end, or a no-connect mark. There are no wires, so one label is one fact.
A net with a single pin, such as DQ8 (only U1 of nine DRAMs is here), has both: the label gives the net its
name, and the mark tells KiCad that the single pin is meant.
"""
import csv
import json
import pathlib
import sys
import uuid
from collections import Counter

HERE = pathlib.Path(__file__).resolve().parent
REFERENCE = HERE.parent.parent / "reference"
SHEET = "fixture.kicad_sch"
# The project file switches off one ERC message: that the library of the symbols is not installed. They exist
# only inside the sheet. All other messages stay at the setting of KiCad.
PROJECT = "fixture.kicad_pro"
PROJECT_TEXT = json.dumps({"erc": {"rule_severities": {"lib_symbol_issues": "ignore"}},
                           "meta": {"filename": PROJECT, "version": 3}}, indent=2) + "\n"
GRID = 2.54

# Nets of the DRAM balls in this circuit, where the net does not have the name of the ball's function.
# U1 is byte 0. The data lines are in straight order here; the unit tests cover the swaps.
BALL_NET = {"VDDQ": "VDD", "VSSQ": "VSS", "CK_t": "CK0_t", "CK_c": "CK0_c", "CKE": "CKE0", "CS_n": "CS0_n",
            "ODT": "ODT0", "ZQ": "ZQ_U1", "TEN": "VSS"}
# The data lines go through a series resistor each, so the ball is on a net of its own: {ball function: edge net}
SERIES = {f"DQ{i}": f"DQ{i}" for i in range(8)} | {"DQS_t": "DQS0_t", "DQS_c": "DQS0_c", "DM_n": "DM0_n"}
BALL_NET |= {function: f"U1_{function}" for function in SERIES}

# Reference, value, the nets of its two pins. The numbers belong to rules.json in this folder.
PARTS = [
    ("R1", "51", "A0", "VTT"),
    ("R2", "51R", "A1", "VTT"),
    ("R3", "51", "BG0", "VTT"),
    ("R4", "75", "CK0_t", "CK0_MID"),
    ("R5", "75", "CK0_c", "CK0_MID"),
    ("R6", "300", "ZQ_U1", "VSS"),
    ("C1", "150n", "CK0_MID", "VDD"),
    ("C2", "150n", "VDD", "VSS"),
    ("C3", "0.15uF", "VDD", "VSS"),
    ("C4", "3u3", "VPP", "VSS"),
    ("R22", "0", "EVENT_n", "U10_EVENT"),
    ("R23", "0", "U10_EVENT", "VSS"),       # the other option: see NOT_FITTED
    *((f"R{n}", "20", net, BALL_NET[function]) for n, (function, net) in enumerate(SERIES.items(), 11)),
]

# The build with a temperature sensor: R22 is fitted and R23 is not. Without a sensor it is the other way round.
NOT_FITTED = {"R23"}
# A small memory with a sensor, as on a module. Pad 9 is the metal under the package.
U10 = {"1": "SA0", "2": "SA1", "3": "SA2", "4": "VSS", "5": "SDA", "6": "SCL", "7": "U10_EVENT", "8": "VDDSPD", "9": "VSS"}

# The faults: one change to the good circuit each.
MOVE_PAD = {"wrong-pin": ("239", "VDD"),       # the fault of version 1: this pad must be VSS
            "open-pin-on-vdd": ("1", "VDD")}   # "12V, NC": nothing may be connected
LEAVE_OUT = {"missing-termination": "R2", "missing-capacitor": "C3"}
PUT_IN = {"supplies-joined": ("R24", "0", "VDD", "VPP")}     # a 0 ohm resistor that no rule asks for
CASES = ["good", *MOVE_PAD, *LEAVE_OUT, *PUT_IN]


def uid(name):
    """The same name always gives the same UUID, so a new run does not change the files."""
    return uuid.uuid5(uuid.NAMESPACE_URL, "ddr4-udimm-test-circuit/" + name)


def text_at(x, y, size=1.27, extra=""):
    return f"(at {x:g} {y:g} 0) (effects (font (size {size} {size})){extra})"


def library_symbol(name, pins, half_width):
    """pins: [(number, x, y, angle)] with y up, as in the symbol editor. The pin name is only its number."""
    ys = [y for _, _, y, _ in pins]
    top, bottom = max(ys) + GRID, min(ys) - GRID
    out = [f'\t\t(symbol "Test:{name}" (exclude_from_sim no) (in_bom yes) (on_board yes)']
    for key, value in (("Reference", name[0]), ("Value", name), ("Footprint", ""), ("Datasheet", "")):
        out.append(f'\t\t\t(property "{key}" "{value}" {text_at(0, top, extra=" (hide yes)")})')
    out.append(f'\t\t\t(symbol "{name}_0_1" (rectangle (start {-half_width:g} {top:g}) (end {half_width:g} {bottom:g})'
               f' (stroke (width 0.254) (type default)) (fill (type none))))')
    out.append(f'\t\t\t(symbol "{name}_1_1"')
    font = "(effects (font (size 1.27 1.27)))"
    for number, x, y, angle in pins:
        out.append(f'\t\t\t\t(pin passive line (at {x:g} {y:g} {angle}) (length {GRID})'
                   f' (name "{number}" {font}) (number "{number}" {font}))')
    return "\n".join([*out, "\t\t\t)", "\t\t)"])


def two_sides(numbers):
    """Pins in two columns: the first half on the left, the second half on the right, from the top down."""
    half = (len(numbers) + 1) // 2
    x = 6 * GRID
    return [(n, -x if i < half else x, -GRID * (i % half), 0 if i < half else 180) for i, n in enumerate(numbers)]


def placed(root, name, ref, value, x, y, pins, nets, single, fitted=True):
    """A symbol at x, y and, on the end of each pin, its label or its no-connect mark. On a sheet y is down."""
    out = [f'\t(symbol (lib_id "Test:{name}") (at {x:g} {y:g} 0) (unit 1) (exclude_from_sim no) (in_bom yes)'
           f' (on_board yes) (dnp {"no" if fitted else "yes"}) (uuid "{uid(ref)}")',
           f'\t\t(property "Reference" "{ref}" {text_at(x, y - 3 * GRID)})',
           f'\t\t(property "Value" "{value}" {text_at(x, y - 2 * GRID)})',
           f'\t\t(property "Footprint" "" {text_at(x, y, extra=" (hide yes)")})',
           f'\t\t(property "Datasheet" "" {text_at(x, y, extra=" (hide yes)")})',
           f'\t\t(instances (project "fixture" (path "/{root}" (reference "{ref}") (unit 1))))', "\t)"]
    for number, px, py, _ in pins:
        net, where = nets[number], f"(at {x + px:g} {y - py:g}"
        if net is None or net in single:
            out.append(f'\t(no_connect {where}) (uuid "{uid(f"{ref}.{number}.nc")}"))')
        if net is not None:
            left = px < 0
            out.append(f'\t(global_label "{net}" (shape passive) {where} {180 if left else 0}) (effects (font (size 1.27'
                       f' 1.27)) (justify {"right" if left else "left"})) (uuid "{uid(f"{ref}.{number}")}"))')
    return "\n".join(out)


def read(path, key, column):
    with open(path, encoding="utf-8", newline="") as f:
        return {r[key]: r[column] for r in csv.DictReader(f)}


def circuit(case, edge_csv, balls_csv):
    """One test circuit as data: {pad: net} of J1, {ball: net} of U1 (None = unconnected), and the other parts."""
    with open(HERE / "rules.json", encoding="utf-8") as f:
        unused = json.load(f)["unused_edge_nets"]["nets"]
    edge = {pad: None if net in ("NC", "12V, NC", "RFU", *unused) or net.startswith("TDQS") else net
            for pad, net in read(edge_csv, "pin", "net").items()}
    balls = {ball: None if f in ("NC", "RFU", "TDQS_c") else BALL_NET.get(f, f)
             for ball, f in read(balls_csv, "ball", "function").items()}
    if case in MOVE_PAD:
        pad, net = MOVE_PAD[case]
        edge[pad] = net
    return edge, balls, [p for p in PARTS if p[0] != LEAVE_OUT.get(case)] + ([PUT_IN[case]] if case in PUT_IN else [])


def sheet(case, edge_csv, balls_csv):
    """The text of one test circuit."""
    edge, balls, parts = circuit(case, edge_csv, balls_csv)
    good_edge, good_balls, good_parts = circuit("good", edge_csv, balls_csv)
    count = Counter([*good_edge.values(), *good_balls.values(), *U10.values(), *(net for p in good_parts for net in p[2:])])
    single = {net for net, n in count.items() if n == 1}    # of the good circuit, so a fault changes no mark

    root = uid("root")
    j1, u1, u10 = two_sides(list(edge)), two_sides(list(balls)), two_sides(list(U10))
    small = [("1", -3 * GRID, 0, 0), ("2", 3 * GRID, 0, 180)]
    out = [f'(kicad_sch (version 20260306) (generator "make_fixtures") (generator_version "10.0") (uuid "{root}")',
           '\t(paper "A1")',
           '\t(title_block (title "TEST CIRCUIT - NOT THE MODULE DESIGN")',
           '\t\t(comment 1 "SPDX-License-Identifier: Apache-2.0")',
           '\t\t(comment 2 "Made by checks/fixtures/make_fixtures.py. Do not edit.")',
           '\t)',
           '\t(lib_symbols',
           library_symbol("J_EDGE_288", j1, 5 * GRID),
           library_symbol("U_DRAM_78", u1, 5 * GRID),
           library_symbol("U_SPD_9", u10, 5 * GRID),
           library_symbol("R_2PIN", small, 2 * GRID),
           library_symbol("C_2PIN", small, 2 * GRID),
           '\t)',
           f'\t(text "TEST CIRCUIT - NOT THE MODULE DESIGN\\nPart values are invented for the test of the checker."'
           f' (exclude_from_sim no) {text_at(300 * 1.27, 20 * 1.27, 5)} (uuid "{uid("text")}"))',
           placed(root, "J_EDGE_288", "J1", "TEST_EDGE", 40 * GRID, 20 * GRID, j1, edge, single),
           placed(root, "U_DRAM_78", "U1", "TEST_DRAM", 100 * GRID, 20 * GRID, u1, balls, single),
           placed(root, "U_SPD_9", "U10", "TEST_SPD", 100 * GRID, 80 * GRID, u10, U10, single)]
    places = [p[0] for p in [*PARTS, *PUT_IN.values()]]
    for ref, value, a, b in parts:
        row = places.index(ref)         # a part keeps its place when another one is left out
        out.append(placed(root, f"{ref[0]}_2PIN", ref, value, 160 * GRID, (20 + 8 * row) * GRID, small,
                          {"1": a, "2": b}, single, ref not in NOT_FITTED))
    out += ['\t(sheet_instances (path "/" (page "1")))', "\t(embedded_fonts no)", ")"]
    return "\n".join(out) + "\n"


def main():
    changed = []
    for case in CASES:
        text = sheet(case, REFERENCE / "edge_pins.csv", REFERENCE / "dram_balls_x8.csv")
        for name, content in ((SHEET, text), (PROJECT, PROJECT_TEXT)):
            path = HERE / case / name
            if "--check" in sys.argv:
                if not path.exists() or path.read_bytes() != content.encode():
                    changed.append(f"{case}/{name}")
            else:
                path.parent.mkdir(exist_ok=True)
                path.write_bytes(content.encode())
    for name in changed:
        print(f"{name} is not what make_fixtures.py gives")
    if not changed:
        print(f"{len(CASES)} test circuits are what make_fixtures.py gives")
    return 1 if changed else 0


if __name__ == "__main__":
    sys.exit(main())
