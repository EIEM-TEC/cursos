---
type: change
status: complete-local
stage: 04-reconcile
approval: user-authorized-local-generation-and-output-cleanup
---

# Full EE program batch and consolidated outputs

## Scope

User requested the complete PDF batch, filenames starting with EE, fewer CSV
exports containing only machine-oriented numeric/relationship data, and full
Markdown programs alongside the PDFs for every course.

Owner: cursos. Existing JSON definitions, unrelated local changes and external
course references are preserved. Changes are local, without publication.

## Full PDF batch

All 81 complete program definitions are compiled with LuaLaTeX and Biber in an
isolated checkout using one recorded snapshot of the published profes data.
Every resulting page is rendered. Checks compare course codes, names, all
objective texts, eight program headings, evaluation totals and citation status.
Text bounds, blank pages and missing-character warnings are checked as well.

The first batch identified an existing BibTeX key mismatch: gonen2008dendis in
bibINS.bib versus gonen2008gendis in EE4801. The entry key was corrected without
changing the book's bibliographic facts. The validator now rejects unknown
bibliography keys before PDF generation. Each faculty member's qualifications
and contact block is kept together to avoid isolated trailing contact lines.
A complete final batch verifies that formatting change for all 81 programs.

## PDF filenames

The output directory is outputs/programas, not a separate root programas folder.
The 81 legacy area-prefixed names have been removed after checked EE-named
replacements were installed. Each program uses EE####-Course name.pdf.
There were no non-EE-school program PDFs in that folder: the retired files were
EE programs with obsolete area-prefixed filenames. Malla/graph PDFs are retained.
The prior generated PDFs were backed up outside the repository before replacement.

## CSV consolidation

Two interchange CSVs remain under outputs/csv:

- malla.csv: 142 placements, codes, plans, areas, numeric credits/hours, activity
  types, prerequisites, corequisites and saber codes; no program prose.
- equivalencias.csv: course/equivalent-code relationships and optional labels.

Eighteen old split CSV exports and four redundant outputs/tablas exports are
retired. The five former table commands now call the same consolidated exporter.
It only cleans known generated paths and preserves unrelated files. The two
numeric internal files outputs/mallas/areas.csv and datos_malla.csv remain.
The exporter never edits authoritative JSON or fixed external-course references.

## Markdown alongside PDF

All 81 full programs have matching .md and .pdf basenames in outputs/programas.
Central Markdown exports default to both parts in a single file. Provenance is
embedded in a generated comment, avoiding 81 extra manifest files. The separate
programas_md folder is removed; its previous check note is preserved here.
For --course-dir, the default remains Part I refresh with local Part II preserved.
The current shared-course and old-ID compatibility checks remain in force.

## Handoffs and state

README and the course contract describe the new commands and destinations.
base consumers need published filenames or an explicit local handoff; no download,
full-document synchronization, commit, push or institutional approval is claimed.
Existing six curriculum data warnings remain review items, unrelated to this batch.

## Rendered references and combined generator

The user additionally requested readable references in every Markdown program
and one generator producing both formats. scripts/bibliography.py parses the
existing BibTeX with Pybtex, decodes LaTeX accents/corporate names, and renders
numbered references without inventing missing fields. All 81 Markdown programs
now contain 447 rendered references. Bibliography file hashes and renderer hashes
are part of the generated provenance.

gen_programa.py calls the same Markdown writer immediately after PDF generation;
its normal per-course and --all commands produce both matching files. The
standalone Markdown command remains available for builds without TeX. A real
combined CLI build of EE0305 succeeded; an offline integration test protects the
paired-artifact contract. The 81 PDFs were rebuilt and checked across 541 pages.
