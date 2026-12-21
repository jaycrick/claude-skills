# claude-skills

Personal skills for Claude Code.

| Skill | What it does |
|---|---|
| [math-prose](math-prose/SKILL.md) | The writing standard for mathematical prose: statements, symbols in sentences, notation and proofs, in papers, notes and slides |
| [math-tex](math-tex/SKILL.md) | The typesetting standard for mathematics in LaTeX: displays, line breaks, fences, numbering and cross-references, checked in the source and the PDF |
| [paper-renamer](paper-renamer/SKILL.md) | Renames papers and textbooks to `Authors - Year - Title [Edition].pdf` |
| [plan-build](plan-build/SKILL.md) | Opus writes a stepwise plan (or critiques a draft one), Sonnet subagents build it one step at a time, and a fresh read-only Sonnet reviewer checks each step against the plan |
| [rig-proj](rig-proj/SKILL.md) | Manages R projects with rig (`rproj.toml`, `rproj.lock`, `.rvenv`): packages, upgrades, running scripts, tests and Quarto, CI, and converting from renv |
| [sci-prose](sci-prose/SKILL.md) | The writing standard for READMEs, docs, docstrings, Quarto narrative, changelogs and comments in research repos |
| [sci-review](sci-review/SKILL.md) | Reviews a research codebase against the practice for its profile (paper, library or data) across nine dimensions, then cleans it up through `plan-build` while checking results stay intact |
| [spartan-hpc](spartan-hpc/SKILL.md) | Writes, submits, monitors and audits Slurm jobs on Spartan (University of Melbourne HPC) within its usage policies |

## Install

Link a skill into your personal skills folder (run from the repo root):

    mkdir -p ~/.claude/skills
    ln -s "$PWD/math-prose" ~/.claude/skills/math-prose
    ln -s "$PWD/math-tex" ~/.claude/skills/math-tex
    ln -s "$PWD/paper-renamer" ~/.claude/skills/paper-renamer
    ln -s "$PWD/plan-build" ~/.claude/skills/plan-build
    ln -s "$PWD/rig-proj" ~/.claude/skills/rig-proj
    ln -s "$PWD/sci-prose" ~/.claude/skills/sci-prose
    ln -s "$PWD/sci-review" ~/.claude/skills/sci-review
    ln -s "$PWD/spartan-hpc" ~/.claude/skills/spartan-hpc

`plan-build` also has a reviewer agent; link it into your personal agents folder:

    mkdir -p ~/.claude/agents
    ln -s "$PWD/plan-build/agents/plan-reviewer.md" ~/.claude/agents/plan-reviewer.md

Then start a new Claude Code session and type `/paper-renamer <folder>`, or just ask Claude to rename the papers in a folder.

`plan-build` runs only when typed: `/plan-build <task>`, `/plan-build` followed by a draft plan to critique before it is built, or `/plan-build <plan file>` to resume an approved plan where its Log stops.
Start it from an Opus session.
When the task leaves decisions open, it interviews you with the `grilling` skill before planning, if that skill is installed.
Plans are written to `~/.claude/plans/`, and the plan changes only with your approval.

It uses three roles:

- The lead is your session, Opus at high effort. It plans, runs every Acceptance check, commits each step, and is the only role that talks to you.
- A fresh Sonnet builder implements each step. Steps tagged `mechanical` go to Haiku at low effort.
- A fresh read-only Sonnet reviewer at high effort checks each step except those tagged `mechanical`, then the whole build once at the end. It sees the plan and the diff, not the builder's report. Its agent definition limits it to the Read, Grep and Glob tools; without the agent linked, plan-build uses a built-in agent type.

The lead reads the full diff for steps tagged `critical` or `mechanical`, and otherwise the diff stat and the hunks the reviewer flagged.
Each step that adds behaviour or fixes a bug names its test seams in the plan, and approving the plan confirms them.
Builders write those tests first, with the `tdd` skill, and fix bugs from a failing test, with `diagnosing-bugs`, when those skills are installed.
Steps tagged `parallel` run together, each in its own git worktree, and the lead cherry-picks their commits back in step order.
Sonnet builds to save tokens.
The reviewer is fresh so it has not seen the builder's reasoning, and it is Sonnet because it runs on every step.
Forks are not used, because they run on the lead's model and carry the whole conversation.
Review findings that need a fix go back to the same builder, at most two rounds, then to you.

