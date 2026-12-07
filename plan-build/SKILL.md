---
name: plan-build
description: Opus plans and reviews, Sonnet builds one plan step at a time. Type /plan-build then the task, or a draft plan to critique first.
disable-model-invocation: true
---

# Plan, build, review

Two roles:

- The **lead** is this session. It writes the plan, reviews every step, and is the only role that talks to the user or edits the plan.
- A **builder** is a Sonnet subagent (`Agent` tool, `model: "sonnet"`) that implements one step. Invoking this skill is the user's request for these subagents.

The lead runs on Opus or a stronger model; on anything weaker, ask the user to switch with `/model` and wait.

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
| **nit** | Style. |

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
    - Acceptance: a command or observation that passes only when the step is right
    ## Log           appended by the lead after each step

A step is small enough that one builder finishes it and the lead reads its whole diff.
A builder sees only Goal, Context and its own step, so each step carries everything else it needs.

## Workflow

1. **Ground.** Read the code and data the task touches. Done when every file the plan will name has been opened.
2. **Critique**, when the user supplied a draft plan. Treat it as a junior colleague's draft: check each of its steps against the code and the lens, and list the findings, most severe first. Done when every step of the draft has a verdict (keep, change, drop) and every gap in it is a finding.
3. **Grill**, when the task is **vague**: a decision that changes what gets built (the goal, the scope, what counts as success, a choice between approaches) is still open and nothing in the code or the conversation settles it. Call the Skill tool with `grilling` and put those decisions to the user, findings from the critique included. Done when every such decision has the user's answer.
4. **Plan.** Write the plan file. Done when every step has an Acceptance the lead can run, and every blocker and major from the critique is resolved in a step or listed in Open questions.
5. **Approve.** Show the user the findings, the plan and the open questions, then wait for their yes (`ExitPlanMode` in plan mode). The approved plan is the contract for everything after.
6. **Build**, one step at a time, in order:
   1. Dispatch a fresh builder with the [brief](#builder-brief).
   2. **Review.** Read the full diff, run the Acceptance yourself, and check the diff against the step and the Goal. A builder's report is a claim with basis *assumed* until the lead has seen it hold. List findings.
   3. Send blockers and majors back to the builder (`SendMessage`) and review again. After two failed rounds, stop and take it to the user.
   4. Append to the Log: status, Acceptance output, open minor and nit findings, deviations.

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
