# SPDX-License-Identifier: Apache-2.0
"""Check the form of the specification files, that the rules are complete and agree with the requirements, and the height of parts.

  python checks/check_spec.py [folder]      the folder is spec/ if none is given

  Form          columns, allowed words, and a source for each sourced line
  Completeness  every net of the card edge is in exactly one rule, so no line can drop out of the design check unseen
  Agreement     rules.json and requirements.csv have the same ids, with the same values, counts and status.
                How a value is written: spec/specification.md, "How a script reads the values".
  Parts         no part of parts.csv, and no DRAM of chips.csv that fits, is higher than line D-COMP of requirements.csv allows.
                Every capacitor rule has a part, and every part that names a capacitor rule has a value inside it.

A line that starts with REMARK names something that could not be compared. It does not change the exit code.
Exit codes: 0 = fine, 1 = a problem was found or a file is missing.

What it does not prove: that a number is right, or that the source says it. Only a person who opens the source
at that page can check that. Somebody who changes both files in the same way is not stopped either.
The parts are those of the list. A part that is only in the schematic is not seen here.
"""
import csv
import json
import pathlib
import re
import sys

from check_design import PINS, is_open, parse_value, read_rules, read_table

ROOT = pathlib.Path(__file__).resolve().parent.parent

STATUS = {"sourced", "derived", "proposed"}
COLUMNS = {
    "requirements.csv": "id,topic,item,requirement,value,unit,document,revision,page,status",
    "limits.csv": "id,topic,quantity,condition,limit_min,limit_max,unit,document,revision,page,status",
    "chips.csv": "maker,part_number,density_gbit,organisation,die,body_mm,height_max_mm,ball_pitch_mm,"
                 "max_rate_mts,datasheet,revision,page,url,supply_status,supply_source,supply_date,ibis_public,"
                 "ibis_url,fits_footprint,note",
    "parts.csv": "ids,maker,part_number,value,size,dielectric,voltage_v,height_max_mm,datasheet,revision,page,url,note",
}
PART_LISTS = ("chips.csv", "parts.csv")     # a line is a part with a data sheet, not a requirement with an id
FITS = {"yes", "no", "not verified"}        # with another word, a chip would silently drop out of the height check
NUMBER = r"\d+(?:\.\d+)?"
DRAMS = {f"U{n + 1}": n for n in range(9)}
SUPPLIES = {"VSS", "VDD", "VPP", "VTT", "VREFCA", "VDDSPD"}
# Lists that take a net out of the other checks. Each name here has a reason outside the rules file: the owner's
# decision of 2027-01-01 (reference/decisions.csv), or a line of the specification (S-NOTERM). A longer list is refused too.
FIXED = {"unused_edge_nets": {"CS1_n", "ODT1", "CKE1"}, "edge_only_to": {"EVENT_n"}, "no_termination": {"RESET_n", "ALERT_n"}}
UNIT = {"ohm": 1, "uF": 1e-6}


def check_csv(path):
    with open(path, encoding="utf-8", newline="") as f:
        header, *rows = list(csv.reader(f)) or [[]]
    want = COLUMNS[path.name].split(",")
    if header != want:
        return [f"SPEC-COLUMNS {path.name}: expected {','.join(want)}, found {','.join(header)}"]
    if not rows:
        return [f"SPEC-EMPTY {path.name}: expected at least one line, found none"]
    problems, seen = [], set()
    for n, row in enumerate(rows, 2):
        at = f"{path.name} line {n}"
        if len(row) != len(want):
            problems.append(f"SPEC-COLUMNS {at}: expected {len(want)} fields, found {len(row)}")
            continue
        r = {k: v.strip() for k, v in zip(want, row)}
        part = path.name in PART_LISTS
        key = (r["maker"], r["part_number"]) if part else r["id"]
        if not all(key) or key in seen:
            problems.append(f"SPEC-ID {at}: expected a name of its own, found {key!r}")
        seen.add(key)
        if not part and r["status"] not in STATUS:
            problems.append(f"SPEC-STATUS {at}: expected one of {' '.join(sorted(STATUS))}, found {r['status']!r}")
        if r.get("fits_footprint", "no") not in FITS:
            problems.append(f"SPEC-STATUS {at}: expected one of {', '.join(sorted(FITS))}, found {r['fits_footprint']!r}")
        if part or r["status"] == "sourced":
            for field in ("datasheet" if part else "document", "revision", "page"):
                if not r[field]:
                    problems.append(f"SPEC-SOURCE {at}: expected a {field}, found nothing")
    return problems


