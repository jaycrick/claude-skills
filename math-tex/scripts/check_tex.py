#!/usr/bin/env python3
"""Mechanical checks for mathematical LaTeX source.

Usage: check_tex.py [--profile paper|slides] [--only tex|prose] [--chktex] FILE [FILE ...]

Give the files in scope, not a folder, so files the document does not input stay out.
Prints one line per finding as `file:line: [CODE] message`, then a count per code.
Typesetting codes match reference/rules.md in math-tex; the wording codes
(S1, S2, W1, W2, W3) belong to math-prose. --only keeps one group.
--chktex also runs chktex on each file, one line per warning.
Findings are candidates: read the line before reporting it.
"""
import argparse
import os
import re
import subprocess
import sys
from collections import Counter

# \int, \iint, \iiint, \oint; "(?!...)" because \int_0 has no \b between t and _.
INTEGRAL = r"\\(?:i+nt|oint)(?![A-Za-z])"

DISPLAY = ("equation", "align", "gather", "multline", "flalign", "alignat")
INNER = ("split", "aligned", "gathered", "multlined", "alignedat", "cases",
         "dcases", "pmatrix", "bmatrix", "vmatrix", "matrix", "array", "subarray")
VERB = r"(?:=|<|>|\\(?:le|ge|leq|geq|ne|neq|approx|sim|simeq|equiv|coloneq|eqcolon|defeq|to|in|subset|subseteq|ll|gg|propto)\b)"
SIZE = r"\\(?:big|Big|bigg|Bigg)[lrm]?\b"
OPEN = {"(": ")", "[": "]", "\\{": "\\}"}
CLOSE = {v: k for k, v in OPEN.items()}
PROSE = {"S1", "S2", "W1", "W2", "W3"}
FUNCS = "sin|cos|tan|log|ln|exp|lim|max|min|sup|inf|det|ker|dim|arg|gcd"
DEFINE = re.compile(r"\\(?:re|provide)?newcommand|\\def\b|\\Declare\w+|\\let\b|\\NewDocumentCommand")


def strip_comments(text):
    out = []
    for line in text.split("\n"):
        m = re.search(r"(?<!\\)%", line)
        out.append(line[: m.start()] if m else line)
    text = "\n".join(out)

    def blank(m):
        return re.sub(r"[^\n]", " ", m.group(0))

    return re.sub(r"\\begin\{(verbatim|lstlisting|minted)\}.*?\\end\{\1\}", blank, text, flags=re.S)


def brace_arg(text, i):
    """Return (content, end) of the {...} group opening at text[i], or (None, i)."""
    if i >= len(text) or text[i] != "{":
        return None, i
    depth = 0
    for j in range(i, len(text)):
        c = text[j]
        if c == "\\":
            continue
        if c == "{" and (j == 0 or text[j - 1] != "\\"):
            depth += 1
        elif c == "}" and text[j - 1] != "\\":
            depth -= 1
            if depth == 0:
                return text[i + 1 : j], j + 1
    return None, i


class File:
    def __init__(self, path):
        self.path = path
        with open(path, encoding="utf-8", errors="replace") as fh:
            self.raw = fh.read()
        self.text = strip_comments(self.raw)
        m = re.search(r"\\begin\{document\}", self.text)
        self.body_start = m.end() if m else 0
        self.findings = []

    def line(self, pos):
        return self.text.count("\n", 0, pos) + 1

    def add(self, pos, code, msg):
        self.findings.append((self.line(pos), code, msg))

    def in_definition(self, pos):
        a = self.text.rfind("\n", 0, pos) + 1
        b = self.text.find("\n", pos)
        return bool(DEFINE.search(self.text[a : b if b >= 0 else None]))

    def displays(self):
        pat = r"\\begin\{(%s)(\*?)\}(.*?)\\end\{\1\2\}" % "|".join(DISPLAY)
        for m in re.finditer(pat, self.text, flags=re.S):
            if m.start() >= self.body_start:
                yield m.group(1), m.group(2), m.start(3), m.group(3), m.start()
        for m in re.finditer(r"\\\[(.*?)\\\]", self.text, flags=re.S):
            if m.start() >= self.body_start and self.text[m.start() - 1 : m.start()] != "\\":
                yield "\\[", "*", m.start(1), m.group(1), m.start()

    def inlines(self):
        masked = self.text
        for _, _, s, body, _ in self.displays():
            masked = masked[:s] + re.sub(r"[^\n]", " ", body) + masked[s + len(body):]
        for m in re.finditer(r"(?<![\\$])\$(?!\$)((?:\\.|[^$\\])+?)\$", masked, flags=re.S):
            if m.start() >= self.body_start:
                yield m.start(1), m.group(1)
        for m in re.finditer(r"\\\((.*?)\\\)", masked, flags=re.S):
            if m.start() >= self.body_start:
                yield m.start(1), m.group(1)


