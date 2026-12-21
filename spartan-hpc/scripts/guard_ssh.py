#!/usr/bin/env python3
"""PreToolUse hook for the spartan-hpc skill.

Reads the hook JSON on stdin and prints a permission decision when a Bash
command that reaches the `hpc` host breaks a house rule. No output means no
decision. Run as: python3 -I guard_ssh.py

Deny: ssh without BatchMode, interactive ssh, tunnels, detached processes.
Ask:  sbatch (or the repo wrapper hpc_sbatch), srun, salloc, scancel, scontrol changes, deletes, rsync --delete.
The sbatch, scancel and scontrol asks are lifted by SPARTAN_JOBS_OK=1 or by
the user typing `spartan: allow jobs` (`spartan: ask jobs` relocks).
"""
import json
import os
import re
import shlex
import sys

HINT = ("To stop these prompts this session, type: spartan: allow jobs "
        "(as its own message)")
SEPARATORS = {";", "&&", "||", "|", "&", "(", ")", "`", "done", "fi", "}"}
SSH_ARG_CHARS = "oiplFJLRDEbcemOQSWwB"
DENY_WORDS = {"tmux", "screen", "nohup", "disown"}
SCONTROL_READ = {"show", "ping", "version", "listpids", "getaddrs"}
DELETERS = {"unlink", "rmdir", "shred", "truncate"}
JOB_RUNNERS = {"srun", "salloc"}
SUBMITTERS = {"sbatch", "hpc_sbatch"}  # hpc_sbatch: the repo wrapper (reference/hpc-env.md)
TUNNEL_FLAGS = set("fNLRDW")
ASSIGN = re.compile(r"^[A-Za-z_][A-Za-z0-9_]*=")
KEYWORDS = {"do", "then", "else", "elif", "while", "until", "if", "!", "{",
            "time", "command", "exec", "sudo"}
SHELLS = {"bash", "sh", "zsh", "dash", "ksh"}
# wrapper -> flags that take an argument
WRAPPERS = {
    "env": {"-u", "-C", "-S"},
    "nice": {"-n"},
    "timeout": {"-k", "-s"},
    "ionice": {"-c", "-n", "-p", "-P", "-u"},
    "stdbuf": {"-i", "-o", "-e"},
    "xargs": {"-n", "-L", "-P", "-I", "-d", "-a", "-E", "-s"},
}
SBATCH_SHORT_ARG = {"-" + c for c in "pAtnNcJoeDdwxaqGMLCSmbBF"}
SBATCH_LONG_ARG = {"--" + w for w in (
    "partition account time nodes ntasks cpus-per-task mem mem-per-cpu job-name "
    "output error chdir dependency array gres qos constraint export mail-type "
    "mail-user begin nodelist exclude wrap ntasks-per-node gpus signal "
    "reservation cpus-per-gpu gpus-per-node gpus-per-task mem-per-gpu "
    "ntasks-per-core threads-per-core tmp nice comment deadline licenses "
    "mincpus open-mode input time-min").split()}
SBATCH_BOOL = {"--" + w for w in (
    "parsable hold wait quiet verbose exclusive requeue no-requeue contiguous "
    "overcommit oversubscribe").split()}
RSYNC_DELETE = re.compile(r"^--(del(e(t(e.*)?)?)?|remove-source-files)$")


def strip_arith(text):
    """Replace each $((...)) arithmetic span with 0."""
    out, i = [], 0
    while True:
        k = text.find("$((", i)
        if k < 0:
            out.append(text[i:])
            return "".join(out)
        depth, j = 0, k + 1
        while j < len(text):
            if text[j] == "(":
                depth += 1
            elif text[j] == ")":
                depth -= 1
                if depth == 0:
                    break
            j += 1
        out.append(text[i:k] + "0")
        i = j + 1


def substitutions(word):
    """Inner text of each $(...) and `...` inside a word."""
    found, i = [], 0
    while True:
        k = word.find("$(", i)
        if k < 0:
            break
        depth, j = 1, k + 2
        while j < len(word) and depth:
            depth += {"(": 1, ")": -1}.get(word[j], 0)
            j += 1
        found.append(word[k + 2:j - 1 if depth == 0 else j])
        i = k + 2
    found += re.findall(r"`([^`]*)`", word)
    return found


def tokenize(text):
    text = strip_arith(text.replace("\\\n", " "))
    lex = shlex.shlex(text, posix=True, punctuation_chars="();<>|&\n`")
    lex.whitespace = " \t\r"
    lex.whitespace_split = True
    return list(lex)


