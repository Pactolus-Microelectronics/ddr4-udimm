# SPDX-License-Identifier: Apache-2.0
"""Tests of the checks.   python -m unittest discover -s checks -v

KiCadChain is the proof that the checks catch a fault: KiCad itself reads each test circuit and exports the
netlist. It needs docker. Without docker it is skipped on a desk, but on GitHub Actions it fails.
The other tests need only Python. They give the checker netlists that are written here, for faults that have no
sheet of their own.
"""
import csv
import json
import os
import pathlib
import re
import shutil
import subprocess
import sys
import tempfile
import unittest
from xml.sax.saxutils import quoteattr

ROOT = pathlib.Path(__file__).resolve().parent.parent
sys.path[:0] = [str(ROOT / "checks"), str(ROOT / "checks" / "fixtures")]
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
        for case, line in EXPECTED.items():
            with self.subTest(case):
                code, out, all_ = self.run_design(ROOT / "checks/fixtures" / case / "fixture.kicad_sch", case)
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
        self.assertEqual(len(wanted), 288 + 78 - 4 + 8 + 2 * len(make_fixtures.PARTS))
        self.assertEqual({ref for ref, (_, fitted) in nl.parts.items() if not fitted}, make_fixtures.NOT_FITTED)
        self.assertEqual(nl.net_of, wanted)

    def test_unreadable_sheet_is_not_a_pass(self):
        sheet = self.out / "broken.kicad_sch"
        sheet.write_text("(kicad_sch (version 20260306)", encoding="utf-8")
        code, out, all_ = self.run_design(sheet, "broken")
        self.assertNotEqual(code, 0, all_)
        self.assertNotIn("PASS", out)


class Checker(unittest.TestCase):
    """The checker alone, run as a program, on netlists written here."""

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
        """dnp, fit: parts that are not fitted, or are, other than in the good circuit."""
        dnp = (make_fixtures.NOT_FITTED | set(dnp)) - set(fit)
        nets = {}
        for (ref, pad), net in pads.items():
            nets.setdefault(net or f"unconnected-({ref}-Pad{pad})", []).append((ref, pad))
        xml = ["<export><components>"]
        for ref, value in values.items():
            prop = f'<property name="{mark}"/>' if ref in dnp else ""
            xml.append(f"<comp ref={quoteattr(ref)}><value>{value}</value>{prop}</comp>")
        xml.append("</components><nets>")
        for net, members in nets.items():
            nodes = "".join(f"<node ref={quoteattr(r)} pin={quoteattr(p)}/>" for r, p in members)
            xml.append(f"<net name={quoteattr(net)}>{nodes}</net>")
        xml.append("</nets></export>")
        path = self.dir / "netlist.xml"
        path.write_text("".join(xml) if netlist is None else netlist, encoding="utf-8")
        files = {"netlist": path, "edge": EDGE, "balls": BALLS, "rules": RULES} | files
        args = [x for k, v in files.items() for x in (f"--{k}", v)]
        r = subprocess.run([sys.executable, ROOT / "checks/check_design.py", *args], capture_output=True, encoding="utf-8")
        self.assertEqual(r.stderr, "")
        self.last = r.stdout
        return r.returncode, errors(r.stdout)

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
                                ("TEN", None), ("ZQ", "VSS"), ("ZQ", None)):
            with self.subTest(function, wrong=wrong):
                pads, values = self.circuit()
                pads[self.ball(function)] = wrong
                self.expect_one("ZQ-RES U1." if function == "ZQ" else "BALL-NET U1.", pads, values)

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
            ("R22 to another pad", {("U10", "7"): None, ("U10", "1"): "U10_EVENT"}, {}),
            ("another pad as well", {("U10", "1"): "U10_EVENT"}, {}),
            ("a second part on the edge net", {("C99", "1"): "EVENT_n", ("C99", "2"): "VSS"}, {}),
            ("two resistors in a row", {("R22", "2"): "MID", ("R99", "1"): "MID", ("R99", "2"): "U10_EVENT"}, {}),
            ("the resistor ends in the air", {("U10", "7"): None}, {}),
            ("pad 7 wired to VSS behind R22", {("U10", "7"): "VSS", ("R22", "2"): "VSS"}, {}),
            ("the edge pad is missing from the net", {("J1", "78"): None}, {}),
        ):
            with self.subTest(about):
                more = {ref: "0" for ref, _ in change if ref in ("C99", "R99")}
                self.expect_one("EDGE-ONLY EVENT_n", good | change, values | more, **options)
        self.expect_one("EDGE-NET J1.78: expected EVENT_n, found VSS", good | {("J1", "78"): "VSS"}, values, dnp=["R22"])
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

    def test_termination_across_the_pair(self):
        pads, values = self.circuit()
        terms = json.loads(RULES.read_text(encoding="utf-8"))["termination"]
        path = self.rules(termination=[terms[0], terms[1] | {"form": "direct"}])
        self.expect_one("TERM-MISSING T-TEST-CK0", pads, values, rules=path)
        pads |= {("R9", "1"): "CK0_t", ("R9", "2"): "CK0_c"}
        self.assertEqual(self.check(pads, values | {"R9": "75"}, rules=path), (0, []))

    def test_capacitors(self):
        pads, values = self.circuit()
        self.expect_one("CAP-VALUE C-TEST-VDD", pads, values | {"C2": "15n"})
        self.expect_one("CAP-VALUE C-TEST-VPP", pads, values | {"C4": "3.3"})
        for mark in ("dnp", "exclude_from_bom", "exclude_from_board"):
            self.expect_one("CAP-MISSING C-TEST-VDD", pads, values, dnp=["C2"], mark=mark)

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
                       for key in ("zq", "series", "unused_edge_nets", "edge_only_to")),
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
        """The form check of spec/rules.json must refuse what the design check could not use."""
        rules = json.loads(RULES.read_text(encoding="utf-8"))
        rules["parts"]["dram"] = check_spec.DRAMS
        with tempfile.TemporaryDirectory() as d:
            path = pathlib.Path(d) / "rules.json"
            path.write_text(json.dumps(rules), encoding="utf-8")
            self.assertEqual(check_spec.check_rules(path), [])
            for change in ({"edge_only_to": []}, {"unused_edge_nets": rules["unused_edge_nets"] | {"nets": ["ODT1"]}}):
                path.write_text(json.dumps(rules | change), encoding="utf-8")
                self.assertEqual([p.split()[0] for p in check_spec.check_rules(path)], ["SPEC-DECISION"])
            del rules["termination"][1]["farads_max"]
            path.write_text(json.dumps(rules), encoding="utf-8")
            with self.assertRaisesRegex(CannotCheck, "T-TEST-CK0"):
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


if __name__ == "__main__":
    unittest.main()