def rows(body):
    """Yield (offset, row) for rows of a display body split at top-level \\\\."""
    start = 0
    for m in re.finditer(r"\\\\(?:\[[^\]]*\])?", body):
        yield start, body[start : m.start()]
        start = m.end()
    yield start, body[start:]


def clean_tail(s):
    s = re.sub(r"\\label\{[^}]*\}", "", s)
    s = re.sub(r"\\end\{(?:%s)\*?\}" % "|".join(INNER), "", s)
    s = re.sub(r"\\(?:qedhere|,|;|!|quad|qquad)\s*$", "", s.rstrip())
    return s.rstrip()


def check_display(f, env, star, start, body, envpos, profile):
    pre = f.text[max(0, envpos - 200) : envpos]
    if re.search(r"\n[ \t]*\n[ \t]*(?:\\begin\{adjustwidth\}[^\n]*\n[ \t]*)?$", pre):
        f.add(envpos, "B6", "blank line before a display: it starts a new paragraph")
    for sm in re.finditer(r"\\begin\{split\}(.*?)\\end\{split\}", body, flags=re.S):
        inner = sm.group(1)
        for im in re.finditer(r"\\(?:short)?intertext\b", inner):
            f.add(start + sm.start(1) + im.start(), "B4", "intertext inside split: it displaces the number; end the split or use align")
        flat = inner
        while True:
            nxt = re.sub(r"\\begin\{(\w+\*?)\}(?:(?!\\begin\{).)*?\\end\{\1\}", lambda x: re.sub(r"[^\n]", " ", x.group(0)), flat, flags=re.S)
            if nxt == flat:
                break
            flat = nxt
        for o, r in rows(flat):
            depth, amps = 0, 0
            for c in re.sub(r"\\[&{}]", "", r):
                depth += c == "{"
                depth -= c == "}"
                amps += c == "&" and depth == 0
            if amps > 1:
                f.add(start + sm.start(1) + o, "B5", "two & in one split row: split has one alignment point (compile error)")
    if profile != "slides":
        if star or env == "\\[":
            f.add(envpos, "N1", "unnumbered display: use a numbered environment")
        for m in re.finditer(r"\\(?:notag|nonumber)\b", body):
            f.add(start + m.start(), "N1", "number suppressed: every display carries a number")
        tail = clean_tail(body)
        if tail and tail[-1] not in ".,;:":
            f.add(start + len(body.rstrip()), "P1", "display ends without punctuation")
    if env == "equation" and re.fullmatch(r"\s*(?:\\label\{[^}]*\}\s*)?\\begin\{aligned\}.*\\end\{aligned\}\s*[.,;]?\s*(?:\\label\{[^}]*\}\s*)?", body, flags=re.S) and "\\qedhere" not in body:
        f.add(envpos, "B1", "aligned as the whole equation: use split")
    if env in ("align", "flalign", "alignat", "multline"):
        rs = list(rows(body))
        cont = [o for o, r in rs[1:] if re.match(r"\s*&\s*(?:\\qquad|\\quad)?\s*(?:%s|[+\-]|\\times|\\cdot)" % VERB, r)]
        if env == "multline" or (cont and len(cont) == len(rs) - 1):
            f.add(envpos, "B1", "one equation in %s: use equation with split (one number, verbs aligned)" % env)
        elif profile != "slides":
            for o, r in rs[:-1]:
                t = clean_tail(r)
                if t and t[-1] not in ".,;:" and o not in cont:
                    nxt = [o2 for o2, _ in rs if o2 > o]
                    if nxt and nxt[0] not in cont:
                        f.add(start + o + len(r.rstrip()), "P1", "separate equations in one display: end each line with a comma")
    if env == "gather" and profile != "slides":
        for o, r in list(rows(body))[:-1]:
            t = clean_tail(r)
            if t and t[-1] not in ".,;:":
                f.add(start + o + len(r.rstrip()), "P1", "separate equations in one display: end each line with a comma")
    for m in re.finditer(r"(?:%s|[+\-]|\\times|\\cdot)\s*\\\\" % VERB, body):
        if not re.match(r"[-+]?\s*\\\\", body[m.start():]) or body[: m.start()].rstrip()[-1:] not in "({[&":
            f.add(start + m.start(), "B2", "line breaks after an operator: in a display, break before it")