def split_simple(tokens):
    """Split tokens into simple commands; each is (words, separator_after)."""
    out, cur = [], []
    for tok in tokens:
        if tok in SEPARATORS or (tok and set(tok) == {"\n"}):
            if cur:
                out.append((cur, tok))
            cur = []
        else:
            cur.append(tok)
    if cur:
        out.append((cur, ""))
    return out


def base(word):
    return word.rsplit("/", 1)[-1]


def skip_wrapper(name, words, i):
    takes = WRAPPERS[name]
    while i < len(words):
        w = words[i]
        if name == "env" and ASSIGN.match(w):
            i += 1
        elif w == "--":
            i += 1
            break
        elif w.startswith("-") and len(w) > 1:
            i += 2 if w in takes else 1
        else:
            break
    if name == "timeout":
        i += 1  # the duration
    return i


def strip_prefixes(words):
    """Drop assignments, shell keywords and wrapper commands before the command word."""
    i = 0
    while i < len(words):
        w = words[i]
        if ASSIGN.match(w) or w in KEYWORDS:
            i += 1
        elif base(w) in WRAPPERS:
            i = skip_wrapper(base(w), words, i + 1)
        else:
            break
    return words[i:]


def c_script(args):
    """The script given to `-c` of a shell, '' if -c has none, None without -c."""
    for idx, a in enumerate(args):
        if a.startswith("-") and not a.startswith("--") and "c" in a[1:]:
            return args[idx + 1] if idx + 1 < len(args) else ""
        if not a.startswith("-"):
            return None
    return None


def is_hpc_host(tok):
    return tok == "hpc" or tok.endswith("@hpc")


def parse_ssh(args):
    """Return (batchmode_ok, host, remote_words, tunnel, control) for ssh args."""
    batch, tunnel, control = None, False, False
    i = 0
    while i < len(args):
        a = args[i]
        if a.startswith("-") and len(a) > 1:
            i += 1
            for j in range(1, len(a)):
                c = a[j]
                if c in TUNNEL_FLAGS:
                    tunnel = True
                if c == "O":
                    control = True
                if c in SSH_ARG_CHARS:
                    val = a[j + 1:]
                    if not val and i < len(args):
                        val = args[i]
                        i += 1
                    if c == "o":
                        v = val.strip()
                        if re.match(r"(?i)^(local|remote|dynamic)forward\b|^forkafterauthentication\b", v):
                            tunnel = True
                        m = re.match(r"(?i)^batchmode[= ]\s*(\w+)$", v)
                        if m and batch is None:
                            batch = m.group(1).lower() in ("yes", "true")
                    break
            continue
        return bool(batch), a, args[i + 1:], tunnel, control
    return bool(batch), None, [], tunnel, control


def sbatch_test_only(args):
    """True when --test-only comes before the script name."""
    i = 0
    while i < len(args):
        a = args[i]
        if a == "--test-only":
            return True
        if not a.startswith("-"):
            return False
        if a in SBATCH_SHORT_ARG or a in SBATCH_LONG_ARG:
            i += 2
        elif (a.startswith("--") and "=" not in a and a not in SBATCH_BOOL
              and i + 1 < len(args) and not args[i + 1].startswith("-")):
            i += 2  # unknown long option: assume its value follows
        else:
            i += 1
    return False


def deny_detached(findings, what):
    findings.append((
        "deny",
        "'%s' would leave a process running on Spartan. Submit long-running work "
        "with sbatch and keep each ssh call short." % what,
        False,
    ))


HEREDOC = re.compile(r"""<<(-?)[ \t]*(?:'([^'\n]*)'|"([^"\n]*)"|(\\?)([A-Za-z_][A-Za-z0-9_]*))""")


def extract_heredocs(text):
    """Cut heredoc bodies out of text.

    Returns (text without bodies, [(quoted, body)]). The operator line stays.
    An unterminated heredoc takes the rest of the text.
    """
    out, bodies, pending = [], [], []
    i, n, q = 0, len(text), None
    while i < n:
        c = text[i]
        if q == "'":
            out.append(c)
            q = None if c == "'" else q
            i += 1
        elif q == '"':
            if c == "\\" and i + 1 < n:
                out.append(text[i:i + 2])
                i += 2
                continue
            out.append(c)
            q = None if c == '"' else q
            i += 1
        elif c == "\\" and i + 1 < n:
            out.append(text[i:i + 2])
            i += 2
        elif c in "'\"":
            q = c
            out.append(c)
            i += 1
        elif text.startswith("<<<", i):
            out.append("<<<")
            i += 3
        elif text.startswith("<<", i) and HEREDOC.match(text, i):
            m = HEREDOC.match(text, i)
            delim = m.group(2) if m.group(2) is not None else (
                m.group(3) if m.group(3) is not None else m.group(5))
            quoted = m.group(2) is not None or m.group(3) is not None or bool(m.group(4))
            pending.append((m.group(1) == "-", quoted, delim))
            out.append(m.group(0))
            i = m.end()
        elif c == "\n" and pending:
            out.append("\n")
            i += 1
            for strip, quoted, delim in pending:
                lines = []
                while i < n:
                    j = text.find("\n", i)
                    line = text[i:] if j < 0 else text[i:j]
                    i = n if j < 0 else j + 1
                    if (line.lstrip("\t") if strip else line) == delim:
                        break
                    lines.append(line)
                bodies.append((quoted, "\n".join(lines)))
            pending = []
        else:
            out.append(c)
            i += 1
    return "".join(out), bodies


