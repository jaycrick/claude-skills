#!/usr/bin/env python3
"""Safely apply a rename plan. Dry run unless --apply is given.

  apply.py plan.json
  apply.py plan.json --apply --log log.csv
  apply.py --undo log.csv

plan.json: {"rename": [[old_abs, new_name_or_abs]], "trash": [[duplicate_abs, kept_abs]]}
"""
import argparse, csv, filecmp, json, os, shutil, sys, unicodedata

TRASH = os.path.expanduser(os.environ.get("PAPER_RENAMER_TRASH", "~/.Trash"))
BAD = set(':?*"<>|\\')

def key(path):  # macOS and Windows treat case variants as the same file
    return unicodedata.normalize("NFD", path).casefold()

def same(a, b):
    return os.path.exists(a) and os.path.exists(b) and os.path.samefile(a, b)

def check(plan):
    renames, trash, errors = [], [], []
    for old, new in plan.get("rename", []):
        if not os.path.isabs(new):
            new = os.path.join(os.path.dirname(old), new)
        if old != new:
            renames.append((old, new))
    sources = [o for o, _ in renames] + [d for d, _ in plan.get("trash", [])]
    if len(set(map(key, sources))) != len(sources):
        errors.append("a file is listed more than once")
    for dup, keep in plan.get("trash", []):
        if not (os.path.isfile(dup) and os.path.isfile(keep)) or same(dup, keep):
            errors.append(f"bad duplicate pair: {dup} / {keep}")
        elif os.path.dirname(dup) != os.path.dirname(keep) or not filecmp.cmp(dup, keep, shallow=False):
            errors.append(f"not an identical copy in the same folder: {dup}")
        elif key(keep) in {key(d) for d, _ in plan["trash"]}:
            errors.append(f"kept copy is also being trashed: {keep}")
        else:
            trash.append(dup)
    targets = set()
    for old, new in renames:
        name = os.path.basename(new)
        if not os.path.isfile(old):
            errors.append(f"missing: {old}")
        if not os.path.isdir(os.path.dirname(new)):
            errors.append(f"no such folder: {os.path.dirname(new)}")
        if BAD & set(name):
            errors.append(f"invalid character: {name}")
        if len(name.encode()) > 255:
            errors.append(f"too long ({len(name.encode())} bytes): {name}")
        if not name.lower().endswith(".pdf"):
            errors.append(f"missing .pdf: {name}")
        if key(new) in targets:
            errors.append(f"two files would get this name: {new}")
        targets.add(key(new))
        if os.path.exists(new) and not same(old, new):
            errors.append(f"target already exists: {new}")
    return renames, trash, errors

def free_path(folder, name):
    stem, ext = os.path.splitext(name)
    path, n = os.path.join(folder, name), 1
    while os.path.exists(path):
        n += 1
        suffix = f" {n}{ext}"
        short = stem.encode()[:255 - len(suffix.encode())].decode("utf-8", "ignore")
        path = os.path.join(folder, short + suffix)
    return path

def move(old, new):
    if os.path.exists(new) and not same(old, new):
        sys.exit(f"Refusing to overwrite: {new}")
    if same(old, new):
        os.rename(old, new)  # change of capitalisation only
    else:
        shutil.move(old, new)

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("plan", nargs="?")
    ap.add_argument("--apply", action="store_true")
    ap.add_argument("--log")
    ap.add_argument("--undo")
    a = ap.parse_args()
    if a.undo:
        with open(a.undo, newline="", encoding="utf-8") as fh:
            rows = list(csv.DictReader(fh))
        for row in reversed(rows):
            if os.path.exists(row["new"]):
                move(row["new"], row["old"])
                print("restored", row["old"])
            else:
                print("SKIPPED, not found:", row["new"])
        return
    if not a.plan:
        ap.error("give a plan file or --undo LOG")
    with open(a.plan, encoding="utf-8") as fh:
        renames, trash, errors = check(json.load(fh))
    for d in trash:
        print("TRASH ", d)
    for old, new in renames:
        moved = os.path.dirname(old) != os.path.dirname(new)
        print(f"{os.path.basename(old)}\n  -> {new if moved else os.path.basename(new)}")
    if errors:
        sys.exit("Nothing changed. Problems:\n" + "\n".join(errors))
    print(f"{len(renames)} to rename, {len(trash)} to trash")
    if not a.apply:
        print("Dry run only.")
        return
    if not a.log or os.path.exists(a.log):
        sys.exit("--apply needs --log pointing to a new file")
    with open(a.log, "x", newline="", encoding="utf-8") as fh:
        log = csv.writer(fh)
        log.writerow(["action", "old", "new"])
        if trash:
            os.makedirs(TRASH, exist_ok=True)
        jobs = [("trashed", d, None) for d in trash] + [("renamed", o, n) for o, n in renames]
        for action, old, new in jobs:
            new = new or free_path(TRASH, os.path.basename(old))
            move(old, new)
            log.writerow([action, old, new])
            fh.flush()
    print("Done. Log:", a.log)

if __name__ == "__main__":
    main()
