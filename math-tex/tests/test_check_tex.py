import re
import subprocess
import sys
from pathlib import Path

import pytest

HERE = Path(__file__).parent
SCRIPT = HERE.parent / "scripts" / "check_tex.py"
FIX = HERE / "fixtures"


def run(fixture, *flags):
    r = subprocess.run([sys.executable, "-I", str(SCRIPT), *flags, str(FIX / fixture)],
                       capture_output=True, text=True, check=True)
    findings = {(int(n), c) for n, c in re.findall(r"^\S+:(\d+): \[(\w+)\]", r.stdout, flags=re.M)}
    findings |= {(0, c) for c in re.findall(r"^preamble: \[(\w+)\]", r.stdout, flags=re.M)}
    profile = re.search(r"^profile: (\w+)", r.stdout, flags=re.M).group(1)
    return profile, findings


# (line, code) pairs; preamble findings have line 0.
TYPESET = {(7, "M1"), (7, "R1"), (8, "F1"), (8, "N1"), (8, "P1"), (10, "M2"), (10, "P1")}
PROSE = {(7, "W1"), (7, "W2")}
PROSE_BAD = PROSE | {(7, "X1")}
UNNUM = {(7, "N1"), (7, "P1")}


@pytest.mark.parametrize("fixture,flags,profile,found", [
    ("clean.tex", [], "paper", set()),
    ("slides_clean.tex", [], "slides", set()),
    ("typeset_bad.tex", [], "paper", TYPESET),
    # slides drops only N1 and P1; every other check stays on
    ("typeset_bad.tex", ["--profile", "slides"], "slides", {x for x in TYPESET if x[1] not in ("N1", "P1")}),
    ("prose_bad.tex", [], "paper", PROSE_BAD),
    ("paper_unnum.tex", [], "paper", UNNUM),
    ("slides_unnum.tex", [], "slides", set()),
    ("slides_unnum.tex", ["--profile", "paper"], "paper", {(8, "N1"), (8, "P1")}),
    ("paper_unnum.tex", ["--profile", "slides"], "slides", set()),
    ("typeset_bad.tex", ["--only", "tex"], "paper", TYPESET),
    ("typeset_bad.tex", ["--only", "prose"], "paper", set()),
    ("prose_bad.tex", ["--only", "prose"], "paper", PROSE),
    ("prose_bad.tex", ["--only", "tex"], "paper", {(7, "X1")}),
    ("undefined_macros.tex", [], "paper", {(0, "M0")}),
    # \int_0^1 (limits glued to \int) must still count as an integral: bare dx and missing \diff.
    ("integral_limits.tex", [], "paper", {(0, "M0"), (6, "M2"), (6, "E1")}),
])
def test_findings(fixture, flags, profile, found):
    got_profile, got = run(fixture, *flags)
    assert got_profile == profile
    assert got == found


def test_undefined_macros_reports_both_names():
    r = subprocess.run([sys.executable, "-I", str(SCRIPT), str(FIX / "undefined_macros.tex")],
                       capture_output=True, text=True, check=True)
    assert "[M0] \\diff" in r.stdout and "[M0] \\eu" in r.stdout


def test_only_prose_skips_preamble_check():
    assert run("undefined_macros.tex", "--only", "prose")[1] == set()


def test_no_files_exits_nonzero(tmp_path):
    r = subprocess.run([sys.executable, "-I", str(SCRIPT), str(tmp_path)], capture_output=True, text=True)
    assert r.returncode != 0