`sci-review` runs only when typed.
Type `/sci-review` to infer the profile from the repo, `/sci-review library` to name it, `/sci-review paper +handoff` to add the handoff checks, or `/sci-review release` for the release checklist.
Add a path or a focus after the profile if you want one.
The profiles are `paper`, `library` and `data`, and the add-ons are `+handoff` and `release`.
It needs `plan-build` linked alongside it, and it uses `sci-prose` for the prose dimension.
Its tooling table covers Python, R, Julia, shell and Wolfram Language, with a fuller guide for R that relies on `rig-proj`.

`sci-review` draws on five papers:

- Wilson et al. (2014), "Best Practices for Scientific Computing" (doi:10.1371/journal.pbio.1001745), for the shared code dimensions.
- Wilson et al. (2017), "Good enough practices in scientific computing" (doi:10.1371/journal.pcbi.1005510), for how far to take each practice, and for the `paper` and `data` profiles.
- Sandve et al. (2013), "Ten Simple Rules for Reproducible Computational Research" (doi:10.1371/journal.pcbi.1003285), for the `paper` profile.
- Hunter-Zinck et al. (2021), "Ten simple rules on writing clean and reliable open-source scientific software" (doi:10.1371/journal.pcbi.1009481), for the `library` profile.
- Barker et al. (2022), "Introducing the FAIR Principles for research software" (doi:10.1038/s41597-022-01710-x), for the release checklist and the `data` profile.

`sci-prose` loads by itself when Claude writes or reviews documentation in a research repo.
Its rules come from the Google developer documentation style guide and three rules from ASD-STE100 Simplified Technical English.
It hands text with equations to `math-prose`.

`math-prose` and `math-tex` load by themselves when Claude writes or reviews mathematics, and each can be typed: `/math-prose <file or folder>` or `/math-tex <file or folder>`.
Both review by default and edit when asked.
`math-prose` covers the wording; `math-tex` covers the LaTeX source and, when a PDF sits beside it, the typeset page.
Papers and notes get the full rules; beamer slides get a lighter set.
`math-tex` needs Python 3 and `chktex`, and its default bibliography setup needs `biblatex-ext` and `biber`.

The two draw on four sources:

- Halmos (1970), "How to Write Mathematics", L'Enseignement Mathématique 16, 123-152.
- Hwang (1995), "Writing in the Age of LaTeX", Notices of the AMS 42(8), 878-882.
- Swanson (1999), *Mathematics into Type*, updated edition, American Mathematical Society.
- Krantz (2001), *Handbook of Typography for the Mathematical Sciences*, Chapman & Hall/CRC.

Where the sources disagree, the skills state one choice: every display is numbered and punctuated, fences have explicit sizes and nest as `{[(())]}`, and the differential, Euler's number and the imaginary unit are upright.

`rig-proj` loads by itself in any repo with an `rproj.toml`.
It needs [rig](https://rig.r-lib.org) and describes rig 0.11.1, where `rig proj` is experimental; it tells Claude to check the installed version and trust `rig proj --help` over its own text.

`paper-renamer` needs Python 3 and Poppler (`brew install poppler`). It was written for macOS.

`spartan-hpc` needs a Spartan account and an SSH host alias named `hpc` that logs in with a key (no password prompt):

    Host hpc
        Hostname spartan.hpc.unimelb.edu.au
        User <your Spartan username>

Claude then runs single commands over that alias.

The skill carries a PreToolUse hook in its frontmatter, active once the skill has loaded in a session.
It asks before `sbatch` (and the `scripts/hpc_sbatch` wrapper), `scancel`, `scontrol` changes, `srun`, `salloc`, `rm`-style deletes and `rsync --delete`.
It refuses ssh without `BatchMode`, tunnels and detached processes (`tmux`, `nohup`, a trailing `&`).
To lift the job prompts for one session, start Claude with `SPARTAN_JOBS_OK=1 claude`, or type `spartan: allow jobs` as its own message.
`spartan: ask jobs` restores them.
Deletes always ask.
The hook needs the skill linked at `~/.claude/skills/spartan-hpc`, as in Install.

Ask it for a job on Spartan, or to audit the Slurm scripts of the repo you are in.

### Citing Spartan

If you use Spartan to obtain results for a publication, Research Computing Services asks that you acknowledge it, which helps them show research impact and secure funding for expansion and user support.
Include this sentence in the acknowledgements section of your paper:

> This research was supported by The University of Melbourne's Research Computing Services and the Petascale Campus.

## Tests

Run the tests from the repo root; they need pytest:

    python3 -m pytest -q math-tex/tests paper-renamer/tests spartan-hpc/tests

## Licence

The skills are released under the [MIT License](LICENSE).
