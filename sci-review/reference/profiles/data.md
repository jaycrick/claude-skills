# Profile: data

For a dataset released for reuse.
References: Wilson et al. (2017), "Good enough practices in scientific computing", PLoS Comput Biol 13(6): e1005510, doi:10.1371/journal.pcbi.1005510 (W17), section 1 "Data management"; Barker et al. (2022), "Introducing the FAIR Principles for research software", Sci Data 9: 622, doi:10.1038/s41597-022-01710-x (B22).
These checks extend dimensions 1-9 of `SKILL.md`; the restraints below override the dimensions' restraints.
B22 covers research software, and this profile applies its licence and identifier principles to the dataset.

## Checks

Each check is a pass or a finding. A finding names the file, or the missing file, and the fix.

### Source and derivation

1. The source material is preserved unedited, with a checksum for each file (W17 1a).
   When the source cannot be redistributed, the repo names it, says how to obtain it and identifies the exact copy used (edition, scan or DOI).
2. Every derived file is regenerated from the source by a script, and the README gives the command (W17 1e).
3. Each value traces to its place in the source: page, table or figure.
4. A manual transcription or digitising step is described, with its estimated error and how it was checked.

### Tables

5. Tables are tidy: one observation per row, one variable per column (W17 1d).
6. Tables use open text formats such as CSV (W17 1c).
7. Every table has a unique key per record, and tables that join share that key (W17 1f). A key with empty values is a finding.
8. A column dictionary gives each column's name, type, units, allowed values and missing-value code.

### Tests

9. Tests check the table structure: columns, types, keys, allowed values.
10. Tests check totals against the source: a sum, a count or a published check total.

### Release

11. A data licence is present and is separate from the code licence (B22 R1.1; W17 3d).
12. Versioned releases carry a changelog that states which values changed.
13. The dataset has a DOI from a reputable repository (W17 1g; B22 F1).
14. The README leads a reader who wants only the data straight to it: where it is, its format and its licence.
15. Citation information covers both the dataset and the source paper (W17 3e).

## Restraints

- A README table and a test suite stand in for a schema framework; propose no schema tool.
- Ask for no package interface beyond a loader.
- Ask for no coverage target; the tests of checks 9 and 10 are the suite.
- A check total the source does not publish is "not applicable"; name what the tests check in its place.
