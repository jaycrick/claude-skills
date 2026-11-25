#!/usr/bin/env python3
"""Extract text, metadata and hashes from PDFs, and print a digest.

  extract.py OUT.json FOLDER_OR_PDF... [--recursive] [--chars N]
  extract.py OUT.json --show START END [--chars N]
"""
import argparse, hashlib, json, os, re, subprocess, sys
from collections import defaultdict

def run(cmd):
    try:
        return subprocess.run(cmd, capture_output=True, timeout=60).stdout.decode("utf-8", "replace")
    except subprocess.TimeoutExpired:
        return ""

def find(paths, recursive):
    for p in map(os.path.abspath, paths):
        if os.path.isfile(p):
            yield p
            continue
        if not os.path.isdir(p):
            sys.exit(f"Not found: {p}")
        for folder, dirs, files in os.walk(p):
            dirs.sort()
            if not recursive:
                dirs.clear()
            for f in sorted(files):
                if f.lower().endswith(".pdf"):
                    yield os.path.join(folder, f)

def extract(path):
    info = run(["pdfinfo", path])
    def field(name):
        m = re.search(rf"^{name}:[ \t]+(.*)$", info, re.M)
        return m.group(1).strip() if m else ""
    digest = hashlib.sha256()
    with open(path, "rb") as fh:
        for block in iter(lambda: fh.read(1 << 20), b""):
            digest.update(block)
    return {"path": path, "pages": field("Pages"), "title": field("Title"),
            "author": field("Author"), "subject": field("Subject"),
            "sha256": digest.hexdigest(),
            "text": run(["pdftotext", "-l", "6", path, "-"])}

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("out")
    ap.add_argument("paths", nargs="*")
    ap.add_argument("--recursive", action="store_true")
    ap.add_argument("--show", nargs=2, type=int, metavar=("START", "END"))
    ap.add_argument("--chars", type=int, default=600)
    a = ap.parse_args()
    if a.show:
        with open(a.out) as fh:
            docs = json.load(fh)
        start, end = a.show
    else:
        docs = [extract(p) for p in find(a.paths, a.recursive)]
        with open(a.out, "w") as fh:
            json.dump(docs, fh)
        start, end = 0, min(len(docs), 20)
    for i in range(start, min(end, len(docs))):
        d = docs[i]
        print(f"## [{i}] {d['path']}\n{d['pages']} pages | Title: {d['title'][:200]} | "
              f"Author: {d['author'][:150]} | Subject: {d['subject'][:150]}")
        print(re.sub(r"\s+", " ", d["text"])[:a.chars] or "(no text: probably a scan)")
    groups = defaultdict(list)
    for d in docs:
        groups[d["sha256"]].append(d["path"])
    for g in groups.values():
        if len(g) > 1:
            print("IDENTICAL:", " | ".join(g))
    print(f"{len(docs)} PDFs total")

if __name__ == "__main__":
    main()
