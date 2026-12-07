#!/usr/bin/env python3
"""Print pages of the Spartan HPC section of the RCS Knowledge Hub as plain text.

    fetch_wiki.py                 list the pages (id, last updated, title)
    fetch_wiki.py --all           print every page
    fetch_wiki.py scheduling gpu  print pages whose title contains any of the words
    fetch_wiki.py 958398465       print a page by id

Standard library only. The wiki is public; no credentials are sent.
"""

import html
import json
import re
import sys
import urllib.parse
import urllib.request

BASE = "https://rcs-knowledge-hub.atlassian.net/wiki/rest/api/content"
ROOT = "880345089"  # "Spartan HPC"
CHANGE_LOG = "957415436"


def get(path, **params):
    url = f"{BASE}/{path}?{urllib.parse.urlencode(params)}"
    request = urllib.request.Request(url, headers={"User-Agent": "spartan-wiki-reader"})
    with urllib.request.urlopen(request, timeout=60) as response:
        return json.load(response)


def list_pages():
    pages, start = [], 0
    while True:
        batch = get(f"{ROOT}/descendant/page", limit=200, start=start, expand="version,ancestors")
        results = batch.get("results", [])
        for page in results:
            parents = [a["title"] for a in page.get("ancestors", [])]
            if "Spartan HPC" in parents:
                parents = parents[parents.index("Spartan HPC") + 1 :]
            pages.append(
                {
                    "id": page["id"],
                    "updated": page.get("version", {}).get("when", "")[:10],
                    "title": " / ".join(parents + [page["title"]]),
                }
            )
        if len(results) < 200:
            return sorted(pages, key=lambda p: p["title"].lower())
        start += 200


def to_text(markup):
    text = re.sub(r"(?s)<(script|style)[^>]*>.*?</\1>", "", markup)
    text = re.sub(r"(?i)<h([1-6])[^>]*>", lambda m: "\n\n" + "#" * int(m.group(1)) + " ", text)
    text = re.sub(r"(?i)</t[dh]>\s*", " | ", text)
    text = re.sub(r"(?i)<li[^>]*>", "\n- ", text)
    text = re.sub(r"(?i)<(br|/p|/tr|/h[1-6]|/pre|/div)[^>]*>", "\n", text)
    text = re.sub(r"<[^>]+>", "", text)
    text = html.unescape(text)
    text = re.sub(r"[ \t\xa0]+", " ", text)
    text = re.sub(r"\n\s*\n+", "\n", text)
    return text.strip()


def print_page(page_id):
    page = get(page_id, expand="body.view,version")
    updated = page.get("version", {}).get("when", "")[:10]
    print(f"\n===== {page['title']} (id {page['id']}, updated {updated})")
    print(to_text(page["body"]["view"]["value"]))


def main(args):
    if args and args[0] in ("-h", "--help"):
        print(__doc__)
        return 0
    pages = list_pages()
    if not args:
        for page in pages:
            marker = "  <- change log" if page["id"] == CHANGE_LOG else ""
            print(f"{page['id']}\t{page['updated']}\t{page['title']}{marker}")
        return 0
    if args == ["--all"]:
        wanted = [p["id"] for p in pages]
    else:
        wanted = []
        for arg in args:
            if arg.isdigit():
                wanted.append(arg)
            else:
                wanted += [p["id"] for p in pages if arg.lower() in p["title"].lower()]
        wanted = list(dict.fromkeys(wanted))
    if not wanted:
        print("No page matched.", file=sys.stderr)
        return 1
    for page_id in wanted:
        print_page(page_id)
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
