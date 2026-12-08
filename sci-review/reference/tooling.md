# Tooling by language

Use the repo's own configuration and task runner where it has them; this table fills the gaps.
During the baseline, run every check in report-only mode (no `--fix`, no in-place formatting), through `uvx` or `npx` when the tool is not installed.

| | Format and lint | Smell detectors | Tests | Upgrade dependencies | Profile |
|---|---|---|---|---|---|
| **Python** | `ruff format --check`, `ruff check` | Ruff rules `C901` (McCabe complexity), `PLR0913` (argument count), `PLR0915` (statements per function), `ERA001` (commented-out code), selected explicitly; `vulture` (unused code) | `pytest` | `uv lock --upgrade` then `uv sync` | `cProfile`, `py-spy` |
| **R** | `air format . --check`, `lintr::lint_dir()` | `lintr::cyclocomp_linter()` (enable it; outside lintr's defaults), `unreachable_code_linter()`, and the default `object_usage_linter()` and `commented_code_linter()`. lintr has no function-length or argument-count linter, so judge those by reading. | `testthat` (`devtools::test()`); `devtools::check()` for a package | `renv::update()` then `renv::snapshot()` | `profvis` |
| **Julia** | `JuliaFormatter` | `Aqua.test_all(Pkg)` (ambiguities, stale dependencies, missing compat, type piracy), `JET.report_package` | `Pkg.test()` | `Pkg.update()`, with `Manifest.toml` committed | `Profile` (`@profile`) |
| **Shell, Slurm** | `shfmt -d`, `shellcheck` | `shellcheck` | `bats <file or dir>` | n/a | n/a |
| **Wolfram Language** | `CodeFormat[File[...]]` from ``CodeFormatter` `` (returns the formatted string) | `CodeInspect[File[...]]` from ``CodeInspector` `` | `VerificationTest` with `TestReport["file"]` | n/a | `AbsoluteTiming`, `RepeatedTiming` |

Across languages:

- **Duplication**: `npx jscpd .` finds copy-pasted blocks; its formats include Python, R, Julia and shell.
- **Rendered documents**: `quarto render` inside a Quarto project renders every document (`.qmd`, `.ipynb`, `.Rmd`); `quarto render <file>` renders one.
- **Workflow**: a `Makefile`, `Snakefile`, Nextflow script or `_quarto.yml` is the scripted workflow dimension 7 looks for.

For a language missing from the table, find its ecosystem's formatter, linter, test runner and lockfile in the survey, and state them in the baseline.
