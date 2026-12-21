# Profile: paper

For code that exists to reproduce a paper's results.
Sources: S13 and W17 (see [`../sources.md`](../sources.md)).
These checks extend dimensions 1-9 of `SKILL.md`; the restraints below override the dimensions' restraints.

## Checks

Each check is a pass or a finding. A finding names the file, or the missing file, and the fix.

### Results

1. Every figure, table and number the paper reports maps to a script and the command that produces it, and the README lists the mapping (S13 1).
2. No manual step lies between raw data and a reported result: no hand edits of data, no pasted numbers, no point-and-click export (S13 2).
3. The environment is locked to exact versions of the language, the packages and the external programs, in a file the manager reads (S13 3; W17 2g).
4. Every stochastic result has its seed recorded in the code or the output (S13 6).
5. The data behind each plot is saved in a text format, so a reader can redraw the plot (S13 7).
6. An expensive intermediate result (an HPC run, a long fit) is stored in a standard format beside the command that regenerates it (S13 5).
7. Numbers in rendered documents are computed from results, not typed (S13 9).
8. One entry point reruns everything, in the manner of a "runall" script (W17 Box 2).

### Data and layout

9. Raw data is kept unedited, and every processing step is scripted (W17 1a, 1e).
10. The layout separates raw data, generated results, source and documents, and files are named for their content or function (W17 4, 4f).

### Release

11. Each submitted or published version of the paper has a tag, and the tagged state is archived with a DOI (S13 10; W17 2j). A tag marks a deliverable; a tag for anything else is a finding.
12. The README gives the title, the purpose, up-to-date contact information and an example command (W17 3a).
13. LICENSE and CITATION files are present (W17 3d, 3e).
14. Once the repo has a tag, a changelog records what changed between tags (W17 5f).

### Tests

15. Tests follow dimension 4 as written.

### Provenance of a mirror

A repo that mirrors another group's archive adds three checks.
Checks 2, 9 and 10, and dimensions 1, 2, 3, 5 and 6, apply to what the mirror adds; the frozen source stays as archived.
The three checks:

16. The README states the source archive and its DOI.
17. The README states what is unmodified and what is added.
18. Checksums verify that the unmodified files match the source.

## Restraints

- Known-answer tests on the critical components measure the suite; it carries no coverage target.
- Treat CI as optional, unless the handoff add-on applies; its check 8 then stands.
- A re-analysis of someone else's paper applies check 11 to its own releases.
- Ask for docstrings only on functions the scripts call.
- The code serves one paper: judge its interface by what the scripts call, and leave public-interface and deprecation policy to the `library` profile.
- A check the repo cannot meet because the data is confidential is "not applicable", with the reason and what the README says in its place.
