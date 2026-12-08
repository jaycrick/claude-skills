# Profile: library

For code that others install and build on.
References: Hunter-Zinck et al. (2021), "Ten simple rules on writing clean and reliable open-source scientific software", PLoS Comput Biol 17(11): e1009481, doi:10.1371/journal.pcbi.1009481 (HZ21); Barker et al. (2022), "Introducing the FAIR Principles for research software", Sci Data 9: 622, doi:10.1038/s41597-022-01710-x (B22).
These checks extend dimensions 1-9 of `SKILL.md`; the restraints below override the dimensions' restraints.
The release checks in [`../release.md`](../release.md) run at a version bump.

## Checks

Each check is a pass or a finding. A finding names the file, or the missing file, and the fix.

### Code

1. One style guide governs the code, and a formatter and a linter enforce it, configured in the repo (HZ21 1).
2. Each function has one purpose and takes about five arguments at most; a function with more takes a parameter object (HZ21 3).
3. Each public function validates its inputs and raises an error that names the offending argument (HZ21 5).

### Tests

4. Each unit test checks one behaviour, in isolation from other dependencies, and runs quickly (HZ21 6).
5. Each fixed bug has a test that fails without the fix (HZ21 7; W14 5c).
6. Coverage is measured and reported. The floor is 60%, or the repo's own threshold where that is higher, and every critical component is covered (HZ21 8).
7. End-to-end and regression tests compare outputs with earlier outputs within stated tolerances (HZ21 9).
8. CI runs the linter, the type check and the tests on every change (HZ21 10).

### Public interface

9. The exports are explicit: a reader can list the public objects from one place.
10. Versions follow semantic versioning, and a changelog records each release.
11. A removed or changed interface has a deprecation path: a warning for at least one release before removal.
12. Every public object has a docstring with its parameters, returns, units and a runnable example.
13. The quickstart runs as written.
14. The docs site builds without warnings, and CI executes its examples.
15. The package installs into a fresh environment from its release tag.
16. Runtime dependencies carry bounds (a minimum, and a maximum where one is known to break), not exact pins.

### Boundaries

17. A study that shows behaviour but asserts nothing (a validation or benchmark notebook) is judged under dimension 9.

## Restraints

- Add no feature for a user who does not exist.
- A coverage number never outranks a known-answer test on a critical component.
- A style guide the repo already follows stands; propose a change only when the repo follows none.
