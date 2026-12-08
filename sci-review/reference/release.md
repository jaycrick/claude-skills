# Checklist: release

For a version about to be tagged or published.
Reference: Barker et al. (2022), "Introducing the FAIR Principles for research software", Sci Data 9: 622, doi:10.1038/s41597-022-01710-x (B22).
Run it for `/sci-review release` and at the version step of Housekeeping in `SKILL.md`.
B22 asks nothing about tests, quality or reproducibility, so this checklist adds to the audit: run both.

## Checks

Each item is pass, fail with the fix, or not applicable with the reason.

### Identifiers

1. Each released version has its own persistent identifier (B22 F1.2).
2. The software as a whole has an identifier that resolves to its latest version (B22 F1).

### Metadata

3. `CITATION.cff` gives the version, the release date, the identifier and the authors (B22 F2).
4. The version and the identifier agree across `CITATION.cff`, the package metadata, the changelog and the tag (B22 F3).
5. The metadata is held somewhere that outlasts the repo, such as Zenodo (B22 A2).

### Interoperability

6. Inputs and outputs use the formats that the field's community uses (B22 I1).
7. Dependencies are referenced with their versions (B22 I2, R2).

### Reuse

8. A licence file is present, and the package metadata names its SPDX identifier (B22 R1.1).
9. Tags and the changelog give the provenance of each version (B22 R1.2).

## Done when

Every item is recorded as pass, as fail with the fix, or as not applicable with the reason.
