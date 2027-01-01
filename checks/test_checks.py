# SPDX-License-Identifier: Apache-2.0
"""Tests of the checks.   python -m unittest discover -s checks -v

KiCadChain is the proof that the checks catch a fault: KiCad itself reads each test circuit and exports the
netlist. It needs docker. Without docker it is skipped on a desk, but on GitHub Actions it fails.
The other tests need only Python. They give the checker netlists that are written here, for faults that have no
sheet of their own. KiCad has not seen these netlists.
"""
import concurrent.futures
import contextlib
import csv
import io
import json
import os
import pathlib
import re
import shutil
import subprocess
import sys
import tempfile
import unittest
from unittest import mock
from xml.sax.saxutils import quoteattr

ROOT = pathlib.Path(__file__).resolve().parent.parent
sys.path[:0] = [str(ROOT / "checks"), str(ROOT / "checks" / "fixtures")]
import check_design  # noqa: E402
import check_repo  # noqa: E402
import check_spec  # noqa: E402
import make_fixtures  # noqa: E402
from check_design import CannotCheck, Netlist, parse_value  # noqa: E402

EDGE, BALLS = ROOT / "reference" / "edge_pins.csv", ROOT / "reference" / "dram_balls_x8.csv"
RULES = ROOT / "checks" / "fixtures" / "rules.json"
ERROR = re.compile(r"^[A-Z]+-[A-Z]+ ")

# What each faulty circuit must give: this line, and no other error.
EXPECTED = {
    "wrong-pin": "EDGE-NET J1.239: expected VSS, found VDD",
    "open-pin-on-vdd": "EDGE-NET J1.1: expected unconnected (12V, NC), found VDD",
    "missing-termination": "TERM-MISSING T-TEST-CA A1: expected one resistor to VTT, found none",
    "missing-capacitor": "CAP-MISSING C-TEST-VDD VDD-VSS: expected at least 2 of 1.4e-07 to 1.6e-07 F, found 1",
    "supplies-joined": "EXTRA-PART R24: expected no part here, because no rule asks for it, found 0 on VDD VPP",
}


def errors(text):
    return [line for line in text.splitlines() if ERROR.match(line)]


class KiCadChain(unittest.TestCase):
    """sheet -> kicad-cli -> netlist -> check_design.py"""

    @classmethod
    def setUpClass(cls):
        if not shutil.which("docker") and not os.environ.get("GITHUB_ACTIONS"):
            raise unittest.SkipTest("no docker here: the KiCad tests run on GitHub Actions")
        cls.out = pathlib.Path(tempfile.mkdtemp(prefix="test-", dir=ROOT))  # the container sees only ROOT
        cls.addClassCleanup(shutil.rmtree, cls.out)

    def run_design(self, sheet, name):
        sheet, out = (p.relative_to(ROOT).as_posix() for p in (sheet, self.out / name))
        r = subprocess.run(["checks/run_design.sh", sheet, RULES.relative_to(ROOT).as_posix(), out], cwd=ROOT,
                           capture_output=True, encoding="utf-8")
        return r.returncode, r.stdout, r.stdout + r.stderr

    def test_good_circuit_passes(self):
        code, out, all_ = self.run_design(ROOT / "checks/fixtures/good/fixture.kicad_sch", "good")
        self.assertEqual((code, errors(out)), (0, []), all_)
        self.assertIn("PASS: 0 design errors", out)

    def test_each_fault_is_caught_and_nothing_else(self):
        self.assertEqual(set(EXPECTED), set(make_fixtures.CASES) - {"good"})
        with concurrent.futures.ThreadPoolExecutor() as pool:       # side by side, because each one starts KiCad twice
            runs = {case: pool.submit(self.run_design, ROOT / "checks/fixtures" / case / "fixture.kicad_sch", case)
                    for case in EXPECTED}
        for case, line in EXPECTED.items():
            with self.subTest(case):
                code, out, all_ = runs[case].result()
                print(f"\n{case}: exit code {code}, errors: {errors(out)}")      # so that the log shows what was found
                self.assertEqual((code, errors(out)), (1, [line]), all_)
                self.assertIn("FAIL: 1 design errors", out)

    def test_electrical_rules_turn_the_run_red(self):
        """A pin that is left open without a no-connect mark: the nets are right, but ERC must stop the run."""
        good = (ROOT / "checks/fixtures/good/fixture.kicad_sch").read_text(encoding="utf-8")
        pad = next(p for p, net in make_fixtures.circuit("good", EDGE, BALLS)[0].items() if net is None)
        mark = str(make_fixtures.uid(f"J1.{pad}.nc"))
        open_pin = "".join(line for line in good.splitlines(True) if mark not in line)
        self.assertEqual(good.count("\n") - open_pin.count("\n"), 1)
        sheet = self.out / "fixture.kicad_sch"
        sheet.write_text(open_pin, encoding="utf-8", newline="\n")
        (self.out / "fixture.kicad_pro").write_text(make_fixtures.PROJECT_TEXT, encoding="utf-8")
        code, out, all_ = self.run_design(sheet, "open-pin")
        print(f"\nopen pin: exit code {code}, ERC: {re.findall(r'^.pin_not_connected.*', out, re.M)}")
        self.assertEqual(code, 5, all_)
        self.assertIn("PASS: 0 design errors", out)
        self.assertIn("pin_not_connected", out)

    def test_kicad_sees_every_pad_as_written(self):
        """Without the checker and without the reference: each pad has a net of its own name, except a few that are
        open, and the netlist of KiCad must give exactly these. It shows that no label misses its pin, that the sheet
        has no ERC message, and how KiCad names the net of an open pad."""
        is_open = {"2", "200", "A1", "N9"}
        pads = {"pin": [str(n) for n in range(1, 289)], "ball": [r + c for r in "ABCDEFGHJKLMN" for c in "123789"]}
        for key, column in (("pin", "net"), ("ball", "function")):
            rows = "".join(f"{p},{'NC' if p in is_open else f'{key.upper()}_{p}'}\n" for p in pads[key])
            (self.out / f"{key}.csv").write_text(f"{key},{column}\n{rows}", encoding="utf-8")
        sheet, netlist = self.out / "pads.kicad_sch", self.out / "pads.xml"
        sheet.write_bytes(make_fixtures.sheet("good", self.out / "pin.csv", self.out / "ball.csv").encode())
        sheet.with_suffix(".kicad_pro").write_text(make_fixtures.PROJECT_TEXT, encoding="utf-8")
        names = [p.relative_to(ROOT).as_posix() for p in (netlist, sheet, self.out / "pads.rpt")]
        export = ["sch", "export", "netlist", "--format", "kicadxml", "--output", names[0], names[1]]
        erc = ["sch", "erc", "--severity-all", "--exit-code-violations", "--output", names[2], names[1]]
        for args in (export, erc):
            r = subprocess.run(["checks/kicad-cli.sh", *args], cwd=ROOT, capture_output=True, encoding="utf-8")
            report = self.out / "pads.rpt"
            self.assertEqual(r.returncode, 0, r.stdout + r.stderr + (report.read_text() if report.exists() else ""))
        nl = Netlist(netlist)
        wanted = {("J1", p): f"PIN_{p}" for p in pads["pin"]} | {("U1", b): f"BALL_{b}" for b in pads["ball"]}
        wanted |= {("U10", p): net for p, net in make_fixtures.U10.items()}
        for ref, _, a, b in make_fixtures.PARTS:
            wanted |= {(ref, "1"): a, (ref, "2"): b}
        for pad in [pad for pad in wanted if pad[1] in is_open and pad[0] in ("J1", "U1")]:
            self.assertTrue(nl.unconnected(*pad), nl.found(*pad))
            del wanted[pad], nl.net_of[pad]
        self.assertEqual(len(wanted), 288 + 78 - 4 + 9 + 2 * len(make_fixtures.PARTS))
        self.assertEqual(set(nl.parts) - nl.fitted, make_fixtures.NOT_FITTED)
        self.assertEqual(set(nl.parts) - nl.on_board, make_fixtures.NOT_FITTED)
        self.assertEqual(nl.net_of, wanted)

    def test_unreadable_sheet_is_not_a_pass(self):
        sheet = self.out / "broken.kicad_sch"
        sheet.write_text("(kicad_sch (version 20260306)", encoding="utf-8")
        code, out, all_ = self.run_design(sheet, "broken")
        self.assertNotEqual(code, 0, all_)
        self.assertNotIn("PASS", out)


