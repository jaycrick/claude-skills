# Add-on: handoff

For a repo where others work, or will take it over.
References: Wilson et al. (2017), "Good enough practices in scientific computing", PLoS Comput Biol 13(6): e1005510, doi:10.1371/journal.pcbi.1005510 (W17), section 3 "Collaboration"; Wilson et al. (2014), "Best Practices for Scientific Computing", PLoS Biol 12(1): e1001745, doi:10.1371/journal.pbio.1001745 (W14).
These checks run in addition to the primary profile's; the restraints below override the dimensions' restraints.

## Checks

Each check is a pass or a finding. A finding names the file, or the missing file, and the fix.

### Onboarding

1. A newcomer reaches one reproduced result by following the README alone.
   Verify by running the README's commands in a fresh checkout outside the repo.
   When the audit may not execute them, trace them by reading and mark the result assumed.
   A command that fails, or a step the README omits, is a finding (W17 3a).
2. CONTRIBUTING states how to set up the environment, how to run the tests, and the conventions the project follows (W17 3a).
3. Where the repo holds several papers or analyses, each names its owner and its status (draft, submitted, published).

### Knowledge held by one person

4. Knowledge that only one person holds is written down in the repo:
   - paths the scripts assume outside the repo;
   - where confidential data lives and who holds it;
   - the cluster account, partition and module details the scripts assume.
5. The repo states what it omits and why (confidential or large data), and where the omitted material lives.

### Working together

6. A shared task list exists, as a file or an issue tracker, and lists open work (W17 3b; W14 8c).
7. Changes are reviewed before merge, shown by the default branch's history or its branch protection (W14 8a).
8. CI runs the tests on every change, so a collaborator's change is checked without the author present.

## Restraints

- Pair programming and a communication policy (W14 8b; W17 3c) are suggestions in the report, never findings.
- A solo repo that expects no collaborator gets check 1 only, as a handoff to the author's future self.
- Check 7 asks for review that the team can sustain; a single maintainer's repo is "not applicable", with the reason.
- Check 8 asks for CI that runs the fast tests; a suite that needs an HPC cluster is excluded and named.
