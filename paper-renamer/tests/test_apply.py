import csv
import json
import os
import subprocess
import sys
from pathlib import Path

import pytest

SCRIPT = Path(__file__).resolve().parent.parent / "scripts" / "apply.py"


def run(tmp_path, *args):
    env = {**os.environ, "PAPER_RENAMER_TRASH": str(tmp_path / "trash")}
    return subprocess.run([sys.executable, "-I", str(SCRIPT), *args], capture_output=True,
                          text=True, env=env, cwd=tmp_path)


def plan(tmp_path, data):
    p = tmp_path / "plan.json"
    p.write_text(json.dumps(data))
    return str(p)


@pytest.fixture
def lib(tmp_path):
    d = tmp_path / "lib"
    d.mkdir()
    (d / "a.pdf").write_bytes(b"A")
    (d / "b.pdf").write_bytes(b"B")
    return d


def names(d):
    return sorted(p.name for p in d.iterdir())


def test_dry_run_changes_nothing(tmp_path, lib):
    r = run(tmp_path, plan(tmp_path, {"rename": [[str(lib / "a.pdf"), "New A.pdf"]]}))
    assert r.returncode == 0 and "Dry run only." in r.stdout
    assert names(lib) == ["a.pdf", "b.pdf"]


def test_apply_renames_logs_and_undo_restores(tmp_path, lib):
    pl = plan(tmp_path, {"rename": [[str(lib / "a.pdf"), "New A.pdf"], [str(lib / "b.pdf"), "New B.pdf"]]})
    log = tmp_path / "log.csv"
    r = run(tmp_path, pl, "--apply", "--log", str(log))
    assert r.returncode == 0, r.stderr
    assert names(lib) == ["New A.pdf", "New B.pdf"]
    assert (lib / "New A.pdf").read_bytes() == b"A"
    rows = list(csv.DictReader(log.open()))
    assert [(x["action"], x["old"], x["new"]) for x in rows] == [
        ("renamed", str(lib / "a.pdf"), str(lib / "New A.pdf")),
        ("renamed", str(lib / "b.pdf"), str(lib / "New B.pdf"))]
    r = run(tmp_path, "--undo", str(log))
    assert r.returncode == 0 and r.stdout.count("restored") == 2
    assert names(lib) == ["a.pdf", "b.pdf"]
    assert (lib / "a.pdf").read_bytes() == b"A"


def test_apply_requires_new_log(tmp_path, lib):
    pl = plan(tmp_path, {"rename": [[str(lib / "a.pdf"), "N.pdf"]]})
    assert run(tmp_path, pl, "--apply").returncode != 0
    (tmp_path / "log.csv").write_text("x")
    assert run(tmp_path, pl, "--apply", "--log", str(tmp_path / "log.csv")).returncode != 0
    assert names(lib) == ["a.pdf", "b.pdf"]


def test_collision_between_two_files_refused(tmp_path, lib):
    pl = plan(tmp_path, {"rename": [[str(lib / "a.pdf"), "Same.pdf"], [str(lib / "b.pdf"), "same.PDF"]]})
    r = run(tmp_path, pl, "--apply", "--log", str(tmp_path / "log.csv"))
    assert r.returncode != 0 and "two files would get this name" in r.stderr
    assert names(lib) == ["a.pdf", "b.pdf"] and not (tmp_path / "log.csv").exists()


def test_existing_target_refused(tmp_path, lib):
    pl = plan(tmp_path, {"rename": [[str(lib / "a.pdf"), "b.pdf"]]})
    r = run(tmp_path, pl, "--apply", "--log", str(tmp_path / "log.csv"))
    assert r.returncode != 0 and "target already exists" in r.stderr
    assert (lib / "b.pdf").read_bytes() == b"B" and (lib / "a.pdf").exists()


def test_name_over_255_bytes_refused(tmp_path, lib):
    long_ok = "x" * 251 + ".pdf"      # exactly 255 bytes
    long_bad = "é" * 126 + ".pdf"     # 252 + 4 = 256 bytes, only 130 characters
    assert len(long_ok.encode()) == 255 and len(long_bad.encode()) == 256
    r = run(tmp_path, plan(tmp_path, {"rename": [[str(lib / "a.pdf"), long_bad]]}))
    assert r.returncode != 0 and "too long (256 bytes)" in r.stderr
    assert (lib / "a.pdf").exists()
    r = run(tmp_path, plan(tmp_path, {"rename": [[str(lib / "a.pdf"), long_ok]]}))
    assert r.returncode == 0


def test_trash_uses_env_directory_and_undo_restores(tmp_path, lib):
    (lib / "a copy.pdf").write_bytes(b"A")
    pl = plan(tmp_path, {"trash": [[str(lib / "a copy.pdf"), str(lib / "a.pdf")]]})
    log = tmp_path / "log.csv"
    r = run(tmp_path, pl, "--apply", "--log", str(log))
    assert r.returncode == 0, r.stderr
    assert not (lib / "a copy.pdf").exists()
    assert names(tmp_path / "trash") == ["a copy.pdf"]
    assert run(tmp_path, "--undo", str(log)).returncode == 0
    assert (lib / "a copy.pdf").read_bytes() == b"A"


def refused(tmp_path, lib, pairs, message):
    pl = plan(tmp_path, {"trash": [[str(a), str(b)] for a, b in pairs]})
    log = tmp_path / "log.csv"
    r = run(tmp_path, pl, "--apply", "--log", str(log))
    assert r.returncode != 0 and message in r.stderr
    assert not log.exists() and not (tmp_path / "trash").exists()
    for p in lib.rglob("*.pdf"):
        assert p.exists()


def test_trash_refuses_non_identical_file(tmp_path, lib):
    (lib / "a copy.pdf").write_bytes(b"different")
    refused(tmp_path, lib, [(lib / "a copy.pdf", lib / "a.pdf")], "not an identical copy in the same folder")
    assert (lib / "a copy.pdf").read_bytes() == b"different" and (lib / "a.pdf").read_bytes() == b"A"


def test_trash_refuses_identical_copy_in_another_folder(tmp_path, lib):
    other = tmp_path / "other"
    other.mkdir()
    (other / "a copy.pdf").write_bytes(b"A")
    refused(tmp_path, lib, [(other / "a copy.pdf", lib / "a.pdf")], "not an identical copy in the same folder")
    assert (other / "a copy.pdf").exists() and (lib / "a.pdf").exists()


def test_trash_refuses_kept_copy_also_listed_for_trash(tmp_path, lib):
    (lib / "a copy.pdf").write_bytes(b"A")
    (lib / "a copy2.pdf").write_bytes(b"A")
    refused(tmp_path, lib, [(lib / "a copy.pdf", lib / "a copy2.pdf"), (lib / "a copy2.pdf", lib / "a.pdf")],
            "kept copy is also being trashed")
    assert len(list(lib.glob("a*.pdf"))) == 3


def test_trash_refuses_missing_duplicate(tmp_path, lib):
    refused(tmp_path, lib, [(lib / "gone.pdf", lib / "a.pdf")], "bad duplicate pair")
    assert (lib / "a.pdf").exists()
