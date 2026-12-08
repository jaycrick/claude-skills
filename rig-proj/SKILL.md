---
name: rig-proj
description: R projects managed with rig (`rproj.toml`, `rproj.lock`, `.rvenv`). Use whenever a repo has an rproj.toml, and when adding, upgrading or locking R packages, running R scripts, tests or Quarto renders in such a repo, setting up a new R project or its CI, or moving a project from renv to rig. `rig proj` is recent and thinly documented, so read this before reaching for renv, install.packages() or a bare Rscript.
---

# rig projects

[rig](https://rig.r-lib.org) installs R versions, and `rig proj` gives an R project a manifest, a lock file and its own library.
It is to R what uv is to Python, and the uv habits carry over:

| uv | rig | |
|---|---|---|
| `pyproject.toml` | `rproj.toml` | manifest: dependencies and the R requirement |
| `uv.lock` | `rproj.lock` | every package resolved, for several platforms at once |
| `.venv/` | `.rvenv/` | the project library and R wrappers; machine-specific |
| `uv init` | `rig proj init` | |
| `uv add` / `uv remove` | `rig proj add` / `rig proj remove` | |
| `uv lock` | `rig proj lock` | |
| `uv lock --upgrade` | `rig proj lock --upgrade` | |
| `uv sync` | `rig proj sync` | also installs the locked R version |
| `uv run` | `rig run` | |

## Freshness

This file describes rig 0.11.1, where `rig proj` is marked experimental: its commands, manifest format and lock format may change.
The installed binary is the authority.

1. Run `rig --version` before the first rig command of a session.
2. Take flags from `rig proj <command> --help` and `rig run --help`; they carry the full reference text.
3. When the version is above 0.11.1, or the help disagrees with this file, follow the help, read the `rig proj` entries in the [changelog](https://rig.r-lib.org/news.html), and tell the user which statement here is stale.

Web documentation: [project guide](https://rig.r-lib.org/proj-guide.html), [`rig proj` reference](https://rig.r-lib.org/reference/proj.html), [`rig run` reference](https://rig.r-lib.org/reference/run.html).

## Files

| File | Git | Role |
|---|---|---|
| `rproj.toml` | commit | manifest; also holds the project's `version` |
| `rproj.lock` | commit | written by `rig proj lock`; leave it to rig |
| `.Renviron` | commit | rig owns the block between its `rig rvenv` markers; other settings go outside it |
| `.rvenvlib/` | commit | small shim package that points each R session at the project library |
| `.gitignore` | commit | rig adds `/.rvenv/` inside its own marked block |
| `.rvenv/` | ignore | library (`.rvenv/lib`), `bin/R`, `bin/Rscript`, activation scripts; delete and rebuild at will |

A manifest for an analysis repository:

    [project]
    name = "my-analysis"
    version = "1.3.0"
    type = "project"            # "package" when the repo is itself an R package

    [dependencies]
    R = ">= 4.6"
    dplyr = "*"
    cli = ">= 3.6"
    mypkg = { git = "https://github.com/owner/mypkg.git", rev = "<commit sha>" }

    [dependency-groups.dev]     # test, lint and render tooling
    testthat = "*"
    lintr = "*"

    [tool.rig]
    prefer-binary = true
    r-versions = ["4.6"]

## Commands

| Task | Command |
|---|---|
| State of manifest, lock and library (read-only; run after a pull) | `rig proj status` |
| Install R and the locked packages | `rig proj sync` |
| Add a package | `rig proj add dplyr`, `rig proj add 'cli@>= 3.6'`, `rig proj add owner/repo@<ref>` |
| Add test, lint or render tooling | `rig proj add --dev testthat` |
| Remove a package | `rig proj remove dplyr` |
| Apply a hand edit of `rproj.toml` | `rig proj lock`, then `rig proj sync` |
| Upgrade everything | `rig proj lock --upgrade`, then `rig proj sync` |
| Upgrade one package | `rig proj lock -P cli`, then `rig proj sync` |
| Explain why a package is present | `rig proj tree --why <pkg>` |
| Run a script, with arguments | `rig run path/to/script.R arg1 arg2` |
| Evaluate an expression | `rig run -e '<expr>'` |
| Run `R CMD <command>` | `rig run --cmd <command>` |
| Fail when the lock is stale (CI) | `rig proj lock --check` |
| Install exactly the lock, failing when it is stale (CI) | `rig proj sync --locked` |
| Check the library matches the lock, changing nothing | `rig proj sync --frozen --check` |

`add` and `remove` update the manifest, the lock and the library together.
The lock is sticky: a plain `rig proj lock` keeps every pin that still fits the manifest, and only `--upgrade` or `-P` moves versions.
`rig run` works from any directory inside the project, and locks and syncs first when either is out of date.

## Working rules

- **Every package enters through `rig proj add`**, so manifest, lock and library agree. `install.packages()`, `pak` and `renv` calls write to the library behind rig's back: the code then works on this machine and fails on a fresh clone and in CI.
- **Start R through `rig run`**, or from the repository root, where `.Renviron` applies (this is how RStudio and Positron sessions find the library). `R --vanilla` skips `.Renviron` and so runs without the project library.
- **Activate before starting another tool that launches R.** Quarto started from a subdirectory finds the system R and misses the project library; run `. .rvenv/bin/activate` first, or work inside `rig run --shell`. Rendering needs `knitr` and `rmarkdown` in the dev group.
- **Restart open R sessions after `rig proj sync`.**
- **Tests in a repo with no DESCRIPTION**: keep a runner `tests/testthat.R` containing `library(testthat); test_dir("tests/testthat")`, run it with `rig run tests/testthat.R`, and set `TESTTHAT_EDITION=3` in `.Renviron` below rig's block.
- **Git dependencies are pinned to a commit** in the lock, and move only under `--upgrade`. Fetching them in CI needs `GITHUB_PAT` to stay under GitHub's rate limit.
- **Editor and development tools** that are no part of the project (devtools, usethis) belong in rig's shared tools library, kept out of `rproj.toml`; `rig proj --help` gives the current install command.
- **Machine setup without admin rights**: after installing rig, `rig system user-mode` makes R and packages install under the home directory.

## Starting or converting a project

- **New**: inside the git repository, `rig proj init`, then `rig proj add <packages>`, then commit the files marked commit above.
- **From a DESCRIPTION**: `rig proj import`, then `rig proj lock` and `rig proj sync`.
- **From renv**: `rig proj renv import`, then `rig proj lock` and `rig proj sync`. The import pins every package in `renv.lock`, transitive ones included, so cut `[dependencies]` back to the packages the code loads and relax the pins the project has no reason for. Once the tests pass under rig, propose removing `renv/`, `renv.lock` and the renv line in `.Rprofile`, and remove them on the user's yes.
- **CI**: start from [`templates/check.yml`](templates/check.yml), a GitHub Actions workflow that installs rig in user mode, caches on `rproj.lock`, and runs `rig proj lock --check` and `rig proj sync --locked` before the project's own checks.
