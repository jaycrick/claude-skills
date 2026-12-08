# claude-skills

Personal skills for Claude Code.

| Skill | What it does |
|---|---|
| [paper-renamer](paper-renamer/SKILL.md) | Renames papers and textbooks to `Authors - Year - Title [Edition].pdf` |
| [plan-build](plan-build/SKILL.md) | Opus writes a stepwise plan (or critiques a draft one), Sonnet subagents build it one step at a time, and Opus reviews each step against the plan |
| [rig-proj](rig-proj/SKILL.md) | Manages R projects with rig (`rproj.toml`, `rproj.lock`, `.rvenv`): packages, upgrades, running scripts, tests and Quarto, CI, and converting from renv |
| [sci-review](sci-review/SKILL.md) | Reviews a research codebase against scientific computing practice (reuse, modularity, smells, tests, self-documentation, reproducibility) in any language, then cleans it up through `plan-build` while checking results stay intact |
| [spartan-hpc](spartan-hpc/SKILL.md) | Writes, submits, monitors and audits Slurm jobs on Spartan (University of Melbourne HPC) within its usage policies |

## Install

Link a skill into your personal skills folder (run from the repo root):

    mkdir -p ~/.claude/skills
    ln -s "$PWD/paper-renamer" ~/.claude/skills/paper-renamer
    ln -s "$PWD/plan-build" ~/.claude/skills/plan-build
    ln -s "$PWD/rig-proj" ~/.claude/skills/rig-proj
    ln -s "$PWD/sci-review" ~/.claude/skills/sci-review
    ln -s "$PWD/spartan-hpc" ~/.claude/skills/spartan-hpc

Then start a new Claude Code session and type `/paper-renamer <folder>`, or just ask Claude to rename the papers in a folder.

`plan-build` runs only when typed: `/plan-build <task>`, or `/plan-build` followed by a draft plan to critique before it is built.
Start it from an Opus session.
When the task leaves decisions open, it interviews you with the `grilling` skill before planning, if that skill is installed.
Plans are written to `~/.claude/plans/`, and the plan changes only with your approval.

`sci-review` also runs only when typed: `/sci-review`, optionally with a path or a focus.
It needs `plan-build` linked alongside it, and follows Balaban et al. (2021), "Ten simple rules for quick and dirty scientific programming" (doi:10.1371/journal.pcbi.1008549).
Its tooling table covers Python, R, Julia, shell and Wolfram Language, with a fuller guide for R that relies on `rig-proj`.

`rig-proj` loads by itself in any repo with an `rproj.toml`.
It needs [rig](https://rig.r-lib.org) and describes rig 0.11.1, where `rig proj` is experimental; it tells Claude to check the installed version and trust `rig proj --help` over its own text.

`paper-renamer` needs Python 3 and Poppler (`brew install poppler`). It was written for macOS.

`spartan-hpc` needs a Spartan account and an SSH host alias named `hpc` that logs in with a key (no password prompt):

    Host hpc
        Hostname spartan.hpc.unimelb.edu.au
        User <your Spartan username>

Claude then runs single commands over that alias and asks before submitting or cancelling jobs or deleting anything.
Ask it for a job on Spartan, or to audit the Slurm scripts of the repo you are in.