def check_math(f, start, body, inline):
    for m in re.finditer(r"\\(?:big|Big|bigg|Bigg)(?=\s*(?:[()\[\]|.]|\\[{}]|\\[lr]?[vV]ert\b|\\[lr]angle\b))", body):
        f.add(start + m.start(), "F3", "size command without l, r or m: write \\%sl or \\%sr so TeX spaces it as a fence" % (m.group(0)[1:], m.group(0)[1:]))
    for m in re.finditer(r"\\(left|right|middle)\b", body):
        f.add(start + m.start(), "F1", "\\%s: use an explicit size (\\bigl ... \\Biggr) or a paired-delimiter macro" % m.group(1))
    # fence nesting
    stack = []
    scan = body
    for pm in re.finditer(r"\\[hv]?phantom\s*(?=\{)", body):
        arg, end = brace_arg(body, pm.end())
        if arg is not None:
            scan = scan[: pm.start()] + " " * (end - pm.start()) + scan[end:]
    for m in re.finditer(r"\\[{}]|\\[a-zA-Z]+|[()\[\]]", scan):
        t = m.group(0)
        if t in ("\\lbrace",):
            t = "\\{"
        if t in ("\\rbrace",):
            t = "\\}"
        if t in OPEN:
            pre = body[max(0, m.start() - 2) : m.start()]
            if t == "[" and (pre.endswith("\\\\") or re.search(r"\\(?:sqrt|begin\{[a-z]+\})\s*$", body[max(0, m.start() - 20) : m.start()])):
                continue
            inner_parens = sum(1 for s in stack if s == "(")
            if t == "(" and inner_parens >= 2:
                f.add(start + m.start(), "F2", "three levels of parentheses: order fences {[(())]} outward")
            elif t == "[" and "(" in stack:
                f.add(start + m.start(), "F2", "brackets inside parentheses: order fences {[(())]} outward (intervals exempt)")
            elif t == "\\{" and ("(" in stack or "[" in stack):
                f.add(start + m.start(), "F2", "braces inside %s: order fences {[(())]} outward (sets exempt)" % ("parentheses" if "(" in stack else "brackets"))
            stack.append(t)
        elif t in CLOSE and stack:
            stack.pop()
    for m in re.finditer(r"\\(?:mathbb|symbb)\b", body):
        if not f.in_definition(start + m.start()):
            f.add(start + m.start(), "M1", "raw blackboard bold: call it through a macro (\\R, \\E, \\P)")
    for m in re.finditer(r"(?<![\\a-zA-Z])e\^", body):
        f.add(start + m.start(), "M2", "bare e^: use \\eu^{...} or \\exp(...)")
    if re.search(INTEGRAL, body):
        for m in re.finditer(r"(?<![\\a-zA-Z_^{])d\s*(?:[a-zA-Z]\b|\\(?:%s)\b)" % "alpha|beta|gamma|theta|phi|psi|mu|nu|sigma|tau|omega|xi|lambda|rho", body):
            f.add(start + m.start(), "M2", "bare differential d: use \\diff")
    for m in re.finditer(r"\\frac\s*\{\s*d\b|(?<![\\a-zA-Z])\\mathrm\{d\}", body):
        f.add(start + m.start(), "M2", "bare differential d: use \\diff")
    for m in re.finditer(r"\\eu\s*\^", body):
        arg, _ = brace_arg(body, m.end())
        if arg and re.search(r"\\[dt]?frac\b|%s|\\sum\b|\^" % INTEGRAL, arg):
            f.add(start + m.start(), "E1", "exponent holds a fraction, integral, sum or superscript: use \\exp(...)")
    for m in re.finditer(r"[\^_]\s*(?=\{)", body):
        arg, _ = brace_arg(body, m.end())
        if arg and re.search(r"\\[dt]?frac\b", arg):
            f.add(start + m.start(), "R1", "stacked fraction in a sub- or superscript: use a slash with parentheses")
    if inline:
        for m in re.finditer(r"\\d?frac\b", body):
            f.add(start + m.start(), "R1", "stacked fraction in running text: use a slash, or display it")
        for m in re.finditer(r"\\(?:forall|exists|implies|Rightarrow|iff|Leftrightarrow)\b", body):
            f.add(start + m.start(), "W3", "logic symbol in running text: write the word")
    for m in re.finditer(r"(?<![\\a-zA-Z{])(?:%s)(?![a-zA-Z])" % FUNCS, body):
        if not re.search(r"\\(?:text|mathrm|operatorname|label|ref|eqref|cref|tag|intertext|shortintertext)\*?\{[^}]*$", body[: m.start()]):
            f.add(start + m.start(), "M3", "function name in italic: use \\%s or \\operatorname" % m.group(0))
    for m in re.finditer(r"(?:[A-Za-z}]|\\[a-zA-Z]+)\s*(?:\\[bB]igg?l)?\s*[(\[]((?:[^()\[\]]|\([^()]*\))*)[)\]]", body):
        inner = re.sub(r"\\[lr][vV]ert|\\\||\|\|", "", m.group(1))
        if inner.count("|") == 1 and not re.search(r"\\(?:left|right|[bB]igg?[lrm]?)\s*\|", m.group(1)):
            f.add(start + m.start(), "M5", "bare | for \"given\": use \\mid")
    for m in re.finditer(r"\\text(?:rm)?\{(Var|Cov|var|cov|Corr|corr|argmax|argmin|sgn|diag|tr|rank|Pr)\}|\\arg\s*\\(?:max|min)\b", body):
        f.add(start + m.start(), "M3", "operator set as text: declare it with \\DeclareMathOperator")
    for m in re.finditer(r"\\!\s*\\cdot\s*\\!|\\q?quad\s*[,.;]", body):
        f.add(start + m.start(), "K1", "spacing set by hand: let TeX space the symbols")
    for m in re.finditer(r"(?<!\.)\.\.\.(?!\.)", body):
        f.add(start + m.start(), "M4", "typed dots: use \\dots")