def check_cover(rules, edge, name):
    """Every net of the card edge that is not a supply or an open pad stands in exactly one rule."""
    places = [net for key in ("termination", "series") for r in rules[key] for net in r["nets"]]
    places += [net for key in ("no_termination", "unused_edge_nets") for net in rules[key]["nets"]]
    places += [r["net"] for r in rules["edge_only_to"]]
    places += [net for r in rules["part_pads"].values() for net in r["pads"].values() if net not in SUPPLIES]
    wanted = {net for net in edge.values() if not is_open(net)} - SUPPLIES
    for net in sorted(wanted | set(places)):
        if net not in wanted:
            yield f"SPEC-COVER {name} {net}: expected in no rule of a signal, found one; it is a supply or no edge net"
        elif places.count(net) != 1:
            yield f"SPEC-COVER {name} {net}: expected in exactly one rule, found it in {places.count(net)}"


def value_of(row):
    """(count with U9, count without, low, high) of a requirement in ohms or farads, or None. No counts: None, None."""
    m = re.fullmatch(r"(?:(\d+)/(\d+) x )?(\d+(?:\.\d+)?)(?:-(\d+(?:\.\d+)?))?", row["value"])
    if not m or row["unit"] not in UNIT:
        return None
    low, high = (float(x) * UNIT[row["unit"]] for x in (m[3], m[4] or m[3]))
    return int(m[1]) if m[1] else None, int(m[2]) if m[2] else None, low, high


def check_agreement(every, rows, name):
    """every: the rules. rows: {id: line of requirements.csv}."""
    pairs = []      # requirement id, rule, and (count, count without U9, low, high) of the rule if it has a value
    for r in every:
        value = None
        if "min_count" in r:
            value = r["min_count"], r.get("min_count_no_ecc", r["min_count"]), r["farads_min"], r["farads_max"]
        elif "ohms_max" in r:
            value = None, None, r.get("ohms_min", 0), r["ohms_max"]
            if "farads_min" in r:       # the capacitor of a common node has a line of its own
                pairs.append((f"{r['id']}-C", r, (None, None, r["farads_min"], r["farads_max"])))
        pairs.append((r["id"], r, value))
    ids = {p[0] for p in pairs}
    for key, row in rows.items():
        if row["topic"] in ("termination", "capacitor") and key not in ids:
            yield f"SPEC-AGREE {name} {key}: expected a rule for this line of requirements.csv, found none"
    for key, r, value in pairs:
        row = rows.get(key)
        if row is None:
            yield f"SPEC-AGREE {name} {key}: expected a line with this id in requirements.csv, found none"
            continue
        if row["status"] != r.get("status"):
            yield f"SPEC-AGREE {name} {key}: expected status {row['status']}, as in requirements.csv, found {r.get('status')}"
        if value:
            there = value_of(row)
            if not there or value[:2] != there[:2] or any(abs(a - b) > 1e-6 * b for a, b in zip(value[2:], there[2:])):
                yield (f"SPEC-AGREE {name} {key}: expected {row['value']} {row['unit']}, as in requirements.csv, found "
                       + (f"{value[0]}/{value[1]} x " if value[0] else "") + f"{value[2]:g}-{value[3]:g}")
        if "return" in r and not row["item"].startswith(f"{r['rail']} to {r['return']}"):
            yield f"SPEC-AGREE {name} {key}: expected {row['item']!r}, as in requirements.csv, found {r['rail']} to {r['return']}"
        if "pads" in r:                 # the line says "1 SA0, 2 SA1, ..."; the metal under the chip, pad 9, is line E-EP
            said = dict(re.findall(r"\b(\d+) ([A-Z]\w+)", row["requirement"])) | {"9": rows.get("E-EP", {}).get("value")}
            for pad in sorted({*said, *r["pads"]}):
                if said.get(pad) != r["pads"].get(pad):
                    yield (f"SPEC-AGREE {name} {key}: expected pad {pad} on {said.get(pad)}, as in requirements.csv, "
                           f"found {r['pads'].get(pad)}")


