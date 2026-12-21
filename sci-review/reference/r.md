# Reviewing an R codebase

What the nine dimensions look like in R, and the layout a reviewed R analysis repository ends up with.

## Environment

Find the manager first; it decides how every later command runs.

| The repo has | Manager | Run things with |
|---|---|---|
| `rproj.toml` | rig | `rig run <script>`; invoke the `rig-proj` skill for every environment command |
| `renv.lock` | renv | `Rscript` from the repo root, after `renv::restore()` |
| `DESCRIPTION` only | an R package | `devtools::test()`, `devtools::check()` |
| none of these | unmanaged | a **major** finding under dimension 7: results depend on whatever the machine has installed |

rig is the preferred manager.
For a repo on renv or unmanaged, report the move to rig as a finding and put the decision to the user in Open questions, since `rig proj` is still marked experimental.

## Layout of an analysis repository

    R/                 functions only: the reusable core, sourced by every script
    <analysis dirs>/   numbered scripts and .qmd reports that answer the research question
    tests/testthat.R   runner: library(testthat); test_dir("tests/testthat")
    tests/testthat/    helper-setup.R, test-*.R, fixtures/
    tools/             lint.R, check_globals.R and other maintenance scripts
    rproj.toml, rproj.lock, air.toml, .lintr, .githooks/, .github/workflows/check.yml

`R/` against the analysis directories is dimension 7's library/project split.
`tests/testthat/helper-setup.R` sources `R/` in the order the analysis scripts do, so the tests run the analysis's own code path (dimension 4).

## Format and lint

- **air owns formatting.** `air.toml` sets the line width; baseline with `air format . --check`. In CI, pin the air version so a release cannot fail the build.
- **lintr reports what air cannot.** In `.lintr`, match `line_length_linter()` to air's width and switch off the linters that argue with air (`indentation_linter`; `commas_linter` when air aligns `tribble()` tables).
- **Paper notation beats style rules.** When names follow a source's notation (`p_HCC`, `Sens_A`), disable `object_name_linter`; dimension 5 asks for exactly those names.
- **Undefined names in sourced code.** `object_usage_linter` reads one file at a time, so in a repo of sourced `R/` files it reports mostly false positives. Disable it and check globals across the whole project instead: a script that sources `R/` as the tests do, runs `codetools::findGlobals()` (or `checkUsage()`) over the project's own functions, and fails on any name that is neither defined, attached nor on a per-function allow-list with a reason (tidy-evaluation column names are the usual entries).
- **Smells lintr cannot count.** lintr has no function-length or argument-count linter; enable `cyclocomp_linter()` for complexity and judge the rest by reading. `npx jscpd R/` finds duplicated blocks.
- **A lint gate** (`tools/lint.R`) lints every tracked `.R` file and exits non-zero on any lint; the pre-commit hook and CI both run it, with the globals check and the tests.

## Tests

Four groups cover dimension 4 for a model or analysis:

| Group | Pins | Notes |
|---|---|---|
| **Golden** | the code's current outputs, saved as a fixture | This is the workflow's baseline made permanent. Compare doubles at a relative tolerance near 1e-12 (platform noise is about 1e-15). Regenerate the fixture only under a change the user approved, and record why. |
| **Invariants** | properties true whatever the numbers | probabilities sum to 1, people are conserved, a stochastic model matches its deterministic form in expectation, a likelihood matches its closed form |
| **Paper anchors** | published values | compared after rounding to the printed precision, with the table or section cited |
| **Data** | input structure | columns, order and keys of the input files |

The suite runs in seconds; a full pipeline run stays out of it.
With no DESCRIPTION, set `TESTTHAT_EDITION=3` in `.Renviron`.

## Housekeeping in R

- **Dependencies**: under rig, `rig proj lock --upgrade` then `rig proj sync`; under renv, `renv::update()` then `renv::snapshot()`. Rerun the golden tests with the comparison command.
- **Rendered documents**: under rig, activate the project environment before `quarto render` (see `rig-proj`).
- **Version**: `[project].version` in `rproj.toml` (or `Version:` in DESCRIPTION), kept in step with `CITATION.cff` and the changelog where the repo has them.
