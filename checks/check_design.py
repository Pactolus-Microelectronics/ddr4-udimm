# SPDX-License-Identifier: Apache-2.0
"""Compare a netlist that KiCad has just exported with the reference tables and the design rules.

  python checks/check_design.py --netlist design.xml --edge reference/edge_pins.csv \
      --balls reference/dram_balls_x8.csv --rules spec/rules.json

The netlist is the output of `kicad-cli sch export netlist --format kicadxml`.

Exit codes
  0  no design error
  1  design errors, one per line: CODE where: expected ..., found ...
  2  the check could not run: a file is missing or unreadable, a table is not complete, a rule is empty.
     An empty input therefore never passes.

What is compared
  Card edge: pad number -> net, all 288 pads. Pads that the reference calls NC, "12V, NC", RFU or TDQS*_c, and the
  functions that the rules list as unused_edge_nets, must be unconnected. A net in edge_only_to (EVENT_n) is open, or
  reaches the one pad that the rule names and nothing else; the last line says which. Only numbers and nets. Pin NAMES
  of the symbol are never read, because a symbol with a wrong name would agree with itself.
  DRAM: ball -> net, 78 balls of every DRAM, no more and no less, for the byte that the rules file gives to that DRAM.
  Other chips (part_pads, the SPD memory U10): pad -> net. Its event pad goes to EVENT_n or to VSS, never nowhere.
  Series resistors: where a rule asks for one, the ball is on a net of its own, and exactly one resistor leads
  from there to the edge net. The comparison then uses the edge net.
  Terminations and capacitors: by following two-pin parts from net to net. Parts marked "do not
  populate", "exclude from BOM" or "exclude from board" do not count, because nobody would order or place them.

  Nothing unexplained: a part with two or more connected pads, or with one, that no rule asks for is an error. So a
  0 ohm resistor between two supplies, or a second chip on an address line, is found although every pad of the
  known chips is on the right net.

Two builds
  The ECC DRAM (byte 8) may be absent or not fitted. Then its balls and the series resistors of its lines are not
  checked, and a capacitor rule uses min_count_no_ecc if it has one. The last line says which build it was. A
  pass without ECC says nothing about the ECC part of the drawing. Every other DRAM must be fitted.

Balls that have no edge pin of their own
  ZQ    must go to VSS through its own resistor, which no other ball shares
  TEN   must be on VSS, directly or through one resistor that is small enough, and on nothing else
  NC, RFU, TDQS_c must be unconnected

What it does not prove: that the reference or the rules are right, that a DRAM is the right part number (values of
chips are not read), that the parts are placed or routed well, that a capacitor is near its chip, or that the module
works. A resistor array or a part with more than two pins is not followed, so it is reported as an extra part.
"""
import argparse
import csv
import json
import re
import sys
import xml.etree.ElementTree as ET

PINS = [str(n) for n in range(1, 289)]
BALLS = [row + col for row in "ABCDEFGHJKLMN" for col in "123789"]

# Functions of a ball that are not simply the net of the same name. One rank: the chip's CK, CKE, CS and ODT
# are those of rank 0. The chip keeps VDDQ and VSSQ apart; the module has one 1.2 V supply and one ground.
BALL_NET = {"VDDQ": "VDD", "VSSQ": "VSS", "CK_t": "CK0_t", "CK_c": "CK0_c", "CKE": "CKE0", "CS_n": "CS0_n",
            "ODT": "ODT0"}
SAME_NAME = {"VDD", "VSS", "VPP", "VREFCA", "RESET_n", "ALERT_n", "ACT_n", "PAR", "BG0", "BG1", "BA0", "BA1",
             *(f"A{n}" for n in range(17))}

def is_open(net):
    """A name in the edge table that means: nothing may be connected here, not even a supply."""
    return net in ("NC", "12V, NC", "RFU") or net.startswith("TDQS")


PREFIX = {"p": 1e-12, "n": 1e-9, "u": 1e-6, "\u00b5": 1e-6, "\u03bc": 1e-6, "m": 1e-3, "": 1.0, "R": 1.0,
          "k": 1e3, "K": 1e3, "M": 1e6}


class CannotCheck(Exception):
    """The check itself cannot run. Always ends in exit code 2."""


