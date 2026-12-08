# Four sequence-number corrections

User authorized correcting four numbering issues, regenerating the affected
programs and checking them; the two historical saber links stay pending.

| Course | Section | Before | After |
| --- | --- | --- | --- |
| EE4807 | metodologia | 1, 1, 2, 3 | 1, 2, 3, 4 |
| EE5003 | metodologia | 1, 2, 3, 3, 3 | 1, 2, 3, 4, 5 |
| EE6901 | metodologia | 1, 1, 1, 1 | 1, 2, 3, 4 |
| EE7003 | objetivos | 0, 1, 1, 1, 1 | 0, 1, 2, 3, 4 |

Only consecutivo values changed. All academic text, list order and unrelated
inputs were preserved, verified against pre-edit input hashes and JSON copies.
The general objective remains sequence 0 in EE7003.

## Regeneration

Ran `python scripts/gen_programa.py EE4807 EE5003 EE6901 EE7003
--profes-dir ../profes --keep-aux` using the repository LuaLaTeX/Biber workflow.
Installed four PDF/Markdown pairs in outputs/programas, preserving filenames.
Backups and build diagnostics remain in the temporary numbering batch folder;
build auxiliaries were moved out of the program output folder after checking.

## Checks

- Course schema and reference validation passed. Only CIB0105 and SCF1003
  historical-link warnings remain; their source data was not changed.
- All four Markdown exports passed `--check` against current JSON.
- All objectives and methodology entries were found in both formats.
- All 24 PDF pages rendered with Poppler and were visually reviewed.
- No blank pages, replacement characters, outside-page text or unresolved
  citation/reference warnings detected.
- Extracted PDF text matches the preceding versions: sequence metadata does not
  change the program's bullet presentation. Academic content remains intact.
- EE5003 Biber reports invalid ISBN values in existing entries capehart2020guide,
  thumann2020handbook and hohenthal2021footprint. References render; bibliographic
  source data was preserved for a separate evidence-based review.

File hashes, sequence changes and per-program checks are in verification.json.
This is a local source/output correction; no commit, publication, institutional
approval or base synchronization is implied. No academic wording or plan
structure changed, so no base prose edit was made.