def classify_text(text, findings, remote, inherited=()):
    text, bodies = extract_heredocs(strip_arith(text.replace("\\\n", " ")))
    for quoted, body in bodies:
        if not quoted:  # expanded: only its substitutions run
            for inner in substitutions(body):
                classify_text(inner, findings, remote)
    stdin_bodies = [b for _, b in bodies] + list(inherited)
    try:
        tokens = tokenize(text)
    except ValueError:
        classify_regex(text, findings, remote)
        return
    if remote and "&" in tokens:
        deny_detached(findings, "&")
    for words, _sep in split_simple(tokens):
        for w in words:
            if "$(" in w or "`" in w:
                for inner in substitutions(w):
                    classify_text(inner, findings, remote)
        classify_words(words, findings, remote, stdin_bodies)


def classify_words(words, findings, remote, bodies=()):
    words = strip_prefixes(words)
    if not words:
        return
    cmd, args = base(words[0]), words[1:]
    if cmd in SHELLS:
        script = c_script(args)
        if script is not None:
            classify_text(script, findings, remote)
        elif remote:
            shell_stdin(findings, bodies)
        return
    if remote:
        classify_remote_cmd(cmd, args, findings)
    else:
        classify_local_cmd(cmd, args, findings, bodies)


def shell_stdin(findings, bodies):
    findings.append((
        "ask", "a shell reading stdin on Spartan; check what it runs.", False))
    for body in bodies:
        classify_text(body, findings, True)


def classify_remote_cmd(cmd, args, findings):
    if cmd in DENY_WORDS:
        deny_detached(findings, cmd)
    elif cmd in SUBMITTERS and not sbatch_test_only(args):
        findings.append(("ask", "sbatch submits a job to Spartan.", True))
    elif cmd in JOB_RUNNERS:
        findings.append(("ask", "%s starts a job on Spartan." % cmd, True))
    elif cmd == "scancel":
        findings.append(("ask", "scancel cancels jobs on Spartan.", True))
    elif cmd == "scontrol":
        sub = next((a for a in args if not a.startswith("-")), "")
        if sub not in SCONTROL_READ:
            findings.append(("ask", "scontrol %s changes a job on Spartan." % (sub or "(interactive)"), True))
    elif cmd == "rm" or cmd in DELETERS:
        findings.append(("ask", "%s deletes files on Spartan." % cmd, False))
    elif cmd == "find" and (
        "-delete" in args
        or any(a in ("-exec", "-execdir", "-ok", "-okdir") and k + 1 < len(args)
               and base(args[k + 1]) == "rm" for k, a in enumerate(args))
    ):
        findings.append(("ask", "find deletes files on Spartan.", False))


def classify_local_cmd(cmd, args, findings, bodies=()):
    if cmd == "ssh":
        batch, host, remote, tunnel, control = parse_ssh(args)
        if host is None or not is_hpc_host(host):
            return
        if not batch:
            findings.append((
                "deny",
                "ssh to hpc needs BatchMode so it cannot hang on a prompt: "
                "rerun as ssh -o BatchMode=yes hpc '<command>'.",
                False,
            ))
        if tunnel:
            findings.append((
                "deny",
                "Rule 1 bans tunnels, port forwards and background ssh (-f -N -L -R -D -W): "
                "run one short command per call, as ssh -o BatchMode=yes hpc '<command>'.",
                False,
            ))
        if not remote and (control or tunnel):
            return
        if not remote:
            findings.append((
                "deny",
                "Interactive ssh to hpc is not allowed: run one command per call, "
                "as ssh -o BatchMode=yes hpc '<command>'.",
                False,
            ))
            return
        cut = next((k for k, w in enumerate(remote) if re.match(r"^\d*[<>]", w)), None)
        if cut == 0:  # only a redirect: the remote login shell reads stdin
            shell_stdin(findings, bodies)
            return
        classify_text(" ".join(remote), findings, True, bodies)
    elif cmd in ("rsync", "scp"):
        if not any(a.startswith("hpc:") or "@hpc:" in a for a in args):
            return
        if cmd == "rsync" and any(RSYNC_DELETE.match(a) for a in args):
            findings.append((
                "ask", "rsync --delete or --remove-source-files removes files.", False))


