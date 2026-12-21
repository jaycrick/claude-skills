# Parallel steps

The `parallel` steps on the frontier (every step they depend on is done) form a group.
For each step in the group, create a worktree from the current `HEAD` with `git worktree add <work directory>/wt-step-N -b plan-step-N`, and give its builder that path.
The lead makes the worktrees because the Agent tool's own worktree isolation branches from the default branch unless `worktree.baseRef` is set to `head` (Claude Code docs, 2026-12).
A `parallel` step in another repo works in that repo's own tree.

As each builder finishes, run Build 2 to 9 for its step from inside its worktree directory, Acceptance included, committing on its branch.
When the whole group is done, bring its commits onto the current branch with `git cherry-pick`, in step order, rerun every Acceptance in the group there, and log the new commit hashes.
Edits to a file the whole group shares, such as a changelog entry, go into a lead commit after the cherry-picks.
A cherry-pick conflict means the steps were not independent: stop and take it to the user.
Then remove each worktree with `git worktree remove`.
A cherry-picked branch never counts as merged, so check it with `git cherry HEAD plan-step-N`: when every line starts with `-`, its commits are on the current branch and `git branch -D plan-step-N` deletes it.