def parse_value(text, kind):
    """Value of a part in ohms (kind "R") or farads (kind "C"), or None if it is not clearly written.

    36 -> 36   36R -> 36   4k7 -> 4700   240R 1% -> 240   100n -> 1e-7   0.1uF -> 1e-7   2u2 -> 2.2e-6
    A capacitor needs a prefix or the letter F: a bare "100" could mean pF or nF, so it is None.
    """
    first = re.split(r"[\s/,;]", (text or "").strip())[0]
    unit = "F?" if kind == "C" else "(?:\u03a9|\u2126|[Oo]hms?)?"
    allowed = "pnu\u00b5\u03bcm" if kind == "C" else "mRkKM"
    m = re.fullmatch(rf"(\d+)(?:\.(\d+))?([{allowed}]?)(\d*){unit}", first)
    if not m or (m[4] and (m[2] or not m[3])):
        return None
    if kind == "C" and not m[3] and not first.endswith("F"):
        return None
    return float(f"{m[1]}.{m[2] or m[4] or 0}") * PREFIX[m[3]]


def read_table(path, key, column, expected):
    """{key: value} from a reference table, which must hold exactly the expected keys."""
    with open(path, encoding="utf-8", newline="") as f:
        rows = list(csv.DictReader(f))
    if not rows or key not in rows[0] or column not in rows[0]:
        raise CannotCheck(f"{path}: no rows, or no column {key!r} and {column!r}")
    table = {r[key]: (r[column] or "").strip() for r in rows}
    if len(rows) != len(table) or set(table) != set(expected) or not all(table.values()):
        raise CannotCheck(f"{path}: must list each of the {len(expected)} {key}s once, with a {column}")
    # "decided": the sources differ and the owner chose; reference/decisions.csv says why.
    bad = [r[key] for r in rows if r.get("verdict") not in ("same", "variant", "option", "decided")]
    if bad:
        raise CannotCheck(f"{path}: {key} {bad[0]} has no verdict that settles it")
    return table


def limits(rule, low, high):
    lo, hi = rule.get(low), rule.get(high)
    numbers = all(isinstance(x, (int, float)) and not isinstance(x, bool) for x in (lo, hi))
    if not numbers or not 0 <= lo <= hi or hi <= 0:
        raise CannotCheck(f"rule {rule.get('id', 'zq')}: {low} and {high} do not give a range")
    return lo, hi


def only_to(nl, j1, rule):
    """A net of the card edge that may reach one pad and nothing else: (how it was built, errors).

    Parts that are not fitted do not count, so an optional resistor may be drawn. The target pad must not float: while
    the net is open, the pad goes to VSS, by a wire or by one resistor. It never goes to both, because VSS would then
    hold the line low."""
    def fitted(net, *without):
        return [(r, p) for r, p in nl.members.get(net, []) if r not in without and (r in nl.fitted or r not in nl.parts)]
    net, target = rule["net"], (rule["part"], rule["pad"])
    here, name = fitted(net, j1), ".".join(target)
    if not here:
        at = nl.found(*target)
        around = [f"{r}.{p}" for r, p in fitted(at) if (r, p) != target]
        tied = at == "VSS" or len(nl.between("R", at, "VSS")) == len(around) == 1
        return f"{net} open", [] if tied or target[0] not in nl.fitted else [
            f"PART-PAD {name}: expected one way, to {net} or to VSS, found net {at} with {' '.join(around[:5]) or 'nothing else'}"]
    way = ""
    if rule["max_series_resistors"] and len(here) == 1:
        far = {r: y if x == net else x for r, x, y in nl.two_pin["R"] if x != y and net in (x, y)}
        for r, end in far.items():      # one resistor at most, because "here" held one part
            here, way = fitted(end, r), f" through {r}"
    linked = [pad for pad, n in nl.net_of.items() if pad[0] == j1 and n == net]
    if here == [target] and linked:
        return f"{net} to {name}{way}", []
    found = " ".join(f"{r}.{p}" for r, p in here[:5]) or "no other pad"
    return f"{net} wrong", [f"EDGE-ONLY {net}: expected open, or {name} and nothing else, found {found}{way}"
                            + ("" if linked else ", but not the edge pad")]


