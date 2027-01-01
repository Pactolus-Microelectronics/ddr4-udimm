#!/usr/bin/env bash
# SPDX-License-Identifier: Apache-2.0
# The whole check of one schematic: netlist export, comparison with the reference, electrical rules.
#   checks/run_design.sh <schematic> <rules.json> <output folder>
# Run from the repository root; all paths relative to it. The test circuit and the real design use this same script.
# Ends with the exit code of check_design.py if that is not 0, else with that of the electrical rules check.
set -euo pipefail
sch=$1 rules=$2 out=$3
mkdir -p "$out"
rm -f "$out/netlist.xml" "$out/erc.rpt"     # an old result must never be used

checks/kicad-cli.sh sch export netlist --format kicadxml --output "$out/netlist.xml" "$sch"
code=0
python3 checks/check_design.py --netlist "$out/netlist.xml" --edge reference/edge_pins.csv \
  --balls reference/dram_balls_x8.csv --rules "$rules" || code=$?

# --severity-all also counts warnings, and violations that somebody excluded. Exit code 5 of kicad-cli: violations.
erc=0
checks/kicad-cli.sh sch erc --severity-all --exit-code-violations --output "$out/erc.rpt" "$sch" || erc=$?
if [ "$erc" -ne 0 ]; then
  echo "ERC: kicad-cli ended with exit code $erc"
  cat "$out/erc.rpt" || true
else
  # A project can switch checks off. So a pass always shows which ones were off.
  sed -n '/ERC messages/,$p' "$out/erc.rpt"
fi
[ "$code" -ne 0 ] && exit "$code"
exit "$erc"
