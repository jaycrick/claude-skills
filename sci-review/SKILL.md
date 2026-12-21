---
name: sci-review
description: Reviews a research codebase against the practice for its profile (paper, library or data), then plans and builds the cleanup. Type /sci-review, optionally with a profile, add-on, path or focus.
disable-model-invocation: true
---

# Scientific code review

An exhaustive review of a research codebase against the practice that fits its **profile**, followed by a cleanup that is shown to leave its results intact.
The shared dimensions follow W14.
How far to take each practice follows W17: practice a researcher keeps using beats practice that overwhelms.
Each dimension therefore carries a **restraint**, the point past which a fix costs more than it returns.
Dimension 7 also cites S13, and each profile file names its own sources.
The tags resolve in [`reference/sources.md`](reference/sources.md), which also says where the PDFs are.

Read [`../plan-build/SKILL.md`](../plan-build/SKILL.md) before starting.
Its Lens, Basis and Findings sections govern this review.
When the user stops after the Report, only those three sections apply.
Its workflow carries out the cleanup.

## Profile

| Profile | Fits | File |
|---|---|---|
| `paper` | code that exists to reproduce a paper's results | [`reference/profiles/paper.md`](reference/profiles/paper.md) |
| `library` | code others install and build on | [`reference/profiles/library.md`](reference/profiles/library.md) |
| `data` | a dataset released for reuse | [`reference/profiles/data.md`](reference/profiles/data.md) |

Add-ons:

| Add-on | Fits | File |
|---|---|---|
| `+handoff` | others work on the repo or will take it over | [`reference/profiles/handoff.md`](reference/profiles/handoff.md) |
| `release` | a version is about to be tagged or published | [`reference/release.md`](reference/release.md) |

The profile is the invocation's argument, as in `/sci-review library` or `/sci-review paper +handoff`.
Without one, infer it from the repo and state the choice with its evidence before auditing.
Take the first profile that fits:

- `data`: the README offers a dataset first;
- `library`: an importable package with release tags, which another repo depends on or installs;
- `paper`: any other analysis code, with or without a published paper. A re-analysis of someone else's paper, and a mirror of another group's archive, take `paper`; a mirror also takes the provenance checks in `paper.md`.

Add `+handoff` when commits come from more than one person, or the README names collaborators.
Count several names or machines for one person as one person; a CONTRIBUTING file alone does not add `+handoff`.
List the authors with `git shortlog -sn HEAD`; without `HEAD` it prints nothing outside a terminal.
When a second profile also half-fits, say so and judge that part under dimension 9.
When no profile fits, say so, take the nearest, and mark each check that cannot apply "not applicable" with the reason.

Read the profile file before the audit: its checks extend the dimensions and its restraints override theirs.
An add-on's checks stand over the primary profile's restraints.
A failed profile check is a finding with a severity from plan-build's table, reported with the dimension findings.

## Dimensions

1. **Reuse** (W14 4c). Code that reimplements what an established, actively maintained library provides. Verify the library before proposing it: same computation under the same assumptions, recent releases, wide use.
   Restraint: keep the local version when the code or the user gives a reason for it, or when the dependency costs more than the few lines it replaces.
2. **Modularity** (W14 1a, 4b). DRY: each repeated block becomes one parametrised function, each function fits on a screen, and a value that differs between uses is a parameter.
   Restraint: an abstraction serves callers that exist today; a plain loop beats a class with one user.
3. **Smells** (W14 1c, 4a). Duplicated code, long functions, long parameter lists, changes that must be made in step at several places, dead or commented-out code, speculative features nothing calls. Run the detectors in [`reference/tooling.md`](reference/tooling.md), and report which tools the repo should adopt or configure more strictly.
   Restraint: a detector's hit is a finding only once the code has been read and the smell confirmed.
4. **Tests** (W14 5a-5c). Name the **critical components**: code where an error would change a scientific conclusion (estimators, likelihoods, p-values, optimisers, solvers, filters and joins on the data). Each has a unit test against a known answer (analytic, published, or simulated from known parameters), and the pipeline has an integration test on small data. Tests are simple, run in seconds, fix their random seeds, and fail with a message naming what differed. Tests run the same code path as the analysis: a branch that exists to satisfy a test (a test-mode flag, a special-cased input, a mock of the thing under test) is a finding. A failing test is fixed, or removed with the reason stated.
   Restraint: coverage is for critical components, with glue code covered by the integration test.
5. **Self-documentation** (W14 1b, 7a-7c). Functions are verbs, variables nouns, booleans `is_`-prefixed; literals with meaning are named constants; comments state intent. Where code implements a formula or algorithm, variable names follow the source's notation and a comment cites the source and the location in it (equation, algorithm, section, page).
   Restraint: a citation comes from a source named in the repo or confirmed by the user; a formula with no traceable source is an open question for the user.
