---
name: plan-build
description: Opus plans, Sonnet builds one plan step at a time, a fresh Sonnet reviews each step. Type /plan-build then the task, or a draft plan to critique first.
disable-model-invocation: true
---

# Plan, build, review

Three roles:

- The **lead** is this session, on Opus or a stronger model at high effort. It writes the plan, runs every Acceptance, and is the only role that talks to the user or edits the plan.
- A **plan-builder** is a fresh subagent that implements one step. Model `sonnet`, effort `medium`; for a step tagged `mechanical`, model `haiku`, effort `low`.
- A **plan-reviewer** is a fresh, read-only subagent that checks one step's diff. Model `sonnet`, effort `high`, `subagent_type: Plan` where that type is listed (it has no Edit or Write tools), otherwise `general-purpose`.

Every `Agent` call names its `model` and `effort`.
Builders omit `subagent_type` (general-purpose).
Use fresh subagents, not forks.
Invoking this skill is the user's request for these subagents and for these effort levels.
If the lead is on a weaker model, ask the user to switch with `/model` and wait.
If the session is below high effort, ask the user to run `/effort high` and wait.

The task is the text that came with the invocation, or the conversation so far.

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
    - Depends on: step numbers
    - Tags: mechanical, critical (optional)
    - Acceptance: a command or observation that passes only when the step is right
    ## Log           appended by the lead after each step

A step is small enough that one builder finishes it and the lead can read its diff.
A builder sees only Goal, Context and its own step, so each step carries everything else it needs.
Tags:

- `mechanical`: the step text contains the exact edit, so a haiku builder gets it. An untagged step goes to a sonnet builder.
- `critical`: an error would change a result, lose data or break a public interface, so the lead reads the full diff.

## Workflow

1. **Ground.** Read the code and data the task touches. Done when every file the plan will name has been opened.
2. **Critique**, when the user supplied a draft plan. Treat it as a junior colleague's draft: check each of its steps against the code and the lens, and list the findings, most severe first. Done when every step of the draft has a verdict (keep, change, drop) and every gap in it is a finding.
3. **Grill**, when the task is **vague**: a decision that changes what gets built (the goal, the scope, what counts as success, a choice between approaches) is still open and nothing in the code or the conversation settles it. Call the Skill tool with `grilling` and put those decisions to the user, findings from the critique included. Done when every such decision has the user's answer.
4. **Plan.** Write the plan file. Done when every step has an Acceptance the lead can run, and every blocker and major from the critique is resolved in a step or listed in Open questions.
5. **Approve.** Show the user the findings, the plan and the open questions, then wait for their yes (`ExitPlanMode` in plan mode). The approved plan is the contract for everything after.
6. **Build**, one step at a time, in order:
   1. Dispatch a fresh plan-builder with the [builder brief](#builder-brief).
   2. Run `git add --intent-to-add -A`, then `git diff --no-color HEAD > <diff path>`. The diff path is `<scratchpad>/step-N.diff`, or `~/.claude/plans/<plan slug>/step-N.diff` when the session has no scratchpad. Use the same path every round, rewritten each time. Then record `{ git diff HEAD; shasum <plan file>; } | shasum`.
   3. Dispatch a fresh plan-reviewer with the [reviewer brief](#reviewer-brief). Pass only these three: plan path, step number and diff path.
   4. Recompute the hash from step 2. Any difference is a blocker.
   5. Run the Acceptance yourself. A builder's report is a claim with basis *assumed* until the lead has seen it hold.
   6. Read the diff: all of it for a `critical` step; otherwise the diff stat plus the hunks the reviewer flagged. List findings, the reviewer's included. Verify each reviewer blocker or major yourself, and drop any that does not hold.
   7. Send blockers and majors back to the same builder (`SendMessage`) and repeat from 2. After two failed rounds, stop and take it to the user.
   8. Append to the Log: status, Acceptance output, open minor findings, deviations.

   A step is done when its Acceptance passes under the lead's own run and it has no open blocker or major.
7. **Report**: each step's status, open findings by severity, amendments made, and what is still assumed.

## Amendments

The plan's Goal, Context and Steps change only with the user's yes.
When a deviation or a review shows the plan is wrong, pause the build, show the user the amendment (step, current text, proposed text, reason), and wait.
The lead appends to the Log freely.

## Builder brief

Give each builder the plan file's path, its step number, and these instructions:

- Read the plan, then implement Step N and only Step N.
- Treat the plan file as read-only.
- If the step cannot be done as written, or looks wrong, stop and report a **deviation**: what blocks it and what you would change. The lead decides.
- Leave commits to the lead.
- Report: files changed, the Acceptance command and its output, deviations, and anything you assumed.

## Reviewer brief

Give each reviewer the plan file's path, its step number and the diff's path, and these instructions:

- Read the plan's Goal, Context and Step N, then the diff.
- Change nothing: no edits, no commits, no commands that write.
- Report correctness gaps against the step and the Goal, as findings. Each has a severity, a location, a basis and a proposed fix. Skip style.
