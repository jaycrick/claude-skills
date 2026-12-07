# Tooling by language

Use the repo's own configuration and task runner where it has them; this table fills the gaps.
During the baseline, run every check in report-only mode (no `--fix`, no in-place formatting), through an ephemeral runner such as `uvx` or `npx` when the tool is not installed.

| | Format and lint | Smell detectors | Tests | Upgrade dependencies | Profile |
|---|---|---|---|---|---|
| **Python** | `ruff format --check`, `ruff check` | Ruff rules `C901` (complexity), `PLR0913` (parameter count), `PLR0915` (function length), `ERA001` (commented-out code); `vulture` (dead code) | `pytest` | `uv lock --upgrade` then `uv sync` | `cProfile`, `py-spy` |
| **R** | `air format --check .`, `lintr::lint_dir()` | `lintr::cyclocomp_linter()`, `lintr::object_usage_linter()` | `testthat` (`devtools::test()`); `devtools::check()` for a package | `renv::update()` then `renv::snapshot()` | `profvis` |
| **Julia** | `JuliaFormatter` | `Aqua.jl`, `JET.jl` | `Pkg.test()` | `Pkg.update()`, with `Manifest.toml` committed | `Profile`, `BenchmarkTools` |
| **Shell, Slurm** | `shfmt -d`, `shellcheck` | `shellcheck` | `bats` | n/a | n/a |
| **Wolfram Language** | `CodeFormatter` | `CodeInspector` | `VerificationTest` with `TestReport` | n/a | `AbsoluteTiming`, `RuntimeTools` |

Across languages:

- **Duplication**: `npx jscpd <source dirs>` finds copy-pasted blocks in any language, including across languages' file types in one run.
- **Rendered documents**: `quarto render` for a Quarto project; `quarto render <file>` for a single `.qmd`, `.Rmd` or `.ipynb`.
- **Workflow**: a `Makefile`, `Snakefile`, Nextflow script or `_quarto.yml` is the scripted workflow dimension 7 looks for.

For a language missing from the table, find its ecosystem's formatter, linter, test runner and lockfile in the survey, and state them in the baseline.
