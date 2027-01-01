# SPDX-License-Identifier: Apache-2.0
"""Check the form of the specification files: columns, allowed words, and that a sourced line names its source.

  python checks/check_spec.py [folder]      the folder is spec/ if none is given

Exit codes: 0 = fine, 1 = a problem was found or a file is missing.

What it does not prove: that a number is right, or that the source says it. Only a person who opens the source
at that page can check that.
"""
import csv
import pathlib
import sys

from check_design import read_rules

STATUS = {"sourced", "derived", "proposed"}
COLUMNS = {
    "requirements.csv": "id,topic,item,requirement,value,unit,document,revision,page,status",
    "limits.csv": "id,topic,quantity,condition,limit_min,limit_max,unit,document,revision,page,status",
    "chips.csv": "maker,part_number,density_gbit,organisation,die,body_mm,height_max_mm,ball_pitch_mm,"
                 "max_rate_mts,datasheet,revision,page,url,supply_status,supply_source,supply_date,ibis_public,"
                 "ibis_url,fits_footprint,note",
}
DRAMS = {f"U{n + 1}": n for n in range(9)}
# Decided by the owner on 2027-01-01, see reference/decisions.csv. The rules must not lose them.
UNUSED, ONLY_TO = {"CS1_n", "ODT1", "CKE1"}, {"EVENT_n"}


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
        chips = path.name == "chips.csv"
        key = (r["maker"], r["part_number"]) if chips else r["id"]
        if not all(key) or key in seen:
            problems.append(f"SPEC-ID {at}: expected a name of its own, found {key!r}")
        seen.add(key)
        if not chips and r["status"] not in STATUS:
            problems.append(f"SPEC-STATUS {at}: expected one of {' '.join(sorted(STATUS))}, found {r['status']!r}")
        if chips or r["status"] == "sourced":
            for field in ("datasheet" if chips else "document", "revision", "page"):
                if not r[field]:
                    problems.append(f"SPEC-SOURCE {at}: expected a {field}, found nothing")
    return problems


def check_rules(path):
    # Raises if the design check could not use the file: a missing key, an empty range, an unknown word. This covers
    # every key that the checker needs, such as farads_min and farads_max of a termination with a common node.
    rules = read_rules(path)
    problems = []
    if rules["parts"] != {"edge": "J1", "dram": DRAMS}:
        problems.append(f"SPEC-PARTS {path.name}: expected J1 and U1 to U9 for bytes 0 to 8, found {rules['parts']}")
    lost = (UNUSED - set(rules["unused_edge_nets"]["nets"])) | (ONLY_TO - {r["net"] for r in rules["edge_only_to"]})
    if lost:
        problems.append(f"SPEC-DECISION {path.name}: expected {' '.join(sorted(UNUSED))} in unused_edge_nets and "
                        f"{' '.join(ONLY_TO)} in edge_only_to, found no {' '.join(sorted(lost))}")
    every = [{"id": key, **rules[key]} for key in ("zq", "unused_edge_nets")]
    every += [{"id": f"edge_only_to {r['net']}", **r} for r in rules["edge_only_to"]]
    every += [*rules["series"], *rules["termination"], *rules["capacitors"]]
    ids = [r["id"] for r in every]
    for r in every:
        if ids.count(r["id"]) > 1:
            problems.append(f"SPEC-ID {path.name} {r['id']}: expected a name of its own, found it twice")
        if r.get("status") not in STATUS:
            problems.append(f"SPEC-STATUS {path.name} {r['id']}: expected one of {' '.join(sorted(STATUS))}, found {r.get('status')!r}")
        if not r.get("source"):
            problems.append(f"SPEC-SOURCE {path.name} {r['id']}: expected a source, found nothing")
    return problems


def main():
    folder = pathlib.Path(sys.argv[1]) if sys.argv[1:] else pathlib.Path(__file__).resolve().parent.parent / "spec"
    problems = []
    for name in [*COLUMNS, "rules.json"]:
        try:
            problems += (check_rules if name == "rules.json" else check_csv)(folder / name)
        except Exception as e:  # report every file, also after one that cannot be read
            problems.append(f"SPEC-UNREADABLE {name}: {type(e).__name__}: {e}")
    print("\n".join(problems) or "OK")
    return 1 if problems else 0


if __name__ == "__main__":
    sys.exit(main())