class Checker(unittest.TestCase):
    """The checker alone, on netlists written here. It runs inside this process, which is many times faster."""

    def setUp(self):
        self.dir = pathlib.Path(self.enterContext(tempfile.TemporaryDirectory()))

    def circuit(self):
        """The good test circuit as {(reference, pad): net or None} and {reference: value}."""
        edge, balls, parts = make_fixtures.circuit("good", EDGE, BALLS)
        pads = {("J1", p): n for p, n in edge.items()} | {("U1", b): n for b, n in balls.items()}
        pads |= {("U10", p): n for p, n in make_fixtures.U10.items()}
        for ref, _, a, b in parts:
            pads |= {(ref, "1"): a, (ref, "2"): b}
        return pads, {"J1": "x", "U1": "x", "U10": "x"} | {p[0]: p[1] for p in parts}

    def check(self, pads, values, dnp=(), fit=(), mark="dnp", netlist=None, **files):
        """dnp, fit: parts that are not fitted, or are, other than in the good circuit. mark: how dnp is written."""
        marks = {ref: "dnp" for ref in make_fixtures.NOT_FITTED - set(fit)} | {ref: mark for ref in dnp}
        nets = {}
        for (ref, pad), net in pads.items():
            nets.setdefault(net or f"unconnected-({ref}-Pad{pad})", []).append((ref, pad))
        xml = ["<export><components>"]
        for ref, value in values.items():
            prop = f'<property name="{marks[ref]}"/>' if ref in marks else ""
            xml.append(f"<comp ref={quoteattr(ref)}><value>{value}</value>{prop}</comp>")
        xml.append("</components><nets>")
        for net, members in nets.items():
            nodes = "".join(f"<node ref={quoteattr(r)} pin={quoteattr(p)}/>" for r, p in members)
            xml.append(f"<net name={quoteattr(net)}>{nodes}</net>")
        xml.append("</nets></export>")
        path = self.dir / "netlist.xml"
        path.write_text("".join(xml) if netlist is None else netlist, encoding="utf-8")
        files = {"netlist": path, "edge": EDGE, "balls": BALLS, "rules": RULES} | files
        out = io.StringIO()
        with contextlib.redirect_stdout(out):
            code = check_design.main([str(x) for k, v in files.items() for x in (f"--{k}", v)])
        self.last = out.getvalue()
        return code, errors(self.last)

    def rules(self, **changes):
        """The rules of the test circuit with some keys replaced, as a file."""
        path = self.dir / "rules.json"
        path.write_text(json.dumps(json.loads(RULES.read_text(encoding="utf-8")) | changes), encoding="utf-8")
        return path

    def ball(self, function):
        with open(BALLS, encoding="utf-8", newline="") as f:
            return "U1", next(r["ball"] for r in csv.DictReader(f) if r["function"] == function)

    def expect_one(self, start, pads, values, **more):
        code, lines = self.check(pads, values, **more)
        self.assertEqual((code, len(lines)), (1, 1), lines)
        self.assertTrue(lines[0].startswith(start), lines)

    def test_good(self):
        self.assertEqual(self.check(*self.circuit()), (0, []))

    def test_allowed_data_swaps(self):
        pads, values = self.circuit()
        for i, net in enumerate([6, 5, 7, 4, 3, 1, 2, 0]):      # the nibbles exchanged, other order in each
            pads[(f"R{11 + i}", "1")] = f"DQ{net}"
        self.assertEqual(self.check(pads, values), (0, []))

    def test_forbidden_data_swaps(self):
        pads, values = self.circuit()
        pads[("R11", "1")], pads[("R15", "1")] = "DQ4", "DQ0"
        code, lines = self.check(pads, values)
        self.assertEqual((code, [x.split(":")[0] for x in lines]), (1, ["BALL-NIBBLE U1.DQ0-3", "BALL-NIBBLE U1.DQ4-7"]))
        pads, values = self.circuit()
        pads[("R11", "1")] = "DQ1"                              # two balls on one line
        self.expect_one("BALL-NET U1.", pads, values)

    def test_data_lines_without_series_resistors(self):
        """With no series rule the ball must be on the edge net itself, as the checker demanded before."""
        pads, values = self.circuit()
        rules = self.rules(series=[])
        for function, net in make_fixtures.SERIES.items():
            pads[self.ball(function)] = net
        for n in range(11, 22):
            del pads[(f"R{n}", "1")], pads[(f"R{n}", "2")], values[f"R{n}"]
        self.assertEqual(self.check(pads, values, rules=rules), (0, []))
        pads[self.ball("DQ0")] = "DQ8"
        self.expect_one("BALL-NET U1.", pads, values, rules=rules)
        pads[self.ball("DQ0")], pads[self.ball("DQS_t")] = "DQ0", "DQS1_t"
        self.expect_one("BALL-NET U1.", pads, values, rules=rules)

    def test_series_resistors(self):
        """R11 is in the line of DQ0, R19 and R20 in those of DQS0_t and DQS0_c. Each case: a change, the error."""
        ball = self.ball("DQ0")
        name = ".".join(ball)
        cases = {
            "edge net directly on the ball": ({ball: "DQ0", ("R11", "1"): None, ("R11", "2"): None}, {}, f"SERIES-MISSING {name}"),
            "wrong value": ({}, {"R11": "33"}, f"SERIES-VALUE {name}"),
            "no value": ({}, {"R11": "?"}, f"SERIES-VALUE {name}"),
            "two side by side": ({("R99", "1"): "DQ0", ("R99", "2"): "U1_DQ0"}, {"R99": "20"}, f"SERIES-EXTRA {name}"),
            "two in a row": ({("R11", "1"): "MID", ("R99", "1"): "MID", ("R99", "2"): "DQ0"}, {"R99": "20"}, f"SERIES-EXTRA {name}"),
            "third part, chip side": ({("C99", "1"): "U1_DQ0", ("C99", "2"): "VSS"}, {"C99": "1p"}, f"SERIES-EXTRA {name}"),
            "third part, edge side": ({("C99", "1"): "DQ0", ("C99", "2"): "VSS"}, {"C99": "1p"}, "SERIES-EXTRA DQ0"),
            "to another byte": ({("R11", "1"): "DQ8"}, {}, f"BALL-NET {name}"),
            "to a supply": ({("R11", "1"): "VSS"}, {}, f"BALL-NET {name}"),
            "ball left open": ({ball: None, ("R11", "1"): None, ("R11", "2"): None}, {}, f"SERIES-MISSING {name}"),
        }
        for about, (pad_changes, value_changes, start) in cases.items():
            with self.subTest(about):
                pads, values = self.circuit()
                if about == "two in a row":             # the far resistor hangs on the edge net and reaches no ball
                    code, lines = self.check(pads | pad_changes, values | value_changes)
                    self.assertEqual((code, [x.split(":")[0] for x in lines]), (1, [start, "SERIES-EXTRA DQ0"]))
                else:
                    self.expect_one(start, pads | pad_changes, values | value_changes)
        pads, values = self.circuit()
        line = json.loads(RULES.read_text(encoding="utf-8"))["series"][0]
        fewer = self.rules(series=[line | {"nets": line["nets"][1:]}])      # no rule asks for a resistor in DQ0
        self.expect_one(f"SERIES-EXTRA {name}", pads, values, rules=fewer)
        code, lines = self.check(pads, values, dnp=["R11"])
        self.assertEqual((code, [x.split(":")[0] for x in lines]), (1, [f"SERIES-MISSING {name}", "SERIES-EXTRA DQ0"]))
        pads[("R19", "1")], pads[("R20", "1")] = "DQS0_c", "DQS0_t"         # DQS exchanged
        code, lines = self.check(pads, values)
        self.assertEqual((code, sorted(x.split(" found ")[1] for x in lines)), (1, ["DQS0_c through R19", "DQS0_t through R20"]))

    def with_ecc(self):
        """The good circuit and its rules, with an ECC DRAM U9 added: (pads, values, rules)."""
        pads, values = self.circuit()
        lines = {f"DQ{i}": f"CB{i}" for i in range(8)} | {"DQS_t": "DQS8_t", "DQS_c": "DQS8_c", "DM_n": "DM8_n"}
        own = {f"U1_{f}": f"U9_{f}" for f in lines} | {"ZQ_U1": "ZQ_U9"}
        pads |= {("U9", ball): own.get(net, net) for (ref, ball), net in pads.items() if ref == "U1"}
        for n, (function, net) in enumerate(lines.items(), 31):
            pads |= {(f"R{n}", "1"): net, (f"R{n}", "2"): f"U9_{function}"}
            values[f"R{n}"] = "20"
        pads |= {("R50", "1"): "ZQ_U9", ("R50", "2"): "VSS", ("C50", "1"): "VDD", ("C50", "2"): "VSS"}
        values |= {"U9": "x", "R50": "300", "C50": "150n"}
        rules = json.loads(RULES.read_text(encoding="utf-8"))
        rules["capacitors"][0] |= {"min_count": 3, "min_count_no_ecc": 2}
        return pads, values, self.rules(
            parts={"edge": "J1", "dram": {"U1": 0, "U9": 8}}, capacitors=rules["capacitors"],
            series=[*rules["series"], rules["series"][0] | {"id": "S-TEST-CB", "nets": list(lines.values())}])

    def test_build_with_and_without_ecc(self):
        pads, values, rules = self.with_ecc()
        extra = ["U9", "C50", "R50", *(f"R{n}" for n in range(31, 42))]
        self.assertEqual(self.check(pads, values, rules=rules), (0, []))
        self.assertIn("build with ECC;", self.last)
        self.assertIn(" 22 lines with a series resistor", self.last)
        self.assertEqual(self.check(pads, values, dnp=extra, rules=rules), (0, []))         # drawn, not fitted
        self.assertIn("build without ECC (U9 not fitted, not checked);", self.last)
        self.assertIn(" 11 lines with a series resistor", self.last)
        absent = {k: n for k, n in pads.items() if k[0] not in extra}
        rest = {k: v for k, v in values.items() if k not in extra}
        self.assertEqual(self.check(absent, rest, rules=rules), (0, []))                    # not drawn
        self.assertIn("build without ECC", self.last)
        self.expect_one("CAP-MISSING C-TEST-VDD", pads, values, dnp=[*extra, "C2"], rules=rules)

    def test_nothing_is_weaker_with_ecc_fitted(self):
        pads, values, rules = self.with_ecc()
        self.expect_one("CAP-MISSING C-TEST-VDD", pads, values, dnp=["C50"], rules=rules)
        self.expect_one("ZQ-RES U9.", pads, values, dnp=["R50"], rules=rules)
        self.expect_one("SERIES-VALUE U9.", pads, values | {"R31": "33"}, rules=rules)
        self.expect_one("BALL-NET U9.", pads | {("U9", self.ball("A0")[1]): "A2"}, values, rules=rules)

    def test_only_the_ecc_dram_may_be_left_out(self):
        pads, values, rules = self.with_ecc()
        code, lines = self.check(pads, values, dnp=["U1"], rules=rules)
        self.assertEqual(code, 1)
        self.assertEqual(lines[0], "PART-MISSING U1: expected a fitted DRAM, found one that is marked as not fitted")

    def test_fixed_balls(self):
        for function, wrong in (("A0", "A1"), ("VPP", "VDD"), ("TEN", "VDD"),
                                ("TEN", None), ("TEN", "A0"), ("ZQ", "VSS"), ("ZQ", None)):
            with self.subTest(function, wrong=wrong):
                pads, values = self.circuit()
                pads[self.ball(function)] = wrong
                code = {"ZQ": "ZQ-RES", "TEN": "TEN-RES"}.get(function, "BALL-NET")
                self.expect_one(f"{code} U1.", pads, values, dnp=["R6"] if (function, wrong) == ("ZQ", None) else [])

    def test_zq_value_and_sharing(self):
        pads, values = self.circuit()
        self.expect_one("ZQ-RES U1.", pads, values | {"R6": "240"})
        pads |= {("R9", "1"): "ZQ_U1", ("R9", "2"): "VPP"}
        self.expect_one("ZQ-RES U1.", pads, values | {"R9": "300"})

    def test_net_names_are_exact(self):
        pads, values = self.circuit()
        pads[("J1", "239")] = "/VSS"
        self.expect_one("EDGE-NET J1.239:", pads, values)

    def test_nc_pad_on_a_named_net(self):
        """A power symbol is not in the netlist, so the pad is alone on its net, but the net has a name."""
        pads, values = self.circuit()
        pad = next(k for k, net in pads.items() if k[0] == "J1" and net is None)
        pads[pad] = "SOME_SUPPLY"
        self.expect_one(f"EDGE-NET J1.{pad[1]}: expected unconnected", pads, values)

    def test_unused_edge_nets(self):
        def unused(net):
            old = json.loads(RULES.read_text(encoding="utf-8"))["unused_edge_nets"]["nets"]
            return self.rules(unused_edge_nets={"nets": [*old, net]})

        def pad_of(net):
            return next(k for k, n in pads.items() if k[0] == "J1" and n == net)

        pads, values = self.circuit()
        self.expect_one("EDGE-NET J1.", pads, values, rules=unused("CB0"))          # listed, but the pad has a net
        pads[pad_of("CB0")] = None
        self.assertEqual(self.check(pads, values, rules=unused("CB0")), (0, []))
        self.expect_one("EDGE-NET J1.", pads, values)                               # open, but not listed
        pads, values = self.circuit()
        pads[pad_of("A0")] = None
        self.expect_one("EDGE-NET A0:", pads, values, rules=unused("A0"))           # the DRAM needs it
        self.assertEqual(self.check(pads, values, rules=unused("NO_SUCH_NET"))[0], 2)

    def test_second_rank_pads_stay_open(self):
        """Pads 89, 91 and 203 keep their names and are connected to nothing, not even under their own name."""
        names = {"89": "CS1_n", "91": "ODT1", "203": "CKE1"}
        good, values = self.circuit()
        for pad, name in names.items():
            for net in ("VDD", "VSS", "VTT", "A0", name):
                with self.subTest(pad=pad, net=net):
                    self.expect_one(f"EDGE-NET J1.{pad}: expected unconnected ({name})", good | {("J1", pad): net}, values)
            pads = good | {("J1", pad): name, ("U1", self.ball("NC")[1]): name}         # a wire to a ball
            code, lines = self.check(pads, values)
            self.assertEqual((code, [x.split(":")[0] for x in lines[:2]]), (1, [f"EDGE-NET {name}", f"EDGE-NET J1.{pad}"]))

    def test_12v_pads_stay_open(self):
        good, values = self.circuit()
        for pad in ("1", "145"):
            for net in ("VDD", "VSS", "DQ0", "A0", "+12V", "12V, NC"):
                with self.subTest(pad=pad, net=net):
                    self.expect_one(f"EDGE-NET J1.{pad}: expected unconnected (12V, NC)", good | {("J1", pad): net}, values)
        for net in ("12V", "unconnected-(J1-Pad1)"):                                    # joined with each other only
            code, lines = self.check(good | {("J1", "1"): net, ("J1", "145"): net}, values)
            self.assertEqual((code, [x.split(":")[0] for x in lines]), (1, ["EDGE-NET J1.1", "EDGE-NET J1.145"]))

    def test_event_builds(self):
        """EVENT_n with a sensor, without one, and wired without a resistor. The output names the build."""
        good, values = self.circuit()
        edge_open = {("J1", "78"): None, ("R22", "1"): None, ("R22", "2"): None}
        for about, pads, options, says in (
            ("through R22", good, {}, "EVENT_n to U10.7 through R22;"),
            ("directly", good | {("U10", "7"): "EVENT_n", ("R22", "1"): None, ("R22", "2"): None}, {}, "EVENT_n to U10.7;"),
            ("other option", good, {"dnp": ["R22"], "fit": ["R23"]}, "EVENT_n open;"),
            ("edge pad open", good | edge_open, {"fit": ["R23"]}, "EVENT_n open;"),
            ("pad 7 wired to VSS", good | edge_open | {("U10", "7"): "VSS"}, {}, "EVENT_n open;"),
        ):
            with self.subTest(about):
                self.assertEqual(self.check(pads, values, **options), (0, []))
                self.assertIn(says, self.last)

    def test_event_faults(self):
        good, values = self.circuit()
        for about, change, options in (
            ("both options fitted", {}, {"fit": ["R23"]}),
            ("directly, and tied to VSS", {("U10", "7"): "EVENT_n", ("R22", "1"): "EVENT_n", ("R22", "2"): "VSS"}, {}),
            ("a second part on the edge net", {("C99", "1"): "EVENT_n", ("C99", "2"): "VSS"}, {}),
            ("two resistors in a row", {("R22", "2"): "MID", ("R99", "1"): "MID", ("R99", "2"): "U10_EVENT"}, {}),
            ("the resistor ends in the air", {("U10", "7"): None}, {}),
            ("pad 7 wired to VSS behind R22", {("U10", "7"): "VSS", ("R22", "2"): "VSS"}, {}),
            ("the edge pad is missing from the net", {("J1", "78"): None}, {}),
        ):
            with self.subTest(about):
                more = {ref: "0" for ref, _ in change if ref in ("C99", "R99")}
                self.expect_one("EDGE-ONLY EVENT_n", good | change, values | more, **options)
        self.expect_one("EDGE-NET J1.78: expected EVENT_n, found VSS", good | {("J1", "78"): "VSS"}, values,
                        dnp=["R22"], fit=["R23"])
        for change in ({("U10", "7"): None, ("U10", "1"): "U10_EVENT"}, {("U10", "1"): "U10_EVENT"}):  # to pad 1, or also
            code, lines = self.check(good | change, values)
            self.assertEqual((code, [x.split(":")[0] for x in lines]), (1, ["EDGE-ONLY EVENT_n", "PART-PAD U10.1"]))
        rule = json.loads(RULES.read_text(encoding="utf-8"))["edge_only_to"][0]
        self.expect_one("EDGE-ONLY EVENT_n", good, values, rules=self.rules(edge_only_to=[rule | {"max_series_resistors": 0}]))

    def test_verdicts(self):
        pads, values = self.circuit()
        text, path = EDGE.read_text(encoding="utf-8"), self.dir / "edge.csv"
        for verdict, code in (("decided", 0), ("DISAGREE", 2)):
            path.write_text(re.sub(r",\w+$", f",{verdict}", text, flags=re.M).replace(f",{verdict}", ",verdict", 1),
                            encoding="utf-8")
            self.assertEqual(self.check(pads, values, edge=path)[0], code)

    def test_terminations(self):
        pads, values = self.circuit()
        self.expect_one("TERM-VALUE T-TEST-CA A0", pads, values | {"R1": "47"})
        self.expect_one("TERM-MISSING T-TEST-CA A0", pads, values, dnp=["R1"])
        self.expect_one("TERM-VALUE T-TEST-CK0", pads, values | {"R4": "100"})
        self.expect_one("TERM-MISSING T-TEST-CK0", pads, values, dnp=["R4"])
        self.expect_one("TERM-MISSING T-TEST-CK0", pads, values, dnp=["C1"])
        for wrong in ("15n", "1.5u", "150"):        # too small, too large, no unit
            self.expect_one("CAP-VALUE T-TEST-CK0", pads, values | {"C1": wrong})
        more = pads | {("R9", "1"): "A0", ("R9", "2"): "VTT"}
        self.expect_one("TERM-EXTRA T-TEST-CA A0", more, values | {"R9": "51"})
        more = pads | {("C9", "1"): "CK0_MID", ("C9", "2"): "VDD"}
        self.expect_one("TERM-EXTRA T-TEST-CK0", more, values | {"C9": "150n"})
        supply = {k: "VSS" if n == "CK0_MID" else n for k, n in pads.items()}       # a supply is not a common node
        code, lines = self.check(supply, values)
        self.assertEqual((code, [x.split(":")[0] for x in lines]),
                         (1, ["TERM-MISSING T-TEST-CK0 CK0_t/CK0_c", "EXTRA-PART R4", "EXTRA-PART R5"]))

    def test_termination_across_the_pair(self):
        pads, values = self.circuit()
        terms = json.loads(RULES.read_text(encoding="utf-8"))["termination"]
        path = self.rules(termination=[terms[0], terms[1] | {"form": "direct"}])
        pads = {k: n for k, n in pads.items() if k[0] not in ("R4", "R5", "C1")}
        self.expect_one("TERM-MISSING T-TEST-CK0", pads, values, rules=path)
        pads |= {("R9", "1"): "CK0_t", ("R9", "2"): "CK0_c"}
        self.assertEqual(self.check(pads, values | {"R9": "75"}, rules=path), (0, []))

    def test_capacitors(self):
        pads, values = self.circuit()
        self.expect_one("CAP-VALUE C-TEST-VDD", pads, values | {"C2": "15n"})
        self.expect_one("CAP-VALUE C-TEST-VPP", pads, values | {"C4": "3.3"})
        for mark in ("dnp", "exclude_from_board"):
            self.expect_one("CAP-MISSING C-TEST-VDD", pads, values, dnp=["C2"], mark=mark)
        code, lines = self.check(pads, values, dnp=["C2"], mark="exclude_from_bom")     # nobody orders it, so it is missing,
        self.assertEqual((code, [x.split()[:2] for x in lines]),                        # and its place is on the board
                         (1, [["CAP-MISSING", "C-TEST-VDD"], ["EXTRA-PART", "C2:"]]))

    def test_missing_part(self):
        pads, values = self.circuit()
        pads = {k: n for k, n in pads.items() if k[0] != "U1"}
        del values["U1"]
        self.expect_one("PART-MISSING U1", pads, values)

    def test_cannot_check_is_exit_2(self):
        pads, values = self.circuit()
        rules = json.loads(RULES.read_text(encoding="utf-8"))
        term, cap, line = rules["termination"][0], rules["capacitors"][0], rules["series"][0]
        pair = rules["termination"][1]
        bad_rules = [{}, rules | {"termination": []}, rules | {"capacitors": []},
                     *({k: v for k, v in rules.items() if k != key}
                       for key in ("zq", "series", "unused_edge_nets", "edge_only_to", "ten", "part_pads", "no_termination")),
                     rules | {"ten": {"ohms_max": 0}}, rules | {"part_pads": {"U10": {"pads": {}}}},
                     rules | {"part_pads": {"U10": {"pads": {"7": "VSS"}}}},
                     rules | {"edge_only_to": [rules["edge_only_to"][0] | {"net": "NO_SUCH_NET"}]},
                     rules | {"edge_only_to": [rules["edge_only_to"][0] | {"max_series_resistors": 2}]},
                     rules | {"series": [line | {"nets": ["A0"]}]}, rules | {"series": [line | {"nets": ["DQ8"]}]},
                     rules | {"series": [line, line]}, rules | {"series": [line | {"ohms_max": 0}]},
                     *(rules | {"termination": [{k: v for k, v in pair.items() if k != key}]}
                       for key in ("farads_min", "farads_max", "rail", "form")),
                     rules | {"termination": [pair | {"farads_min": 0, "farads_max": 0}]},
                     rules | {"capacitors": [cap | {"min_count_no_ecc": 0}]},
                     rules | {"capacitors": [cap | {"min_count_no_ecc": cap["min_count"] + 1}]},
                     rules | {"capacitors": [cap | {"min_count": 0}]},
                     rules | {"termination": [term | {"ohms_min": 0, "ohms_max": 0}]}]
        short_table = "\n".join(EDGE.read_text(encoding="utf-8").splitlines()[:-1])
        cases = [{"netlist": x} for x in ("", "not xml", "<export/>", "<export><components/><nets/></export>")]
        cases += [{k: self.dir / "no-such-file"} for k in ("edge", "balls", "rules")]
        for i, (kind, text) in enumerate([*(("rules", json.dumps(r)) for r in bad_rules), ("rules", ""),
                                          ("edge", short_table), ("edge", "pin,net\n"), ("edge", "")]):
            path = self.dir / f"bad{i}"
            path.write_text(text, encoding="utf-8")
            cases.append({kind: path})
        for case in cases:
            with self.subTest(case):
                self.assertEqual(self.check(pads, values, **case)[0], 2)
        r = subprocess.run([sys.executable, ROOT / "checks/check_design.py", "--netlist", self.dir / "none",
                            "--edge", EDGE, "--balls", BALLS, "--rules", RULES], capture_output=True, encoding="utf-8")
        self.assertEqual(r.returncode, 2, r.stdout + r.stderr)


    def nine_chips(self, ecc=True):
        """A whole board that follows the real spec/rules.json, as (pads, values). Made from the rules, so that it passes
        shows only that the rules can be met and that nothing of such a board is called an error by mistake."""
        rules = json.loads((ROOT / "spec/rules.json").read_text(encoding="utf-8"))
        edge, balls, _ = make_fixtures.circuit("good", EDGE, BALLS)
        pads, values = {("J1", p): n for p, n in edge.items()}, {"J1": "x", "U10": "x", "R22": "0", "R23": "0"}
        pads |= {("U10", p): n for p, n in rules["part_pads"]["U10"]["pads"].items()} | {("U10", "7"): "EV"}
        pads |= {("R22", "1"): "EVENT_n", ("R22", "2"): "EV", ("R23", "1"): "EV", ("R23", "2"): "VSS"}

        def part(kind, rule, a, b):
            low, high = (rule[f"{'ohms' if kind == 'R' else 'farads'}_{x}"] for x in ("min", "max"))
            ref = f"{kind}{len(values) + 100}"
            pads.update({(ref, "1"): a, (ref, "2"): b})
            values[ref] = f"{(low + high) / 2:g}" if kind == "R" else f"{(low + high) / 2 * 1e9:g}n"
        for ref, byte in rules["parts"]["dram"].items():
            if byte == 8 and not ecc:
                continue
            values[ref] = "x"
            part("R", rules["zq"], f"ZQ_{ref}", "VSS")
            for ball, net in balls.items():
                if net and net.startswith("U1_"):
                    f = net[3:]
                    line = (f"CB{f[2]}" if byte == 8 else f"DQ{8 * byte + int(f[2])}") if f[2:].isdigit() else f"{f[:-2]}{byte}{f[-2:]}"
                    net = f"{ref}_{f}"
                    part("R", rules["series"][0], line, net)
                pads[ref, ball] = f"ZQ_{ref}" if net == "ZQ_U1" else net
        for r in rules["termination"]:
            for net in r["nets"] if r["type"] == "to_rail" or r["form"] == "common_node" else ():
                part("R", r, net, r["rail"] if r["type"] == "to_rail" else "CK0_MID")
            if r["type"] == "differential":
                part(*(("C", r, "CK0_MID", r["rail"]) if r["form"] == "common_node" else ("R", r, *r["nets"])))
        for r in rules["capacitors"]:
            for _ in range(r["min_count"] if ecc else r.get("min_count_no_ecc", r["min_count"])):
                part("C", r, r["rail"], r["return"])
        return pads, values

    def test_the_real_rules_can_be_met(self):
        for ecc, says in ((True, "build with ECC;"), (False, "build without ECC (U9 not fitted")):
            for options, event in (({}, "EVENT_n to U10.7 through R22;"), ({"dnp": ["R22"], "fit": ["R23"]}, "EVENT_n open;")):
                with self.subTest(ecc=ecc, event=event):
                    self.assertEqual(self.check(*self.nine_chips(ecc), rules=ROOT / "spec/rules.json", **options), (0, []))
                    self.assertIn(says, self.last)
                    self.assertIn(event, self.last)

    def test_wrong_boards(self):
        """Boards on which every pad that was compared before is right, or that hide a fault in another way. Each one must
        give exactly its own lines, on the test circuit and on the nine-chip board with the real rules."""
        ten, extra = self.ball("TEN"), "expected no part here, because no rule asks for it, found"
        hidden = ", on the board but not in the parts list"

        def two(ref, a, b):
            return {(ref, "1"): a, (ref, "2"): b}
        cases = {       # name: (nets, values, options, the lines)
            "SDA and SCL exchanged": ({("U10", "5"): "SCL", ("U10", "6"): "SDA"}, {}, {}, [
                "PART-PAD U10.5: expected SDA, found SCL", "PART-PAD U10.6: expected SCL, found SDA"]),
            "supply pads of U10": ({("U10", "8"): "VPP", ("U10", "4"): "VDD"}, {}, {}, [
                "PART-PAD U10.4: expected VSS, found VDD", "PART-PAD U10.8: expected VDDSPD, found VPP"]),
            "SA0 on VSS": ({("U10", "1"): "VSS"}, {}, {}, ["PART-PAD U10.1: expected SA0, found VSS"]),
            "extra pad on U10": ({("U10", "10"): "VDD"}, {}, {}, ["PART-PAD U10.10: expected no such pad, found VDD"]),
            "U10 not fitted": ({}, {}, {"dnp": ["U10", "R22"]}, [
                "PART-MISSING U10: expected a fitted part, found one that is marked as not fitted"]),
            "card edge not on the board": ({}, {}, {"dnp": ["J1"], "fit": ["R22"], "mark": "exclude_from_board"}, [
                "PART-MISSING J1: expected on the board, found one that is marked as not on the board"]),
            "pad 7 to VSS, not in the parts list": ({}, {}, {"dnp": ["R23"], "mark": "exclude_from_bom"}, [
                f"EXTRA-PART R23: {extra} 0 on {{event}} VSS{hidden}"]),
            "pad 7 in the air": ({}, {}, {"dnp": ["R22"]}, [
                "PART-PAD U10.7: expected one way, to EVENT_n or to VSS, found net {event} with nothing else"]),
            "pad 7 on VDD": ({("U10", "7"): "VDD", ("J1", "78"): None, ("R22", "1"): None, ("R22", "2"): None}, {}, {}, [
                "PART-PAD U10.7: expected one way, to EVENT_n or to VSS, found net VDD with "]),
            "extra ball": ({("U1", "X1"): "VDD"}, {}, {}, ["BALL-NET U1.X1: expected no such pad, found VDD"]),
            "second chip on A0": ({("U20", "1"): "A0", ("U20", "2"): "VSS"}, {"U20": "chip"}, {}, [
                f"EXTRA-PART U20: {extra} chip on A0 VSS"]),
            "test point": ({("TP1", "1"): "A0"}, {"TP1": "TP"}, {}, [f"EXTRA-PART TP1: {extra} TP on A0"]),
            "resistor array": ({("R99", str(n)): n_ for n, n_ in enumerate(("A0", "A1", "VTT", "VTT"), 1)}, {"R99": "36"}, {}, [
                f"EXTRA-PART R99: {extra} 36 on A0 A1 VTT"]),
            "resistor that is called a capacitor": (two("C99", "VDD", "VSS"), {"C99": "0R"}, {}, [
                f"EXTRA-PART C99: {extra} 0R on VDD VSS"]),
            "solder bridge": (two("JP1", "VDD", "VPP"), {"JP1": "bridged"}, {"dnp": ["JP1"], "mark": "exclude_from_bom"}, [
                f"EXTRA-PART JP1: {extra} bridged on VDD VPP{hidden}"]),
            "TEN held high": ({ten: "T"} | two("R98", "T", "VSS") | two("R99", "T", "VDD"), {"R98": "1M", "R99": "0R"}, {}, [
                f"TEN-RES U1.{ten[1]}: expected VSS, by a wire or by one resistor of at most {{ten}} ohm, found net T with R98=1M R99.1"]),
            "TEN through a large resistor": ({ten: "T"} | two("R98", "T", "VSS"), {"R98": "1M"}, {}, [
                f"TEN-RES U1.{ten[1]}: expected VSS, by a wire or by one resistor of at most {{ten}} ohm, found net T with R98=1M"]),
        }
        for a, b in (("VDD", "VSS"), ("VDD", "VPP"), ("A0", "VSS"), ("A0", "A1"), ("CK0_c", "CK0_t"), ("VREFCA", "VSS"),
                     ("RESET_n", "VSS"), ("ALERT_n", "VDD"), ("SA0", "VDDSPD"), ("DQ0", "DQ8")):
            lines = [f"EXTRA-PART R99: {extra} 0R on {a} {b}"]
            if a == "DQ0":      # a rule looks at these lines, and names the part before
                lines = ["SERIES-EXTRA DQ0: expected only the edge pad and one resistor to a DRAM, found also R99.1"]
            cases[f"0 ohm {a} to {b}"] = (two("R99", a, b), {"R99": "0R"}, {}, lines)
        for a, b in (("A0", "VTT"), ("CK0_MID", "CK0_t")):      # beside the right part, where a rule allows the pair
            cases[f"{a} to {b}, not in the parts list"] = (two("R99", a, b), {"R99": "0R"}, {"dnp": ["R99"], "mark": "exclude_from_bom"},
                                                            [f"EXTRA-PART R99: {extra} 0R on {a} {b}{hidden}"])
        boards = (("test circuit", *self.circuit(), RULES, {"event": "U10_EVENT", "ten": 500}),
                  ("nine chips", *self.nine_chips(), ROOT / "spec/rules.json", {"event": "EV", "ten": 1000}))
        for board, pads, values, rules, words in boards:
            for about, (nets, more, options, lines) in cases.items():
                with self.subTest(board=board, case=about):
                    code, found = self.check(pads | nets, values | more, rules=rules, **options)
                    if about == "pad 7 on VDD":         # the list of the other pads on VDD is not the point
                        found = [x[:len(lines[0])] for x in found]
                    if board == "nine chips" and "DQ8" in about:        # both lines have a rule there
                        lines = lines + [lines[0].replace("DQ0", "DQ8").replace("R99.1", "R99.2")]
                    self.assertEqual((code, found), (1, [x.format(**words) for x in lines]))

    def test_u10_is_not_there(self):
        pads, values = self.circuit()
        gone = {k: n for k, n in pads.items() if k[0] not in ("U10", "R22", "R23")} | {("J1", "78"): None}
        values = {k: v for k, v in values.items() if k not in ("U10", "R22", "R23")}
        self.assertEqual(self.check(gone, values), (1, ["PART-MISSING U10: expected a fitted part, found none"]))

    def test_ten_through_a_resistor(self):
        pads, values = self.circuit()
        pads |= {self.ball("TEN"): "TEN_U1", ("R9", "1"): "TEN_U1", ("R9", "2"): "VSS"}
        self.assertEqual(self.check(pads, values | {"R9": "470"}), (0, []))
        self.expect_one("TEN-RES U1.", pads, values | {"R9": "1k"})

    def test_parts_of_an_empty_place(self):
        """Without U9 its resistors may stay, because each ends at an empty pad. Two at one pad join two lines."""
        pads, values, rules = self.with_ecc()
        self.assertEqual(self.check(pads, values, dnp=["U9"], rules=rules), (0, []))
        pads |= {("R99", "1"): "CB1", ("R99", "2"): "U9_DQ0"}
        code, lines = self.check(pads, values | {"R99": "20"}, dnp=["U9"], rules=rules)
        self.assertEqual((code, [x.split(":")[0] for x in lines]), (1, ["EXTRA-PART R31", "EXTRA-PART R99"]))


