---
name: plan-build
description: Opus plans, Sonnet builds one plan step at a time, a fresh Sonnet reviews each step. Type /plan-build then the task, a draft plan to critique first, or an approved plan's path to resume it.
disable-model-invocation: true
---

# Plan, build, review

Three roles:

- The **lead** is this session, on Opus or a stronger model at high effort. It writes the plan, runs every Acceptance, commits, and is the only role that talks to the user or edits the plan.
- A **plan-builder** is a fresh subagent that implements one step. Model `sonnet`, effort `medium`; for a step tagged `mechanical`, model `haiku`, effort `low`.
- A **plan-reviewer** is a fresh, read-only subagent that checks a diff. Use `subagent_type: plan-reviewer` where that type is listed: its definition, [`agents/plan-reviewer.md`](agents/plan-reviewer.md), sets model `sonnet`, effort `high` and the tools Read, Grep and Glob. Otherwise use `subagent_type: Plan` where listed (it has no Edit or Write tools), else `general-purpose`, with model `sonnet` and effort `high`.

Every other `Agent` call names its `model` and `effort`.
Builders omit `subagent_type` (general-purpose).
Use fresh subagents, not forks.
Invoking this skill is the user's request for these subagents and for these effort levels.
If the lead is on a weaker model, ask the user to switch with `/model` and wait.
If the session is below high effort, ask the user to run `/effort high` and wait.