def classify_regex(text, findings, remote=False):
    """Fallback for text shlex cannot parse. It only asks, never denies."""
    found = []
    if not remote:
        if not re.search(r"\b(ssh|rsync|scp)\b", text):
            return
        if re.search(r"\bssh\b", text) and not re.search(r"(?i)batchmode[= ]\s*(yes|true)", text):
            found.append((
                "ask",
                "ssh to hpc needs BatchMode: rerun as ssh -o BatchMode=yes hpc '<command>'.",
                False,
            ))
    for w in DENY_WORDS:
        if re.search(r"\b%s\b" % w, text):
            found.append(("ask", "'%s' would leave a process running on Spartan; "
                          "submit long-running work with sbatch." % w, False))
    if re.search(r"\b(hpc_)?sbatch\b(?!.*--test-only)", text, re.S):
        found.append(("ask", "sbatch submits a job to Spartan.", True))
    if re.search(r"\b(srun|salloc)\b", text):
        found.append(("ask", "srun or salloc starts a job on Spartan.", True))
    if re.search(r"\bscancel\b", text):
        found.append(("ask", "scancel cancels jobs on Spartan.", True))
    if re.search(r"\bscontrol\s+(?!(show|ping|version|listpids|getaddrs)\b)\w", text):
        found.append(("ask", "scontrol changes a job on Spartan.", True))
    if (re.search(r"\b(rm|unlink|rmdir|shred|truncate)\b", text) or "--del" in text
            or re.search(r"\bfind\b.*(-delete|-exec(dir)?\s+rm)", text, re.S)):
        found.append(("ask", "The command deletes files on Spartan.", False))
    if not found:
        found.append((
            "ask",
            "The command mentions hpc but could not be parsed; check it before it runs.",
            False,
        ))
    findings.extend(found)


STRIP = re.compile(
    r"<(system-reminder|pasted_content|task-notification|(?:local-)?command-[\w-]+)\b[^>]*>.*?</\1[^>]*>",
    re.S,
)


def typed_text(entry):
    if entry.get("type") != "user" or entry.get("isMeta") is True:
        return None
    if entry.get("isSidechain") is True or entry.get("isCompactSummary") is True:
        return None
    content = (entry.get("message") or {}).get("content")
    if isinstance(content, str):
        return content
    if isinstance(content, list) and content and all(
        isinstance(b, dict) and b.get("type") == "text" for b in content
    ):
        return "\n".join(b.get("text", "") for b in content)
    return None


def unlocked(transcript_path):
    if os.environ.get("SPARTAN_JOBS_OK") == "1":
        return True
    if not transcript_path:
        return False
    state = False
    try:
        with open(transcript_path, encoding="utf-8") as fh:
            for line in fh:
                try:
                    entry = json.loads(line)
                except ValueError:
                    continue
                if not isinstance(entry, dict):
                    continue
                text = typed_text(entry)
                if text is None:
                    continue
                whole = STRIP.sub("", text).strip().lower()
                if whole == "spartan: allow jobs":
                    state = True
                elif whole == "spartan: ask jobs":
                    state = False
    except OSError:
        return False
    return state


def emit(decision, reason):
    print(json.dumps({"hookSpecificOutput": {
        "hookEventName": "PreToolUse",
        "permissionDecision": decision,
        "permissionDecisionReason": reason,
    }}))


def main():
    command = ""
    try:
        data = json.load(sys.stdin)
        if data.get("tool_name") not in (None, "Bash"):
            return
        command = (data.get("tool_input") or {}).get("command") or ""
        if "hpc" not in command:
            return
        findings = []
        classify_text(command, findings, False)
        denies = [r for lvl, r, _ in findings if lvl == "deny"]
        if denies:
            emit("deny", " ".join(dict.fromkeys(denies)))
            return
        asks = [(r, u) for lvl, r, u in findings if lvl == "ask"]
        if asks and any(u for _, u in asks) and unlocked(data.get("transcript_path")):
            asks = [(r, u) for r, u in asks if not u]
        if asks:
            parts = []
            for r, u in dict.fromkeys(asks):
                parts.append(r + (" " + HINT if u else ""))
            emit("ask", " ".join(dict.fromkeys(parts)))
    except Exception as exc:  # noqa: BLE001
        if "hpc" in command:
            emit("ask", "spartan guard error: %s" % exc)


if __name__ == "__main__":
    try:
        main()
    except BaseException:  # noqa: BLE001  a hook must never exit non-zero
        pass
    sys.exit(0)
