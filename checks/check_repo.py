# SPDX-License-Identifier: Apache-2.0
"""Two checks on which files are in the repository.

  python checks/check_repo.py archive    archive/v1 holds version 1 unchanged
  python checks/check_repo.py strays     no KiCad file lies where no check would look at it

Exit codes: 0 = fine, 1 = a problem was found, 2 = the check could not run.

What they do not prove: "archive" compares the files with a commit, not with what was ever published elsewhere.
"strays" knows only the three file types of a KiCad project.
"""
import subprocess
import sys

V1 = "9759e2403d6d4aeaadf42aef7c131d39c64cebed"  # the last commit of version 1 on main
DESIGN = "hardware/ddr4-udimm.kicad_sch"
KICAD = (".kicad_sch", ".kicad_pcb", ".kicad_pro")


def git(*args):
    return subprocess.run(["git", *args], capture_output=True, check=True, encoding="utf-8").stdout


def tree(commit):
    """{path: "mode id"} of every file in a commit. The id is a hash of the content."""
    out = {}
    for line in git("ls-tree", "-r", "-z", commit).split("\0")[:-1]:
        about, path = line.split("\t", 1)
        mode, _, blob = about.split()
        out[path] = f"{mode} {blob}"
    return out


def archive():
    """Every file below archive/v1 is the file of version 1 with the same path, and no path of version 1 is gone: it is
    in the archive, or still at its old place. A file at its old place (README.md and so on) may have been edited."""
    now, old = tree("HEAD"), tree(V1)
    kept = {p.removeprefix("archive/v1/"): i for p, i in now.items() if p.startswith("archive/v1/")}
    if not kept:
        return ["ARCHIVE-MISSING archive/v1: expected the files of version 1, found none"]
    problems = [f"ARCHIVE-CHANGED archive/v1/{p}: expected {old.get(p, 'no such file')}, found {i}"
                for p, i in kept.items() if old.get(p) != i]
    problems += [f"ARCHIVE-LOST {p}: expected in archive/v1 or at its old place, found in neither"
                 for p in old if p not in kept and p not in now]
    print(f"compared {len(kept)} archived files with {V1}")
    return problems


def strays(paths):
    """KiCad files may be in the archive, in the test circuits, and, once the design exists, in its folder."""
    allowed = ("archive/", "checks/fixtures/") + (("hardware/",) if DESIGN in paths else ())
    return [f"STRAY-KICAD {p}: expected {DESIGN} and its project only, found a KiCad file that no check reads"
            for p in paths if p.endswith(KICAD) and not p.startswith(allowed)]


def main():
    try:
        if sys.argv[1:] == ["archive"]:
            problems = archive()
        elif sys.argv[1:] == ["strays"]:
            problems = strays(list(tree("HEAD")))
        else:
            print(__doc__)
            return 2
    except (OSError, subprocess.CalledProcessError) as e:
        print(f"CANNOT-CHECK {e} {getattr(e, 'stderr', '')}")
        return 2
    print("\n".join(problems) or "OK")
    return 1 if problems else 0


if __name__ == "__main__":
    sys.exit(main())