def check_prose(f):
    t = f.text
    for m in re.finditer(r"\\end\{(?:equation|align|gather|multline)\*?\}\s*(?:\\end\{adjustwidth\}\s*)?\\end\{proof\}", t):
        opens = list(re.finditer(r"\\begin\{(?:equation|align|gather|multline)\*?\}", t[: m.start()]))
        if opens and "\\qedhere" not in t[opens[-1].start() : m.start()]:
            f.add(m.start(), "Q1", "proof ends in a display: put \\qedhere after the final punctuation, on the last row inside aligned (never inside split)")
    for m in re.finditer(r"\\(?:c|C|eq|auto)?ref\{\s+|\\c?ref\{[^}]*,\s+[^}]*\}", t):
        f.add(m.start(), "X2", "space inside a reference key: the key is not found")
    for m in re.finditer(r"\$\$", t):
        f.add(m.start(), "B3", "$$: use a numbered amsmath environment")
    for m in re.finditer(r"\\begin\{eqnarray\*?\}", t):
        f.add(m.start(), "B3", "eqnarray: use equation with split, align or gather")
    for m in re.finditer(r"\\autoref\b", t):
        f.add(m.start(), "X1", "\\autoref: use \\cref (or a noun and \\eqref for an equation)")
    for m in re.finditer(r"(?<![a-zA-Z])\\ref\{", t):
        if not f.in_definition(m.start()):
            f.add(m.start(), "X1", "bare \\ref: use \\cref (or a noun and \\eqref for an equation)")
    masked = t
    for _, _, s, body, _ in f.displays():
        masked = masked[:s] + re.sub(r"[^\n]", " ", body) + masked[s + len(body):]
    for s, body in f.inlines():
        masked = masked[:s] + re.sub(r"[^\n]", "x", body) + masked[s + len(body):]
    body_txt = masked[f.body_start:]
    off = f.body_start
    for m in re.finditer(r"(?:(?<=[.!?])[ \t]*\n[ \t]*|(?<=[.!?]) +|\n[ \t]*\n[ \t]*)\$", body_txt):
        if re.search(r"(?:\b(?:i\.i\.d|resp|e\.g|i\.e|cf|etc|vs|al|Fig|Eq|Sec|No|approx)|\b[A-Z])\.\s*$", body_txt[max(0, m.start() - 12) : m.start() + 1]):
            continue
        f.add(off + m.end() - 1, "S1", "sentence starts with a symbol: start it with a word")
    for m in re.finditer(r"\$\s*,\s*\$", body_txt):
        around = body_txt[max(0, m.start() - 120) : m.end() + 120]
        if re.search(r"\b(?:where|with|and|for)\b", body_txt[max(0, m.start() - 80) : m.start()]) or around.count("$,") + around.count("$ ,") > 1:
            continue
        f.add(off + m.start(), "S2", "formulas separated only by a comma: put a word between them")
    for pat, code, msg in (
        (r"\b[Aa]ny\b", "W1", '"any": write "each", "every" or "some"'),
        (r"\biff\b", "W2", '"iff": write "if and only if"'),
        (r"\bs\.t\.", "W2", '"s.t.": write "such that"'),
        (r"\bw\.r\.t\.", "W2", '"w.r.t.": write "with respect to"'),
        (r"\b(?:WLOG|wlog|w\.l\.o\.g\.)", "W2", '"WLOG": write "without loss of generality"'),
    ):
        for m in re.finditer(pat, body_txt):
            f.add(off + m.start(), code, msg)