def check_rules(path, edge=ROOT / "reference" / "edge_pins.csv"):
    # Raises if the design check could not use the file: a missing key, an empty range, an unknown word. This covers
    # every key that the checker needs, such as farads_min and farads_max of a termination with a common node.
    rules = read_rules(path)
    problems = []
    if rules["parts"] != {"edge": "J1", "dram": DRAMS}:
        problems.append(f"SPEC-PARTS {path.name}: expected J1 and U1 to U9 for bytes 0 to 8, found {rules['parts']}")
    for key, wanted in FIXED.items():
        found = {r["net"] for r in rules[key]} if key == "edge_only_to" else set(rules[key]["nets"])
        if found != wanted:
            problems.append(f"SPEC-DECISION {path.name} {key}: expected {' '.join(sorted(wanted))}, "
                            f"found {' '.join(sorted(found)) or 'none'}")
    problems += check_cover(rules, read_table(edge, "pin", "net", PINS), path.name)
    every = [rules[key] for key in ("zq", "ten", "unused_edge_nets", "no_termination")]
    every += [*rules["part_pads"].values(), *rules["edge_only_to"]]
    every += [*rules["series"], *rules["termination"], *rules["capacitors"]]
    with open(path.with_name("requirements.csv"), encoding="utf-8", newline="") as f:
        problems += check_agreement(every, {row["id"]: row for row in csv.DictReader(f)}, path.name)
    ids = [r["id"] for r in every]
    for r in every:
        if ids.count(r["id"]) > 1:
            problems.append(f"SPEC-ID {path.name} {r['id']}: expected a name of its own, found it twice")
        if r.get("status") not in STATUS:
            problems.append(f"SPEC-STATUS {path.name} {r['id']}: expected one of {' '.join(sorted(STATUS))}, found {r.get('status')!r}")
        if not r.get("source"):
            problems.append(f"SPEC-SOURCE {path.name} {r['id']}: expected a source, found nothing")
    return problems


def check_parts(path):
    """Heights against line D-COMP of requirements.csv, and values against the capacitor rules. path: parts.csv."""
    def read(name):
        with open(path.with_name(name), encoding="utf-8", newline="") as f:
            return [{k: (v or "").strip() for k, v in row.items() if k} for row in csv.DictReader(f)]

    requirements = {r["id"]: r for r in read("requirements.csv")}
    parts, chips = read("parts.csv"), [r for r in read("chips.csv") if r["fits_footprint"] == "yes"]
    row = requirements.get("D-COMP", {"value": "no such line", "unit": ""})
    limit = re.fullmatch(f"({NUMBER}) max", row["value"])
    if not limit or row["unit"] != "mm":
        limit = None
        yield f"PART-LIMIT D-COMP: expected '<number> max' in mm in requirements.csv, found {row['value'] + ' ' + row['unit']!r}"
    for r in [*parts, *chips]:
        name, height = r["part_number"], r["height_max_mm"]
        if r in chips and height == "not verified":
            yield f"REMARK {name}: its height in chips.csv is {height!r}, so it was not compared with D-COMP"
        elif not re.fullmatch(NUMBER, height) or not float(height):
            yield f"PART-HEIGHT {name}: expected its largest height in mm as a plain number, found {height!r}"
        elif limit and float(height) > float(limit[1]):
            yield f"PART-HEIGHT {name}: {height} mm, D-COMP allows {limit[1]} mm"

    with open(path.with_name("rules.json"), encoding="utf-8") as f:
        rules = json.load(f)
    wanted = {r["id"]: r for r in rules["capacitors"]}
    wanted |= {f"{r['id']}-C": r for r in rules["termination"] if "farads_min" in r}     # at a common node, such as T-CK0-C
    used = set()
    for r in parts:
        for key in (k.strip() for k in r["ids"].split(";")):
            used.add(key)
            if key not in requirements:
                yield f"PART-ID {r['part_number']}: expected ids of requirements.csv, found {key!r}"
            if key in wanted:       # a spare place such as P-SPARE-VDD has no rule, so nothing is compared for it
                low, high = wanted[key]["farads_min"], wanted[key]["farads_max"]
                farads = parse_value(r["value"], "C")
                if farads is None or not low * (1 - 1e-9) <= farads <= high * (1 + 1e-9):
                    yield f"PART-VALUE {r['part_number']}: expected {low:g} to {high:g} F for {key}, found {r['value']!r}"
    for key in wanted:
        if key not in used:
            yield f"PART-NONE {key}: expected at least one part in parts.csv, found none"


def main():
    folder = pathlib.Path(sys.argv[1]) if sys.argv[1:] else ROOT / "spec"
    lines = []
    for check, name in [*((check_csv, n) for n in COLUMNS), (check_rules, "rules.json"), (check_parts, "parts.csv")]:
        try:
            lines += check(folder / name)
        except Exception as e:  # report every file, also after one that cannot be read
            lines.append(f"SPEC-UNREADABLE {name}: {type(e).__name__}: {e}")
    lines = list(dict.fromkeys(lines))      # a missing parts.csv is found twice
    problems = [line for line in lines if not line.startswith("REMARK ")]
    print("\n".join([*lines, *([] if problems else ["OK"])]))
    return 1 if problems else 0


if __name__ == "__main__":
    sys.exit(main())
