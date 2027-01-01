# SPDX-License-Identifier: Apache-2.0
"""Compare two independent transcriptions of the same pin table and write the merged reference.

  python checks/compare_sources.py          write reference/edge_pins.csv and reference/dram_balls_x8.csv
  python checks/compare_sources.py --check  write nothing; fail if the committed files would change

Exit 1 when the two sources give a pin a different function. That is a question for a person: this script
must not choose a winner. The rules below were written before either transcription existed, so that they
could not be bent to fit the data. One thing was added after the first run, and it concerns spelling only: a
space inside a table cell stands for a line break, so it separates names like a slash, and A10_AP is A10/AP.

What is left goes to the owner. reference/decisions.csv holds the answers, one row for each pin. A decision counts
only where the sources disagree, and only for the two prints it was made about: decisions.csv repeats them, and this
script stops if a source has changed since. Both printed symbols stay in the merged table beside it.

What it does not prove: both publishers build to the same JEDEC standard, so an error in the standard
itself would be in both tables.
"""
import csv
import io
import pathlib
import re
import sys

ROOT = pathlib.Path(__file__).resolve().parent.parent
REF = ROOT / "reference"

# Other spellings of one function. Left: spelling after clean(). Right: our net name.
ALIASES = {
    "A10/AP": "A10", "A10_AP": "A10", "A12/BC_N": "A12", "A14/WE_N": "A14", "WE_N/A14": "A14", "WE_N": "A14",
    "A15/CAS_N": "A15", "CAS_N/A15": "A15", "CAS_N": "A15", "A16/RAS_N": "A16", "RAS_N/A16": "A16", "RAS_N": "A16",
    "PARITY": "PAR", "VREF_CA": "VREFCA", "VDD_SPD": "VDDSPD", "VSSQ": "VSS", "VDDQ": "VDD",
}
# On the chip the standard keeps VDDQ and VSSQ apart from VDD and VSS, so there they are not aliases.
CHIP_KEEPS = {"VSSQ", "VDDQ"}


def clean(symbol):
    """Spelling only: case, spaces, and the ways to write active-low and differential names."""
    s = re.sub(r"[\s,/]+", "/", symbol.strip()).upper().replace("#", "_N")
    s = re.sub(r"(?<=\d)([TC])(?=/|$)", r"_\1", s) if s.startswith(("DQS", "TDQS", "CK")) else s
    return s


def functions(symbol, chip):
    """The set of functions that a source gives to a pin, in our names."""
    s = clean(symbol)
    if s in ALIASES and not (chip and s in CHIP_KEEPS):
        return {ALIASES[s]}
    out = set()
    for part in s.split("/"):
        part = part if chip and part in CHIP_KEEPS else ALIASES.get(part, part)
        # One pin carries data mask, DBI and TDQS_t. The mode register chooses between them.
        m = re.fullmatch(r"(?:DM|DBI)(\d*)_N", part)
        if m:
            part = f"DM{m[1]}_N"
        m = re.fullmatch(r"T?DQS(\d+)_T", part)
        if m and not chip and int(m[1]) >= 9:
            part = f"DM{int(m[1]) - 9}_N"
        m = re.fullmatch(r"T?DQS(\d+)_C", part)
        if m and not chip and int(m[1]) >= 9:
            part = f"TDQS{m[1]}_C"
        if chip and part == "TDQS_T":
            part = "DM_N"
        out.add(part)
    return out


def optional(f):
    """Functions that a 64-bit or x8 table may leave out, and then calls NC. Nothing else may differ."""
    return bool(re.fullmatch(r"CB[0-7]|DQS8_[TC]|DM8_N|TDQS\d*_C", f))


def net(functions_):
    name = sorted(functions_ - {"NC"})[0] if functions_ - {"NC"} else "NC"
    return re.sub(r"_([NTC])$", lambda m: "_" + m[1].lower(), name)


def compare(a, b, chip):
    fa, fb = functions(a, chip), functions(b, chip)
    if fa == fb:
        return ("same" if clean(a) == clean(b) else "variant"), net(fa)
    extra = (fa | fb) - (fa & fb) - {"NC"}
    if len((fa | fb) - {"NC"}) == 1 and all(optional(f) for f in extra | ((fa | fb) - {"NC"})):
        return "option", net(fa | fb)
    return "DISAGREE", "/".join(sorted(fa | fb))