class Values(unittest.TestCase):
    def test_resistors(self):
        for text, ohms in {"36": 36, "36R": 36, "4k7": 4700, "4.7k": 4700, "0R": 0, "240R 1%": 240, "1M": 1e6,
                           "36.5": 36.5, "36 ohm": 36, "36ohm": 36, "36\u03a9": 36, "2R2": 2.2, "240/1%": 240}.items():
            self.assertAlmostEqual(parse_value(text, "R"), ohms, msg=text)
        for text in ("", "R", "100n", "4.7k5", "DNP", "36F", "-36", None):
            self.assertIsNone(parse_value(text, "R"), text)

    def test_capacitors(self):
        for text, pf in {"100n": 1e5, "0.1uF": 1e5, "2.2uF": 2.2e6, "2u2": 2.2e6, "22p": 22, "100nF/16V": 1e5,
                         "1\u00b5F": 1e6, "1\u03bcF": 1e6, "1F": 1e12}.items():
            self.assertAlmostEqual(parse_value(text, "C") * 1e12, pf, delta=pf * 1e-9, msg=text)
        for text in ("", "100", "36R", "4k7", "0.1u5", "DNP", None):
            self.assertIsNone(parse_value(text, "C"), text)


class Files(unittest.TestCase):
    def test_strays(self):
        sub, top = "hardware/power.kicad_sch", check_repo.DESIGN
        good = ["archive/v1/a.kicad_pcb", "checks/fixtures/good/fixture.kicad_sch", "a.md"]
        self.assertEqual(check_repo.strays(good), [])
        self.assertEqual(len(check_repo.strays([sub])), 1)
        self.assertEqual(check_repo.strays([sub, top]), [])
        self.assertEqual(len(check_repo.strays([top, "other/x.kicad_pro"])), 1)

    def test_spec_rules(self):
        """Rules that ask for less than the specification. The real files are used, so these tests need spec/."""
        def by_id(rules, key, name):
            return next(r for r in rules[key] if r["id"] == name)

        def a13(r): by_id(r, "termination", "T-CA")["nets"].remove("A13")
        def twice(r): by_id(r, "termination", "T-CA")["nets"].append("PAR")
        def count(r): by_id(r, "capacitors", "C-VDD")["min_count"] = 44
        def count_8(r): by_id(r, "capacitors", "C-VDD")["min_count_no_ecc"] = 1
        def no_series(r): r["series"] = []
        def wide(r): by_id(r, "termination", "T-CA").update(ohms_min=1, ohms_max=100000)
        def unused(r): r["unused_edge_nets"]["nets"] += ["VDDSPD", "ALERT_n"]
        def moved(r): a13(r), r["no_termination"]["nets"].append("A13")
        def status(r): by_id(r, "termination", "T-CA")["status"] = "sourced"
        def rail(r): by_id(r, "capacitors", "C-VPP")["rail"] = "VDD"
        def node(r): by_id(r, "termination", "T-CK0")["farads_max"] = 1e-6
        def ten(r): r["ten"]["ohms_max"] = 1e6
        def bus(r): r["part_pads"]["U10"]["pads"].update({"5": "SCL", "6": "SDA"})
        def metal(r): r["part_pads"]["U10"]["pads"]["9"] = "VDD"
        def more_pads(r): r["part_pads"]["U10"]["pads"]["10"] = "VDD"
        def no_event(r): r["edge_only_to"] = []
        def few(r): r["capacitors"] = r["capacitors"][-1:]
        def cut(r): r["termination"] = [by_id(r, "termination", "T-PAR")]

        cover, agree, decision = "SPEC-COVER", "SPEC-AGREE", "SPEC-DECISION"
        cases = {       # the change: the codes, each with a word that its first line must hold
            a13: {cover: "A13:"}, twice: {cover: "PAR:"}, count: {agree: "C-VDD:"}, count_8: {agree: "C-VDD:"},
            no_series: {cover: "CB0:", agree: "T-DQ:"}, wide: {agree: "T-CA:"}, unused: {decision: "unused_edge_nets:", cover: "ALERT_n:"},
            moved: {decision: "no_termination:"}, status: {agree: "T-CA:"}, rail: {agree: "C-VPP:"}, node: {agree: "T-CK0-C:"},
            ten: {agree: "B-TEN:"}, bus: {agree: "E-PADS:"}, metal: {agree: "E-PADS:"}, more_pads: {agree: "E-PADS:"}, no_event: {decision: "edge_only_to:", cover: "EVENT_n:"},
            few: {agree: "C-VDD:"}, cut: {cover: "A0:", agree: "T-CA:"},
        }
        text = (ROOT / "spec/rules.json").read_text(encoding="utf-8")
        with tempfile.TemporaryDirectory() as d:
            path = pathlib.Path(d) / "rules.json"
            shutil.copy(ROOT / "spec/requirements.csv", d)
            path.write_text(text, encoding="utf-8")
            self.assertEqual(check_spec.check_rules(path), [])
            for change, codes in cases.items():
                with self.subTest(change.__name__):
                    rules = json.loads(text)
                    change(rules)
                    path.write_text(json.dumps(rules), encoding="utf-8")
                    first = {}
                    for line in check_spec.check_rules(path):
                        first.setdefault(line.split()[0], line)
                    self.assertEqual(set(first), set(codes), first)
                    for code, word in codes.items():
                        self.assertIn(f" {word}", first[code])
            rules = json.loads(text)
            del by_id(rules, "termination", "T-CK0")["farads_max"]
            path.write_text(json.dumps(rules), encoding="utf-8")
            with self.assertRaisesRegex(CannotCheck, "T-CK0"):      # the design check could not use it
                check_spec.check_rules(path)

    def test_spec_form(self):
        header = check_spec.COLUMNS["limits.csv"]
        with tempfile.TemporaryDirectory() as d:
            path = pathlib.Path(d) / "limits.csv"
            for body, codes in {
                f"{header}\nL1,t,q,c,1,2,V,Doc,Rev. A,7,sourced\nL2,t,q,c,1,2,V,,,,proposed\n": [],
                f"{header}\nL1,t,q,c,1,2,V,Doc,Rev. A,,sourced\n": ["SPEC-SOURCE"],
                f"{header}\nL1,t,q,c,1,2,V,Doc,Rev. A,7,certain\n": ["SPEC-STATUS"],
                f"{header}\nL1,t,q,c,1,2,V,,,,derived\nL1,t,q,c,1,2,V,,,,derived\n": ["SPEC-ID"],
                f"{header}\nL1,t,q\n": ["SPEC-COLUMNS"],
                f"{header}\n": ["SPEC-EMPTY"],
                "": ["SPEC-COLUMNS"],
            }.items():
                path.write_text(body, encoding="utf-8")
                self.assertEqual([p.split()[0] for p in check_spec.check_csv(path)], codes, body)

    def test_spec_parts(self):
        """Heights and capacitor parts, on small tables. Nothing here reads spec/."""
        def table(name, *rows):
            out = io.StringIO()
            writer = csv.DictWriter(out, check_spec.COLUMNS[name].split(","), restval="x", lineterminator="\n")
            writer.writeheader()
            writer.writerows(rows)
            return out.getvalue()

        def needs(value="1.20 max", unit="mm", ids=("D-COMP", "C-A", "T-K-C", "T-R", "P-SPARE")):
            return table("requirements.csv", *({"id": i, "value": value, "unit": unit, "status": "sourced"} for i in ids))

        def part(number, ids, value, height="0.50"):
            return {"part_number": number, "ids": ids, "value": value, "height_max_mm": height}

        def parts(height="0.50", ids="C-A", value="22u"):
            return table("parts.csv", part("C0805C226M9PACTU", ids, value, height), part("SMALL", "T-K-C", "0.1u"),
                         part("BIG", "C-A; P-SPARE", "22u"), part("SERIES", "T-R", "series"))

        def chips(height, fits="yes"):
            return table("chips.csv", {"part_number": "CHIP", "height_max_mm": height, "fits_footprint": fits})

        def wrong(number, key, limits, found):
            return f"PART-VALUE {number}: expected {limits} F for {key}, found {found!r}"

        def rules(low):
            return json.dumps({"capacitors": [{"id": "C-A", "farads_min": low, "farads_max": 22e-6}],
                               "termination": [{"id": "T-R"}, {"id": "T-K", "farads_min": 1e-8, "farads_max": 1e-7}]})

        good = {"requirements.csv": needs(), "limits.csv": table("limits.csv", {"status": "proposed"}),
                "chips.csv": chips("1.20"), "parts.csv": parts(), "rules.json": rules(22e-6)}
        no_number = "PART-HEIGHT C0805C226M9PACTU: expected its largest height in mm as a plain number, found "
        no_limit = "PART-LIMIT D-COMP: expected '<number> max' in mm in requirements.csv, found "
        no_parts = [f"PART-NONE {key}: expected at least one part in parts.csv, found none" for key in ("C-A", "T-K-C")]
        remark = "REMARK CHIP: its height in chips.csv is 'not verified', so it was not compared with D-COMP"
        columns = f"SPEC-COLUMNS parts.csv: expected {check_spec.COLUMNS['parts.csv']}, found "
        cases = [       # what is different from the good tables (None: no such file), and every line that is printed before OK
            ({}, []),
            ({"parts.csv": parts("1.40")}, ["PART-HEIGHT C0805C226M9PACTU: 1.40 mm, D-COMP allows 1.20 mm"]),
            ({"parts.csv": parts("1.20")}, []),
            ({"parts.csv": parts("1.21")}, ["PART-HEIGHT C0805C226M9PACTU: 1.21 mm, D-COMP allows 1.20 mm"]),
            ({"parts.csv": parts("1.40"), "requirements.csv": needs("1.50 max")}, []),      # the limit is not in the program
            *(({"parts.csv": parts(h)}, [no_number + repr(h)]) for h in ("", "1.2 typ", "1,20", "high", "-1.00", "0", "nan")),
            ({"parts.csv": parts(ids="C-B")}, ["PART-ID C0805C226M9PACTU: expected ids of requirements.csv, found 'C-B'"]),
            ({"parts.csv": table("parts.csv", part("SMALL", "T-K-C", "0.1u"), part("BIG", "C-A", "22u") | {"page": ""})},
             ["SPEC-SOURCE parts.csv line 3: expected a page, found nothing"]),
            ({"requirements.csv": needs(ids=("C-A", "T-K-C", "T-R", "P-SPARE"))}, [no_limit + "'no such line '"]),
            ({"requirements.csv": needs("about 1.20")}, [no_limit + "'about 1.20 mm'"]),
            ({"requirements.csv": needs(unit="inch")}, [no_limit + "'1.20 max inch'"]),
            ({"chips.csv": chips("1.40")}, ["PART-HEIGHT CHIP: 1.40 mm, D-COMP allows 1.20 mm"]),
            ({"chips.csv": chips("1.40", "no")}, []),
            ({"chips.csv": chips("not verified")}, [remark]),
            ({"parts.csv": parts("not verified")}, [no_number + "'not verified'"]),     # these words are for chips.csv only
            *(({"chips.csv": chips(h)}, [no_number.replace("C0805C226M9PACTU", "CHIP") + repr(h)])
              for h in ("", "1,40", "1.2 typ", "0", "unknown", "Not verified")),
            ({"chips.csv": chips("1.40", "Yes")}, ["SPEC-STATUS chips.csv line 2: expected one of no, not verified, yes, found 'Yes'"]),
            # One wrong part beside a right one. T-K-C allows a range, C-A one value. A spare place has no rule.
            *(({"parts.csv": parts(value=v)}, [wrong("C0805C226M9PACTU", "C-A", "2.2e-05 to 2.2e-05", v)])
              for v in ("10u", "22n", "22", "", "series")),
            ({"parts.csv": parts(ids="C-A; T-K-C")}, [wrong("C0805C226M9PACTU", "T-K-C", "1e-08 to 1e-07", "22u")]),
            ({"parts.csv": parts(ids="P-SPARE", value="10u")}, []),
            ({"rules.json": rules(1e-9).replace("2.2e-05", "1e-09")},
             [wrong(n, "C-A", "1e-09 to 1e-09", "22u") for n in ("C0805C226M9PACTU", "BIG")]),
            ({"rules.json": rules(22e-6).replace("T-K", "T-Z")}, [no_parts[1].replace("T-K", "T-Z")]),
            ({"parts.csv": table("parts.csv")}, ["SPEC-EMPTY parts.csv: expected at least one line, found none", *no_parts]),
            ({"parts.csv": ""}, [columns, *no_parts]),
            ({"parts.csv": None}, ["SPEC-UNREADABLE parts.csv: FileNotFoundError"]),
        ]
        for change, wanted in cases:
            with self.subTest(change), tempfile.TemporaryDirectory() as d:
                for name, text in (good | change).items():
                    if text is not None:
                        (pathlib.Path(d) / name).write_text(text, encoding="utf-8")
                out = io.StringIO()
                # check_rules needs a complete rules file and has tests of its own.
                with contextlib.redirect_stdout(out), mock.patch.object(check_spec, "check_rules", lambda path: []), \
                        mock.patch.object(sys, "argv", ["check_spec.py", d]):
                    code = check_spec.main()
                lines = out.getvalue().splitlines()
                failed = any(not line.startswith("REMARK ") for line in wanted)
                self.assertEqual(code, 1 if failed else 0, lines)
                self.assertEqual([x.split(": [Errno")[0] for x in lines], wanted if failed else [*wanted, "OK"])


if __name__ == "__main__":
    unittest.main()
