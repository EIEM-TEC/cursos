# Checks: EE identity and lightweight malla

- pass: 86 EE-only definition filenames, one per code; 81 complete programs preserved.
- pass: shared EE0806 has one program and AER/SCF placements; no placement-only files remain.
- pass: 29 external records validate against a basic-only schema; program fields rejected.
- pass: all 239 public main-plan entries match code, semester, credits and prerequisite/corequisite codes.
- pass: source links resolve, placement coordinates are unique and all files match schemas.
- pass: 15 unit/integration tests, including source nonmutation, shared identity, alias compatibility and local Part II preservation.
- pass: all 81 Markdown programs export and CLI --check passes.
- pass: PDF generator input validation passes for all 81 complete programs.
- pass: both historical migration stages reproduce every current input JSON from the preserved CSV data and verified public-plan snapshot.
- pass: area, plan, trait, placement and named-trait table generators run in isolation.
- pass: generated four-page malla and individual PDFs build; degree totals 180, emphasis share 25%.
- pass: EE0305 and shared EE0806 PDFs build with the recorded faculty snapshot; all pages rendered and contact sheet reviewed.
- pass: small import contains 142 placements and no program text; source bytes remain unchanged on repeat imports.
- review: six inherited data warnings remain; TFG full syllabi remain explicitly pending.

Tests and builds ran locally. Publication, cached PDF updates and institutional approval are separate states.