The task is the text that came with the invocation, or the conversation so far.
When that text is the path of a plan file whose Log records `Approved`, [resume](#resume) it.

The **work directory** holds diffs and worktrees: `<scratchpad>`, or `~/.claude/plans/<plan slug>/` when the session has no scratchpad.

## Lens

Work as a principal engineer.
When the task concerns a statistical or mathematical model or a data analysis, work as a principal data scientist and mathematical modeller, and add to every critique and review: the model's assumptions, identifiability, units and scaling, numerical stability, and validation against a known or simulated result.

## Basis

Every factual claim in a plan, critique or review states its basis:

- **verified**: read in the code or observed from a command run in this session, with the `file:line` or the command.
- **assumed**: everything else, with what would verify it.

An assumption that a step depends on goes in the plan's Open questions.

## Findings

Each finding has a severity, a location (`file:line` or plan step), what is wrong, its basis, and a proposed fix.

| Severity | Meaning |
|---|---|
| **blocker** | Wrong results, lost data, or the goal cannot be met. |
| **major** | Correct only under conditions the plan does not guarantee, or a significant gap in the acceptance check. |
| **minor** | Works, with a maintainability, clarity or efficiency cost. |

## The plan file

In plan mode, use the plan file that mode names; otherwise write `~/.claude/plans/<repo>-<short-slug>.md`.

    # <title>
    ## Goal          what is delivered, and what is out of scope
    ## Context       the verified facts the steps rely on
    ## Open questions   assumptions and decisions that belong to the user
    ## Steps
    ### Step 1: <name>
    - Change: what to make, in which files
    - Tests: the seams its tests go through (a step that adds behaviour or fixes a bug)
    - Depends on: step numbers
    - Tags: mechanical, critical, parallel (optional)
    - Acceptance: a command or observation that passes only when the step is right
    ## Log           appended by the lead: approval, build base, then each step

A step is small enough that one builder finishes it and the lead can read its diff.
A builder sees only Goal, Context and its own step, so each step carries everything else it needs.
When the code as it stands makes a change hard, an earlier step refactors first, with results unchanged: make the change easy, then make the easy change.
A change that breaks many call sites at once (a rename, a new signature) is staged as separate steps: add the new form beside the old, move the callers over in batches, then remove the old form, each step leaving the tests passing.

The Tests line names each **seam**, a public interface the step's tests go through, with one line on what a test there catches.
Approving the plan confirms the seams.

Tags:

- `mechanical`: the step text contains the exact edit, so a haiku builder gets it and no reviewer; the lead reads its full diff. An untagged step goes to a sonnet builder.
- `critical`: an error would change a result, lose data or break a public interface, so the lead reads the full diff.
- `parallel`: the step may run beside other `parallel` steps (see [Parallel steps](#parallel-steps)). It edits no file another step in its group edits, and its Acceptance runs in a fresh checkout, without gitignored data, credentials or `hpc.env`.

## Workflow

1. **Ground.** Read the code and data the task touches. Done when every file the plan will name has been opened.
2. **Critique**, when the user supplied a draft plan. Treat it as a junior colleague's draft: check each of its steps against the code and the lens, and list the findings, most severe first. Done when every step of the draft has a verdict (keep, change, drop) and every gap in it is a finding.
3. **Grill**, when the task is **vague**: a decision that changes what gets built (the goal, the scope, what counts as success, a choice between approaches) is still open and nothing in the code or the conversation settles it. Call the Skill tool with `grilling` and put those decisions to the user, findings from the critique included. Done when every such decision has the user's answer.
4. **Plan.** Write the plan file. Done when every step has an Acceptance the lead can run, every step that adds behaviour or fixes a bug has its seams, and every blocker and major from the critique is resolved in a step or listed in Open questions.
5. **Approve.** Show the user the findings, the plan with its seams, and the open questions, then wait for their yes (`ExitPlanMode` in plan mode). Append `Approved <date>` to the Log. The approved plan is the contract for everything after.
6. **Build.** Append the build base (`git rev-parse HEAD`) to the Log. Then build one step at a time, in order, or a group of `parallel` steps together:
   1. Dispatch a fresh plan-builder with the [builder brief](#builder-brief).
   2. Run `git add --intent-to-add -A`, then `git diff --no-color HEAD > <work directory>/step-N.diff`. Use the same path every round, rewritten each time. Then record `{ git diff HEAD; shasum <plan file>; } | shasum`.
   3. Dispatch a fresh plan-reviewer with the [reviewer brief](#reviewer-brief), passing only the plan path, the step number and the diff path. A `mechanical` step has no reviewer.
   4. Recompute the hash from 2. Any difference is a blocker.
   5. Run the Acceptance yourself. A builder's report is a claim with basis *assumed* until the lead has seen it hold.
   6. Read the diff: all of it for a `critical` or `mechanical` step; otherwise the diff stat plus the hunks the reviewer flagged. List findings, the reviewer's included. Verify each reviewer blocker or major yourself, and drop any that does not hold.
   7. Send blockers and majors back to the same builder (`SendMessage`) and repeat from 2. After two failed rounds, stop and take it to the user.
   8. Commit the step on the current branch, following the repo's commit conventions, so the next step's diff holds only its own changes.
   9. Append to the Log: status, commit hash, Acceptance output, open minor findings, deviations.

   A step is done when its Acceptance passes under the lead's own run, it has no open blocker or major, and it is committed.
7. **Final review.** Write `git diff --no-color <build base> HEAD` to `<work directory>/build.diff` and dispatch one plan-reviewer with the plan path, `all` as the step and that diff. Send its verified blockers and majors to a fresh plan-builder with the findings, commit the fix, and review once more; anything still open goes to the user. Done when the whole build has no open blocker or major.
8. **Report**: each step's status, open findings by severity, amendments made, and what is still assumed.

## Parallel steps

Steps tagged `parallel` whose Depends on steps are all done form a group.
For each step in the group, create a worktree from the current `HEAD` with `git worktree add <work directory>/wt-step-N -b plan-step-N`, and give its builder that path.
The Agent tool's own worktree isolation branches from the default branch, not from `HEAD`, so the lead makes the worktrees.
A `parallel` step in another repo works in that repo's own tree.

As each builder finishes, run Build 2 to 9 for its step inside its worktree (`git -C <worktree>`), committing on its branch.
When the whole group is done, bring its commits onto the current branch with `git cherry-pick`, in step order, rerun every Acceptance in the group there, and log the new commit hashes.
Edits to a file the whole group shares, such as a changelog entry, go into a lead commit after the cherry-picks.
A cherry-pick conflict means the steps were not independent: stop and take it to the user.
Then remove each worktree with `git worktree remove`.
A cherry-picked branch never counts as merged, so check it with `git cherry HEAD plan-step-N`: when every line starts with `-`, its commits are on the current branch and `git branch -D plan-step-N` deletes it.

## Resume

A plan whose Log records `Approved` is resumed, not critiqued:

1. Read the plan and its Log.
2. Check the repo against the Log: the last logged commit is in `git log`, `git status` shows only changes the Log explains, and `git worktree list` shows no `plan-step-*` worktree. Take any mismatch to the user before building.
3. Continue the Build at the first step with no done entry in the Log; read the build base from the Log.

## Amendments

The plan's Goal, Context and Steps change only with the user's yes.
When a deviation or a review shows the plan is wrong, pause the build, show the user the amendment (step, current text, proposed text, reason), and wait.
The lead appends to the Log freely.

## Builder brief

Give each builder the plan file's path, its step number, the directory to work in (the repo, or the step's worktree), and these instructions:

- Read the plan, then implement Step N and only Step N, in the directory named.
- Treat the plan file as read-only.
- Build new behaviour test-first at the seams on the step's Tests line, which the user has already agreed: call the Skill tool with `tdd` where it is installed. A test that pins down existing behaviour passes against the code as it stands.
- Fix a bug from a test at the seam that fails on it, then make it pass. When the cause is unknown, call the Skill tool with `diagnosing-bugs` where it is installed.
- If the step cannot be done as written, or looks wrong, stop and report a **deviation**: what blocks it and what you would change. The lead decides.
- Leave commits to the lead.
- Report: files changed, the Acceptance command and its output, deviations, and anything you assumed.

## Reviewer brief

Give each reviewer the plan file's path, the step number (or `all`) and the diff's path, and these instructions:

- Read the plan's Goal, Context and Step N (every step for `all`), then the diff.
- Change nothing: no edits, no commits, no commands that write.
- Report correctness gaps against the step and the Goal, as findings; for `all`, include gaps that come from how the steps combine. Each has a severity, a location, a basis and a proposed fix. Skip style.