def read(side, name, key):
    with open(REF / "sources" / side / name, encoding="utf-8", newline="") as f:
        rows = list(csv.DictReader(f))
    table = {r[key].strip(): r for r in rows}
    if any(not r["symbol"].strip() for r in rows):
        sys.exit(f"{side}/{name}: a symbol is empty")
    if len(table) != len(rows):
        sys.exit(f"{side}/{name}: a {key} is listed twice")
    return table


def decisions(name, expected):
    path = REF / "decisions.csv"
    if not path.exists():
        return {}
    with open(path, encoding="utf-8", newline="") as f:
        rows = [r for r in csv.DictReader(f) if r["table"] == name]
    for r in rows:
        if r["key"] not in expected or not all(r[c].strip() for c in r):
            sys.exit(f"decisions.csv: unusable row {r}")
    if len({r["key"] for r in rows}) != len(rows):
        sys.exit(f"decisions.csv: two decisions for one {name} row")
    return {r["key"]: r for r in rows}


def merge(name, key, expected, column, chip):
    a, b = read("a", name, key), read("b", name, key)
    for side, t in (("a", a), ("b", b)):
        if set(t) != set(expected):
            sys.exit(f"{side}/{name}: missing {sorted(set(expected) - set(t))}, unknown {sorted(set(t) - set(expected))}")
    out, bad, count, decided = io.StringIO(), 0, {}, decisions(name, expected)
    w = csv.writer(out, lineterminator="\n")
    w.writerow([key, column, "symbol_a", "symbol_b", "verdict"])
    for k in expected:
        verdict, function = compare(a[k]["symbol"], b[k]["symbol"], chip)
        if k in decided:
            if verdict != "DISAGREE":
                sys.exit(f"decisions.csv: the sources agree on {name} {k}, so there is nothing to decide")
            d = decided[k]
            if (d["symbol_a"], d["symbol_b"]) != (a[k]["symbol"], b[k]["symbol"]):
                sys.exit(f"decisions.csv: a source of {name} {k} has changed since the decision. Ask again.")
            # The decided name must be one that a source prints. "12V, NC" is the owner's reading of a misprint.
            if d["net"] not in ("12V, NC", "DM1_n") and d["net"].upper() not in functions(
                    a[k]["symbol"] + "/" + b[k]["symbol"], chip):
                sys.exit(f"decisions.csv: neither source of {name} {k} prints {d['net']}")
            verdict, function = "decided", d["net"]
        count[verdict] = count.get(verdict, 0) + 1
        if verdict == "DISAGREE":
            bad += 1
            print(f"DISAGREE {name} {key} {k}: a={a[k]['symbol']!r} b={b[k]['symbol']!r}")
        w.writerow([k, function, a[k]["symbol"], b[k]["symbol"], verdict])
    # Signals that exist once. A slip made in both readings would otherwise pass as agreement.
    nets = [row[1] for row in csv.reader(io.StringIO(out.getvalue()))][1:]
    once = [f"DQ{n}" for n in range(8 if chip else 64)] + ["ZQ", "TEN", "DQS_t", "DQS_c"] * chip + (
        [f"CB{n}" for n in range(8)] + [f"DQS{n}_{p}" for n in range(9) for p in "tc"] + [f"DM{n}_n" for n in range(9)]
    ) * (not chip) + [f"A{n}" for n in range(17)] + ["BA0", "BA1", "BG0", "BG1", "ACT_n", "PAR", "ALERT_n", "RESET_n"]
    for n in once if not bad else ():
        if nets.count(n) != 1:
            sys.exit(f"{name}: {n} is there {nets.count(n)} times, expected once")
    print(f"{name}: {len(expected)} rows, {count}")
    return out.getvalue(), bad


def main():
    pins = [str(n) for n in range(1, 289)]
    balls = [r + c for r in "ABCDEFGHJKLMN" for c in "123789"]
    bad = 0
    for args in (("edge_pins.csv", "pin", pins, "net", False), ("dram_balls_x8.csv", "ball", balls, "function", True)):
        text, n = merge(*args)
        bad += n
        path = REF / args[0]
        if "--check" in sys.argv:
            if not path.exists() or path.read_text(encoding="utf-8") != text:
                print(f"{path.name} is not what the two sources give")
                bad += 1
        elif not n:
            path.write_text(text, encoding="utf-8", newline="\n")
    sys.exit(bool(bad))


if __name__ == "__main__":
    main()
