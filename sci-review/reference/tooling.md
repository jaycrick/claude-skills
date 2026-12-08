# Tooling by language

Use the repo's own configuration and task runner where it has them; this table fills the gaps.
During the baseline, run every check in report-only mode (no `--fix`, no in-place formatting), through `uvx` or `npx` when the tool is not installed.
The repo's configured thresholds stand; report the table's defaults as a count, not as findings.

| | Format and lint | Smell detectors | Tests | Upgrade dependencies | Profile |
|---|---|---|---|---|---|
| **Python** | `ruff format --check`, `ruff check` | Ruff rules `C901` (McCabe complexity), `PLR0913` (argument count), `PLR0915` (statements per function), `ERA001` (commented-out code), selected explicitly with `ruff check --isolated --select C901,PLR0913,PLR0915,ERA001`; `vulture` (unused code); names that follow a source's notation override style rules such as `E741` | `pytest` | `uv lock --upgrade` then `uv sync` | `cProfile`, `py-spy` |
| **R** (read [`r.md`](r.md) first) | `air format . --check`, `lintr` | `lintr::cyclocomp_linter()`, `unreachable_code_linter()`, `commented_code_linter()`; a codetools globals check | `testthat` | rig: `rig proj lock --upgrade` then `rig proj sync` | `profvis` |
| **Julia** | `jlfmt --check -v <dir>` (the JuliaFormatter app) | `Aqua.test_all(Pkg)` (ambiguities, stale dependencies, missing compat, type piracy), `JET.report_package` | `Pkg.test()` | `Pkg.update()`, with `Manifest.toml` committed | `Profile` (`@profile`) |
| **Shell, Slurm** | `shfmt -d`, `shellcheck` | `shellcheck`; `uvx --from shellcheck-py shellcheck -s bash` for `.slurm` files | `bats <file or dir>` | n/a | n/a |
| **Wolfram Language** | `CodeFormat[File[...]]` from ``CodeFormatter` `` (returns the formatted string) | `CodeInspect[File[...]]` from ``CodeInspector` `` | `VerificationTest` with `TestReport["file"]` | n/a | `AbsoluteTiming`, `RepeatedTiming` |

Across languages:

- **Duplication**: `npx jscpd .` finds copy-pasted blocks; its formats include Python, R, Julia and shell.
- **Rendered documents**: `quarto render` inside a Quarto project renders every document (`.qmd`, `.ipynb`, `.Rmd`); `quarto render <file>` renders one.
- **Workflow**: a `Makefile`, `Snakefile`, Nextflow script or `_quarto.yml` is the scripted workflow dimension 7 looks for.

For a language missing from the table, find its ecosystem's formatter, linter, test runner and lockfile in the survey, and state them in the baseline.
