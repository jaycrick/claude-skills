# claude-skills

Personal skills for Claude Code.

| Skill | What it does |
|---|---|
| [paper-renamer](paper-renamer/SKILL.md) | Renames papers and textbooks to `Authors - Year - Title [Edition].pdf` |

## Install

Link a skill into your personal skills folder (run from the repo root):

    mkdir -p ~/.claude/skills
    ln -s "$PWD/paper-renamer" ~/.claude/skills/paper-renamer

Then start a new Claude Code session and type `/paper-renamer <folder>`, or just ask Claude to rename the papers in a folder.

`paper-renamer` needs Python 3 and Poppler (`brew install poppler`). It was written for macOS.