def collect(paths):
    out = []
    for p in paths:
        if os.path.isdir(p):
            for root, _, names in os.walk(p):
                out += [os.path.join(root, n) for n in sorted(names) if n.endswith(".tex")]
        else:
            out.append(p)
    return out


def definitions(files):
    """All text reachable from the files through \\input and \\include."""
    seen, text, queue = set(), [], [f.path for f in files]
    roots = {os.path.dirname(os.path.abspath(f.path)) for f in files}
    while queue:
        p = os.path.abspath(queue.pop())
        if p in seen or not os.path.isfile(p):
            continue
        seen.add(p)
        with open(p, encoding="utf-8", errors="replace") as fh:
            s = strip_comments(fh.read())
        text.append(s)
        for m in re.finditer(r"\\(?:input|include)\{\"?([^}\"]+)\"?\}", s):
            name = m.group(1) if m.group(1).endswith(".tex") else m.group(1) + ".tex"
            for base in {os.path.dirname(p)} | roots:
                queue.append(os.path.join(base, name))
    return "\n".join(text)


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("paths", nargs="+")
    ap.add_argument("--profile", choices=("paper", "slides"))
    ap.add_argument("--only", choices=("tex", "prose"))
    ap.add_argument("--chktex", action="store_true")
    args = ap.parse_args()
    files = [File(p) for p in collect(args.paths)]
    if not files:
        sys.exit("no .tex files found")
    alltext = definitions(files)
    profile = args.profile or ("slides" if re.search(r"\\documentclass(?:\[[^\]]*\])?\{beamer\}", alltext) else "paper")
    print("profile: %s" % profile)
    need = {"diff": re.search(INTEGRAL, alltext), "eu": re.search(r"(?<![\\a-zA-Z])e\^|\\exp\b|\\eu\b", alltext), "iu": re.search(r"\\iu\b", alltext)}
    for name in ("diff", "eu", "iu"):
        if args.only == "prose" or not need[name]:
            continue
        if not re.search(r"\\(?:(?:(?:re)?newcommand|providecommand)\*?\s*\{?\\%s\b|def\\%s\b|DeclareMathOperator\*?\{\\%s\})" % (name, name, name), alltext):
            print("preamble: [M0] \\%s is not defined in these files or the files they input: add assets/macros.tex" % name)
    counts = Counter()
    for f in files:
        for env, star, s, body, envpos in f.displays():
            check_display(f, env, star, s, body, envpos, profile)
            check_math(f, s, body, inline=False)
        for s, body in f.inlines():
            check_math(f, s, body, inline=True)
        check_prose(f)
        if args.only:
            f.findings = [x for x in f.findings if (x[1] in PROSE) == (args.only == "prose")]
        for line, code, msg in sorted(set(f.findings)):
            print("%s:%d: [%s] %s" % (f.path, line, code, msg))
            counts[code] += 1
    if args.chktex and args.only != "prose":
        for f in files:
            out = subprocess.run(["chktex", "-q", "-I0", "-n1", "-n3", "-n11", "-n24", "-n36", "-n44", "-n46",
                                  "-f", "%f:%l: [chktex %n] %m\n", f.path], capture_output=True, text=True).stdout
            tie = [l.split(":")[1] for l in out.splitlines() if "[chktex 2]" in l]
            sys.stdout.write("".join(l + "\n" for l in out.splitlines() if "[chktex 2]" not in l))
            if tie:
                print("%s: [chktex 2] no ~ before a reference or citation, %d lines: %s" % (f.path, len(tie), ", ".join(tie)))
    print("\n" + "  ".join("%s=%d" % kv for kv in sorted(counts.items())) if counts else "\nno findings")


if __name__ == "__main__":
    main()