6. **Performance** (W14 6a). Code made obscure for speed with no profile showing it mattered, or with no test pinning its result.
   Restraint: propose an optimisation only for a bottleneck a profiler has measured.
7. **Structure and reproducibility** (S13 1, 2, 6; W17 4). Reusable library code sits apart from the project scripts that answer a research question. Every reported result (figure, table, number in a rendered document) is regenerated by a scripted workflow, from a locked environment, with seeds fixed and no manual step.
   Restraint: code moves into a library once a second use exists.
8. **Prose**. READMEs, docs, docstrings, Quarto narrative and changelogs follow the `sci-prose` skill. Invoke it with the Skill tool, or read `../sci-prose/SKILL.md` when it is not installed, and report its findings under this dimension.
   Restraint: a finding quotes the passage and gives the replacement wording.
9. **Boundaries**. Every part of the repo serves the purpose its README states. A part with a different audience or release cycle (a validation study inside a library, a dataset inside an analysis, a library inside a paper repo) is a finding that proposes its own repo.
   Restraint: propose a split only when the part already stands alone: it has its own entry points and nothing else in the repo imports it.
   A study that mostly exercises another repo's code belongs in that repo.
   A study whose claims the tests already assert is a candidate for removal, not for a move.

## Workflow

1. **Survey.** Select the profile and read its file. Identify the languages, entry points, test suite, dependency manager, rendered documents and branches. Name the critical components (dimension 4). Then read the entry points, then each critical component in full, then the rest of the source, largest file first. For a repo with R code, read [`reference/r.md`](reference/r.md) before going further. Done when the profile is stated with its evidence, the profile file is read, the critical components are named and read in full, and every other tracked source file the project's authors wrote is read or listed as unread with the reason.
2. **Baseline.** Save every output under `~/.claude/plans/<repo>-baseline/`, each file opening with the command, the working directory and, for tests, the collected count.
   - **Run** the test suite, the checks in [`reference/tooling.md`](reference/tooling.md) in report-only mode, and the scripts that produce results, at the smallest configuration the repo offers when a full run is costly, saying so.
   - **Leave the repo as you found it**: disable caches (`--no-cache`, `-p no:cacheprovider`), run a script that rewrites tracked files against a temporary copy, and compare `git status` before and after.
   - **Time limit**: stop a suite still running after the time the user allows, or after ten minutes when the user gives none, and record it as "did not finish" with how far it got; its duration is a dimension 4 finding.
   - **Lockfile**: record an environment that is out of step with its lockfile, and sync it only with the user's yes.
   - **Comparison command**: write one command, saved beside the outputs, that reruns the result scripts at the baseline's configuration, compares their outputs with the saved ones (exactly, or within a stated tolerance) and exits non-zero on a difference.

   Done when test status, check counts and result outputs are recorded with the commands that produced them, and the comparison command passes on the untouched repo.
3. **Audit** every dimension and every check in the profile file. Each verdict states what it rests on: reading, a linter or a grep. Done when each dimension and each profile check has findings or a "clean" verdict with its basis, and each critical component is named with the test that covers it or a finding that none does.
4. **Report** the findings by dimension, profile checks included, most severe first, then ask the user whether to clean up. Done when the user has answered.
5. **Clean up** through plan-build's workflow, entering at its Grill step with the audit's findings as the critique. Order the plan's steps:
   1. Tests that pin each critical component's current results to a known answer, before any refactor. Their seams, on each step's Tests line, are the critical components' public interfaces.
   2. Refactors (reuse, modularity, smells, documentation), one concern per step.
   3. [Housekeeping](#housekeeping).

   Every step's Acceptance runs the comparison command: results identical, or within a tolerance the step states. A step meant to change a result (a bug fix) says which result moves and why. A step that touches a critical component is tagged `critical`.

## Housekeeping

The plan's closing steps, in this order:

1. **Branches.** List every local and remote branch with its merge status and last commit date. The plan names each branch already merged into the default branch for deletion; every other branch is an open question for the user. Done when every branch is named for deletion or listed as an open question.
2. **Dependencies.** Upgrade the lock and sync with the manager in [`reference/tooling.md`](reference/tooling.md), then rerun the tests and the comparison command. A result that moves is a finding naming the package responsible. Done when both have run on the upgraded lock and every moved result is a finding.
3. **Rendered documents.** When anything has changed since the baseline, re-render every Quarto, R Markdown and notebook document. Done when each renders without errors or warnings and `git status` shows only the expected outputs.
4. **Version.** Bump the version where the repo records it: minor by default, major when a public interface or a reported result changed. Then run [`reference/release.md`](reference/release.md). Done when the version agrees everywhere the repo records it and every release item has a verdict.