def byte_of(net):
    """The byte (0 to 8) of a data line, a strobe or a data mask of the card edge. None for any other net."""
    m = re.fullmatch(r"(DQ|CB|DQS|DM)(\d+)(_[tcn])?", net)
    if not m or (m[3] or "") not in {"DQ": ("",), "CB": ("",), "DQS": ("_t", "_c"), "DM": ("_n",)}[m[1]]:
        return None
    return {"DQ": int(m[2]) // 8, "CB": 8}.get(m[1], int(m[2]))


def read_rules(path):
    """The rules file. A rule that could never fail is an error, not a pass."""
    with open(path, encoding="utf-8") as f:
        rules = json.load(f)
    try:
        drams = rules["parts"]["dram"]
        if not (rules["parts"]["edge"] and drams and rules["termination"] and rules["capacitors"]):
            raise CannotCheck(f"{path}: parts, termination and capacitors must not be empty")
        if not all(isinstance(b, int) and 0 <= b <= 8 for b in drams.values()):
            raise CannotCheck(f"{path}: the byte of a DRAM must be 0 to 8")
        limits(rules["zq"], "ohms_min", "ohms_max")
        limits({"id": "ten", "ohms_min": 0, **rules["ten"]}, "ohms_min", "ohms_max")
        for key in ("unused_edge_nets", "no_termination"):
            if not isinstance(rules[key]["nets"], list):
                raise CannotCheck(f"{path}: {key} needs a list of nets")
        for ref, rule in rules["part_pads"].items():
            if ref in drams or not rule["pads"] or not all(isinstance(n, str) and n for n in rule["pads"].values()):
                raise CannotCheck(f"{path}: part_pads {ref} needs a net for each pad, and must not be a DRAM")
        for r in rules["edge_only_to"]:
            if not (r["net"] and r["part"] and isinstance(r["pad"], str)) or r["max_series_resistors"] not in (0, 1):
                raise CannotCheck(f"{path}: edge_only_to needs net, part, pad as text, and max_series_resistors 0 or 1")
            if r["pad"] in rules["part_pads"][r["part"]]["pads"]:
                raise CannotCheck(f"{path}: {r['part']} pad {r['pad']} is in edge_only_to and in part_pads")
        series = [net for r in rules["series"] for net in r["nets"]]
        for r in rules["series"]:
            limits(r, "ohms_min", "ohms_max")
            if not r["nets"] or len(series) != len(set(series)):
                raise CannotCheck(f"rule {r['id']}: no nets, or a net that is in a series rule twice")
            lost = [net for net in r["nets"] if byte_of(net) not in drams.values()]
            if lost:    # the check starts at the balls of a byte, so it would never look at these
                raise CannotCheck(f"rule {r['id']}: {lost[0]} is not a line of a byte that has a DRAM")
        for r in rules["termination"]:
            limits(r, "ohms_min", "ohms_max")
            if not r["nets"] or r["type"] not in ("to_rail", "differential"):
                raise CannotCheck(f"rule {r['id']}: no nets, or unknown type {r['type']!r}")
            if r["type"] == "to_rail" and not r["rail"]:
                raise CannotCheck(f"rule {r['id']}: no rail")
            if r["type"] == "differential":
                if len(r["nets"]) != 2:
                    raise CannotCheck(f"rule {r['id']}: a differential rule needs two nets")
                if r["form"] not in ("direct", "common_node"):
                    raise CannotCheck(f"rule {r['id']}: unknown form {r['form']!r}")
                if r["form"] == "common_node":
                    limits(r, "farads_min", "farads_max")
                    if not r["rail"]:
                        raise CannotCheck(f"rule {r['id']}: a common node needs a rail")
        for r in rules["capacitors"]:
            limits(r, "farads_min", "farads_max")
            if not (r["rail"] and r["return"]) or not isinstance(r["min_count"], int) or r["min_count"] < 1:
                raise CannotCheck(f"rule {r['id']}: needs rail, return and a min_count of at least 1")
            if not 1 <= r.get("min_count_no_ecc", 1) <= r["min_count"]:
                raise CannotCheck(f"rule {r['id']}: min_count_no_ecc must be from 1 to min_count")
    except (KeyError, TypeError, AttributeError) as e:
        raise CannotCheck(f"{path}: not the agreed format ({type(e).__name__}: {e})") from e
    return rules


class Netlist:
    """parts: reference -> value. net_of: (reference, pad) -> net. members: net -> [(reference, pad)].
    fitted: parts that somebody will order and place. on_board: these, and parts that are only left out of the parts
    list, because such a part can still be copper, for example a solder bridge."""

    def __init__(self, path):
        root = ET.parse(path).getroot()
        self.parts, self.net_of, self.members, self.fitted, self.on_board = {}, {}, {}, set(), set()
        for c in root.iterfind("components/comp"):
            marks = {p.get("name") for p in c.iterfind("property")}
            self.parts[c.get("ref")] = c.findtext("value") or ""
            if not marks & {"dnp", "exclude_from_board"}:
                self.on_board.add(c.get("ref"))
                if "exclude_from_bom" not in marks:
                    self.fitted.add(c.get("ref"))
        for net in root.iterfind("nets/net"):
            for node in net.iterfind("node"):
                pad = node.get("ref"), node.get("pin")
                if pad in self.net_of:
                    raise CannotCheck(f"{path}: {pad[0]} pad {pad[1]} is on two nets")
                self.net_of[pad] = net.get("name")
                self.members.setdefault(net.get("name"), []).append(pad)
        if not self.parts or not self.net_of:
            raise CannotCheck(f"{path}: no parts or no nets")
        self.nets = {}      # reference -> the net of each of its pads
        for (ref, _), net in self.net_of.items():
            self.nets.setdefault(ref, []).append(net)
        # Fitted two-pin resistors and capacitors: (reference, net, net)
        self.two_pin = {"R": [], "C": []}
        for ref, nets in sorted(self.nets.items()):
            if re.fullmatch(r"[RC]\d+", ref) and len(nets) == 2 and ref in self.fitted:
                self.two_pin[ref[0]].append((ref, *nets))

    def found(self, ref, pad):
        return self.net_of.get((ref, pad), "no such pad")

    def unconnected(self, ref, pad):
        """KiCad names the net of a lone pin "unconnected-(...)". A pin on a power symbol is also alone in the
        netlist, because power symbols are left out of it, but its net has the name of the supply."""
        net = self.net_of.get((ref, pad), "")
        return net.startswith("unconnected-") and len(self.members[net]) == 1

    def between(self, kind, a, b):
        """Fitted parts of one kind that lie directly between two nets."""
        return [ref for ref, x, y in self.two_pin[kind] if a != b and {x, y} == {a, b}]

    def outside(self, refs, lo, hi):
        """The parts whose value is not in the range (with room for rounding), as text."""
        bad = []
        for ref in refs:
            v = parse_value(self.parts[ref], ref[0])
            if v is None or not lo * (1 - 1e-9) <= v <= hi * (1 + 1e-9):
                bad.append(f"{ref}={self.parts[ref]}")
        return bad


def check_edge(nl, ref, table, unused, only_to):
    """unused: edge functions that this module leaves open, from the rules. Their pads must be unconnected, and no
    other part may be on a net of that name. So a net that the module needs cannot be excused by listing it."""
    if unused - set(table.values()):
        raise CannotCheck(f"unused_edge_nets: no edge pad has the net {' '.join(sorted(unused - set(table.values())))}")
    for net in sorted(unused):
        others = [f"{r}.{p}" for r, p in nl.members.get(net, []) if r != ref]
        if others:
            yield f"EDGE-NET {net}: expected no such net, the rules call it unused, found it on {' '.join(others)}"
    for pad, net in table.items():
        if net in only_to and nl.unconnected(ref, pad):
            continue
        if is_open(net) or net in unused:
            if not nl.unconnected(ref, pad):
                yield f"EDGE-NET {ref}.{pad}: expected unconnected ({net}), found {nl.found(ref, pad)}"
        elif nl.found(ref, pad) != net:
            yield f"EDGE-NET {ref}.{pad}: expected {net}, found {nl.found(ref, pad)}"
    yield from no_more_pads(nl, "EDGE-NET", ref, table)


def no_more_pads(nl, code, ref, wanted):
    for r, pad in nl.net_of:
        if r == ref and pad not in wanted:
            yield f"{code} {ref}.{pad}: expected no such pad, found {nl.found(ref, pad)}"


def check_part(nl, ref, wanted, elsewhere):
    """A chip with a fixed net for each pad. elsewhere: pads that another rule looks at."""
    for pad, net in wanted.items():
        if nl.found(ref, pad) != net:
            yield f"PART-PAD {ref}.{pad}: expected {net}, found {nl.found(ref, pad)}"
    yield from no_more_pads(nl, "PART-PAD", ref, {*wanted, *elsewhere})


def through_series(nl, ref, ball, byte, series, edge_nets):
    """Follow a ball through its series resistor: (edge net or None, text for a message, errors).

    series: {edge net: rule}. The net on the chip side may have any name that is not an edge net. It joins the ball
    and the resistor and nothing else. If no rule asks for a resistor on the edge net, none is followed."""
    at, net = f"{ref}.{ball}", nl.found(ref, ball)
    if net in series:
        return net, net, [f"SERIES-MISSING {at}: expected a resistor ({series[net]['id']}) between ball and edge net, "
                          f"found the ball directly on {net}"]
    if net in edge_nets or not series:
        return net, net, []
    ways = [(r, y if x == net else x) for r, x, y in nl.two_pin["R"] if x != y and net in (x, y)]
    names = [r for r, _ in ways]
    others = [f"{r}.{p}" for r, p in nl.members.get(net, []) if (r, p) != (ref, ball) and r not in names]
    if not ways:
        return None, net, [f"SERIES-MISSING {at}: expected a resistor to an edge net, found none on net {net}"
                           + (f", only {' '.join(others)}" if others else "")]
    far = {end for _, end in ways}
    if len(ways) > 1 or others:
        errors = [f"SERIES-EXTRA {at}: expected only the ball and one resistor on net {net}, found {' '.join(names + others)}"]
        return (far.pop() if len(far) == 1 and far <= edge_nets else None), net, errors
    (name, end), = ways
    if end not in edge_nets:
        return None, net, [f"SERIES-EXTRA {at}: expected one resistor between ball and edge net, "
                           f"found {name} to net {end}, which is not an edge net"]
    if end not in series:
        return end, f"{end} through {name}", ([f"SERIES-EXTRA {at}: expected no resistor to {end}, found {name}"]
                                              if byte_of(end) == byte else [])
    lo, hi = limits(series[end], "ohms_min", "ohms_max")
    bad = nl.outside([name], lo, hi)
    return end, f"{end} through {name}", ([f"SERIES-VALUE {at}: expected {lo:g} to {hi:g} ohm ({series[end]['id']}), "
                                           f"found {bad[0]}"] if bad else [])


def check_series_edge(nl, j1, drams, net, edge_nets):
    """The card edge side of a line with a series resistor: only the edge pad and resistors that lead to a ball."""
    ways = [(r, y if x == net else x) for r, x, y in nl.two_pin["R"] if x != y and net in (x, y)]
    to_ball = {r for r, end in ways if end not in edge_nets and any(ref in drams for ref, _ in nl.members[end])}
    extra = [f"{r}.{p}" for r, p in nl.members.get(net, []) if r != j1 and r not in drams and r not in to_ball]
    if extra:
        yield f"SERIES-EXTRA {net}: expected only the edge pad and one resistor to a DRAM, found also {' '.join(extra)}"


def check_dram(nl, ref, byte, table, zq, ten_max, drams, series, edge_nets):
    """One DRAM. Data lines may be swapped, but only so far that a host can still undo it:
    the four lines of a nibble stay together; their order, and which half of the byte they use, is free.

    Why: a free swap inside a byte is only possible without write CRC (Texas Instruments SPRAD06C, March 2025,
    section 2.18.1, page 21), and a module cannot know whether its host uses CRC. Shipped x8 modules keep
    nibbles whole: Micron MTA8ATF2G64AZ (atf8c2gx64az Rev. G, table 3, page 4) changes the order inside each
    nibble, and MTA16ATF2G64AZ (atf16c2gx64az Rev. F, table 6, page 10, U6) also exchanges the two nibbles.
    So this rule is shipped practice plus the limit from CRC. The JEDEC standard was not read for it.
    """
    lane = [f"CB{i}" for i in range(8)] if byte == 8 else [f"DQ{8 * byte + i}" for i in range(8)]
    strobe = {"DQS_t": f"DQS{byte}_t", "DQS_c": f"DQS{byte}_c", "DM_n": f"DM{byte}_n"}
    data = {}
    for ball, function in table.items():
        at, found = f"{ref}.{ball}", nl.found(ref, ball)
        if re.fullmatch(r"DQ[0-7]", function):
            net, text, errors = through_series(nl, ref, ball, byte, series, edge_nets)
            yield from errors
            data[int(function[2])] = at, net, text
        elif function in ("NC", "RFU", "TDQS_c"):
            if not nl.unconnected(ref, ball):
                yield f"BALL-NET {at}: expected unconnected ({function}), found {found}"
        elif function == "ZQ":
            own = nl.between("R", found, "VSS")
            others = [f"{r}.{p}" for r, p in nl.members.get(found, []) if (r, p) != (ref, ball) and r not in own]
            if len(own) != 1 or others:
                yield f"ZQ-RES {at}: expected its own resistor to VSS, found {' '.join(own + others) or 'none'}"
            elif nl.outside(own, *zq):
                yield f"ZQ-RES {at}: expected {zq[0]:g} to {zq[1]:g} ohm, found {nl.outside(own, *zq)[0]}"
        elif function == "TEN":
            own = nl.between("R", found, "VSS")     # the TEN balls of several DRAMs may share one resistor
            others = [f"{r}.{p}" for r, p in nl.members.get(found, [])
                      if r not in own and not (r in drams and p == ball) and (r in nl.fitted or r not in nl.parts)]
            if found != "VSS" and (len(own) != 1 or others or nl.outside(own, 0, ten_max)):
                yield (f"TEN-RES {at}: expected VSS, by a wire or by one resistor of at most {ten_max:g} ohm, found net "
                       f"{found} with {' '.join([*(f'{r}={nl.parts[r]}' for r in own), *others][:5]) or 'no other part'}")
        elif function in strobe:
            net, text, errors = through_series(nl, ref, ball, byte, series, edge_nets)
            yield from errors
            if net not in (None, strobe[function]):
                yield f"BALL-NET {at}: expected {strobe[function]}, found {text}"
        else:
            net = BALL_NET.get(function) or (function if function in SAME_NAME else None)
            if net is None:
                raise CannotCheck(f"ball {ball}: no rule for the function {function!r}")
            if found != net:
                yield f"BALL-NET {at}: expected {net}, found {found}"
    yield from no_more_pads(nl, "BALL-NET", ref, table)
    if sorted(data) != list(range(8)):
        raise CannotCheck("the ball table does not hold DQ0 to DQ7 once each")
    seen = {}
    for i, (at, net, text) in sorted(data.items()):
        if net is None:         # reported above: the line could not be followed to the card edge
            continue
        if net not in lane:
            yield f"BALL-NET {at}: expected one of {lane[0]} to {lane[7]} (DQ{i}), found {text}"
        elif net in seen:
            yield f"BALL-NET {at}: expected a data line of its own, found {text}, which is also on {seen[net]}"
        seen.setdefault(net, at)
    for half in (range(0, 4), range(4, 8)):
        nets = [data[i][1] for i in half]
        if all(n in lane for n in nets) and len({lane.index(n) // 4 for n in nets}) > 1:
            yield f"BALL-NIBBLE {ref}.DQ{half[0]}-{half[-1]}: expected the four lines of one nibble, found {' '.join(nets)}"


def common_nodes(nl, rule, edge_nets):
    """The nets that could be the common node of a pair: (joined to both lines, joined to at least one).
    An edge net or a supply is never a common node."""
    a, b = rule["nets"]
    nets = sorted({n for _, *ends in nl.two_pin["R"] for n in ends} - edge_nets)
    one = [n for n in nets if nl.between("R", a, n) or nl.between("R", b, n)]
    return [n for n in one if nl.between("R", a, n) and nl.between("R", b, n)], one


def check_termination(nl, rule, edge_nets):
    lo, hi = limits(rule, "ohms_min", "ohms_max")
    wanted = f"{lo:g} to {hi:g} ohm"
    if rule["type"] == "to_rail":
        for net in rule["nets"]:
            refs, where = nl.between("R", net, rule["rail"]), f"{rule['id']} {net}"
            if not refs:
                yield f"TERM-MISSING {where}: expected one resistor to {rule['rail']}, found none"
            elif len(refs) > 1:
                yield f"TERM-EXTRA {where}: expected one resistor to {rule['rail']}, found {' '.join(refs)}"
            elif nl.outside(refs, lo, hi):
                yield f"TERM-VALUE {where}: expected {wanted}, found {nl.outside(refs, lo, hi)[0]}"
        return
    (a, b), where = rule["nets"], f"{rule['id']} {'/'.join(rule['nets'])}"
    if rule["form"] == "direct":
        refs, missing = nl.between("R", a, b), "one resistor across the pair"
        complete = len(refs) == 1
    else:
        rail, missing = rule["rail"], "one resistor from each line to a common node"
        nodes = common_nodes(nl, rule, edge_nets)[0]
        refs = [r for n in nodes for r in nl.between("R", a, n) + nl.between("R", b, n)]
        complete = len(refs) == 2
    if not refs:
        yield f"TERM-MISSING {where}: expected {missing}, found none"
    elif not complete:
        yield f"TERM-EXTRA {where}: expected {missing}, found {' '.join(refs)}"
    else:
        if nl.outside(refs, lo, hi):
            yield f"TERM-VALUE {where}: expected {wanted}, found {' '.join(nl.outside(refs, lo, hi))}"
        if rule["form"] == "common_node":
            caps = nl.between("C", nodes[0], rail)
            lo, hi = limits(rule, "farads_min", "farads_max")
            if not caps:
                yield f"TERM-MISSING {where}: expected a capacitor from the common node to {rail}, found none"
            elif nl.outside(caps, lo, hi):
                yield (f"CAP-VALUE {where}: expected {lo:g} to {hi:g} F from the common node to {rail}, "
                       f"found {' '.join(nl.outside(caps, lo, hi))}")
            elif len(caps) > 1:
                yield f"TERM-EXTRA {where}: expected one capacitor from the common node to {rail}, found {' '.join(caps)}"


def check_capacitor(nl, rule, rules, ecc):
    """Count the capacitors in range. A capacitor that fits no rule of this pair of nets is named, because a
    wrong value and a missing part need different repairs."""
    def fits(ref, r):
        return not nl.outside([ref], *limits(r, "farads_min", "farads_max"))
    pair = {rule["rail"], rule["return"]}
    fitted = nl.between("C", rule["rail"], rule["return"])
    good = [c for c in fitted if fits(c, rule)]
    wanted = rule["min_count"] if ecc else rule.get("min_count_no_ecc", rule["min_count"])
    if len(good) >= wanted:
        return
    same_pair = [r for r in rules if {r["rail"], r["return"]} == pair]
    stray = [f"{c}={nl.parts[c]}" for c in fitted if not any(fits(c, r) for r in same_pair)]
    yield (f"{'CAP-VALUE' if stray else 'CAP-MISSING'} {rule['id']} {rule['rail']}-{rule['return']}: expected at least "
           f"{wanted} of {rule['farads_min']:g} to {rule['farads_max']:g} F, found {len(good)}"
           + (f" and {' '.join(stray)}" if stray else ""))


def check_extra(nl, rules, balls, edge_nets, errors):
    """Every part on the board must be asked for by a rule. The rules give the pairs of nets that a resistor or a
    capacitor may join. Anything else is an error: another pair, a value that cannot be read, another kind of part, or more
    than two pads. How many parts a pair needs is checked elsewhere, but only among the fitted parts. So a part that is on
    the board and not in the parts list is an error here, also on a pair that is allowed.
    A part that an error already names is not repeated."""
    allowed = {"R": set(), "C": set()}

    def allow(kind, a, *others):
        allowed[kind] |= {frozenset((a, b)) for b in others}
    for r in rules["capacitors"]:
        allow("C", r["rail"], r["return"])
    for r in rules["termination"]:
        if r["type"] == "to_rail":
            allow("R", r["rail"], *r["nets"])
        elif r["form"] == "direct":
            allow("R", *r["nets"])
        else:
            whole, half = common_nodes(nl, r, edge_nets)
            for node in whole or half:      # half a termination is an error already; its parts need no second one
                allow("R", node, *r["nets"])
                allow("C", node, r["rail"])
    own_nets = [(r["net"], nl.net_of.get((r["part"], r["pad"]))) for r in rules["edge_only_to"]]
    for ref in rules["parts"]["dram"]:
        for ball, function in balls.items():
            net = nl.net_of.get((ref, ball))
            # Nobody else looks at a DRAM that is not fitted: its resistors may stay, one at each ball.
            if ref in nl.fitted or len(nl.members.get(net, [])) == 2:
                own_nets.append((function, net))
    series = [net for r in rules["series"] for net in r["nets"]]
    for function, net in own_nets:          # nets of one ball or pad, which have no name at the card edge
        if net is None or net in edge_nets:
            continue
        if re.fullmatch(r"DQ\d|DQS_[tc]|DM_n", function):
            allow("R", net, *series)
        elif function in ("ZQ", "TEN"):
            allow("R", net, "VSS")
        elif function in edge_nets:         # the event pad: one of the two positions, see only_to
            allow("R", net, "VSS", function)
    known = {rules["parts"]["edge"], *rules["parts"]["dram"], *rules["part_pads"]}
    named = set(re.findall(r"\w+", " ".join(errors)))
    for ref, nets in sorted(nl.nets.items()):
        joined = sorted({n for n in nets if not n.startswith("unconnected-")})
        if ref in known | named or ref in nl.parts and ref not in nl.on_board or not joined:
            continue
        value = nl.parts.get(ref, "")
        if (ref in nl.fitted and re.fullmatch(r"[RC]\d+", ref) and len(nets) == 2 and frozenset(nets) in allowed[ref[0]]
                and parse_value(value, ref[0]) is not None):
            continue
        yield (f"EXTRA-PART {ref}: expected no part here, because no rule asks for it, found {value or 'no value'} on "
               f"{' '.join(joined[:4])}{' ...' if len(joined) > 4 else ''}"
               f"{'' if ref in nl.fitted or ref not in nl.parts else ', on the board but not in the parts list'}")


def check(netlist, edge, balls, rules):
    """(errors, summary). Raises when it cannot run."""
    edge = read_table(edge, "pin", "net", PINS)
    balls = read_table(balls, "ball", "function", BALLS)
    rules = read_rules(rules)
    nl = Netlist(netlist)
    errors, j1, drams = [], rules["parts"]["edge"], rules["parts"]["dram"]
    fitted = {ref: byte for ref, byte in drams.items() if ref in nl.fitted}
    ecc = 8 in fitted.values()
    if j1 not in nl.on_board:       # it may be left out of the parts list: the card edge is copper, nobody orders it
        errors.append(f"PART-MISSING {j1}: expected on the board, found "
                      + ("one that is marked as not on the board" if j1 in nl.parts else "none"))
    for ref in [*(ref for ref, byte in drams.items() if byte != 8), *rules["part_pads"]]:
        if ref not in nl.fitted:
            errors.append(f"PART-MISSING {ref}: expected a fitted {'DRAM' if ref in drams else 'part'}, found "
                          + ("one that is marked as not fitted" if ref in nl.parts else "none"))
    missing = bool(errors)
    if j1 in nl.parts:
        errors += check_edge(nl, j1, edge, set(rules["unused_edge_nets"]["nets"]), {r["net"] for r in rules["edge_only_to"]})
    edge_nets = {net for net in edge.values() if not is_open(net)}
    series = {net: r for r in rules["series"] for net in r["nets"]}
    if set(series) - edge_nets:
        raise CannotCheck(f"series: no edge pad has the net {sorted(set(series) - edge_nets)[0]}")
    single = []
    for rule in rules["edge_only_to"]:
        if rule["net"] not in edge_nets:
            raise CannotCheck(f"edge_only_to: no edge pad has the net {rule['net']}")
        built, wrong = only_to(nl, j1, rule)
        single.append(built)
        errors += wrong
    for ref, rule in rules["part_pads"].items():
        if ref in nl.fitted:
            errors += check_part(nl, ref, rule["pads"], {r["pad"] for r in rules["edge_only_to"] if r["part"] == ref})
    for ref, byte in fitted.items():
        errors += check_dram(nl, ref, byte, balls, limits(rules["zq"], "ohms_min", "ohms_max"), rules["ten"]["ohms_max"],
                             drams, series, edge_nets)
    checked = [net for net in series if byte_of(net) in fitted.values()]
    for net in checked:
        errors += check_series_edge(nl, j1, fitted, net, edge_nets)
    for rule in rules["termination"]:
        errors += check_termination(nl, rule, edge_nets)
    for rule in rules["capacitors"]:
        errors += check_capacitor(nl, rule, rules["capacitors"], ecc)
    if not missing:     # without a chip, each of its resistors would be reported as well
        errors += check_extra(nl, rules, balls, edge_nets, errors)
    off = [ref for ref, byte in drams.items() if byte == 8]
    build = "with ECC" if ecc else f"without ECC ({' '.join(off) + ' not fitted, not checked' if off else 'no ECC DRAM in the rules'})"
    return errors, (f"build {build}; {', '.join(single) or 'no edge_only_to rule'}; compared {len(edge)} edge pads, "
                    f"{len(fitted)} DRAM of {len(balls)} balls, {len(checked)} lines with a series resistor, "
                    f"{len(rules['termination'])} termination rules, {len(rules['capacitors'])} capacitor rules")


def main(args=None):
    p = argparse.ArgumentParser(description="Compare a KiCad netlist with the reference tables and the rules.")
    for name in ("netlist", "edge", "balls", "rules"):
        p.add_argument(f"--{name}", required=True)
    args = p.parse_args(args)
    try:
        errors, summary = check(args.netlist, args.edge, args.balls, args.rules)
    except Exception as e:  # any exception: Python would end with 1, and a crash must not look like a design error
        print(f"CANNOT-CHECK {type(e).__name__}: {e}")
        return 2
    print("\n".join([*errors, f"{'FAIL' if errors else 'PASS'}: {len(errors)} design errors; {summary}"]))
    return 1 if errors else 0


if __name__ == "__main__":
    sys.exit(main())
