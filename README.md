# claude-skills

Personal skills for Claude Code.

| Skill | What it does |
|---|---|
| [paper-renamer](paper-renamer/SKILL.md) | Renames papers and textbooks to `Authors - Year - Title [Edition].pdf` |
| [spartan-hpc](spartan-hpc/SKILL.md) | Writes, submits, monitors and audits Slurm jobs on Spartan (University of Melbourne HPC) within its usage policies |

## Install

Link a skill into your personal skills folder (run from the repo root):

    mkdir -p ~/.claude/skills
    ln -s "$PWD/paper-renamer" ~/.claude/skills/paper-renamer
    ln -s "$PWD/spartan-hpc" ~/.claude/skills/spartan-hpc

Then start a new Claude Code session and type `/paper-renamer <folder>`, or just ask Claude to rename the papers in a folder.

`paper-renamer` needs Python 3 and Poppler (`brew install poppler`). It was written for macOS.

`spartan-hpc` needs a Spartan account and an SSH host alias named `hpc` that logs in with a key (no password prompt):

    Host hpc
        Hostname spartan.hpc.unimelb.edu.au
        User <your Spartan username>

Claude then runs single commands over that alias and asks before submitting or cancelling jobs or deleting anything.
Ask it for a job on Spartan, or to audit the Slurm scripts of the repo you are in.
