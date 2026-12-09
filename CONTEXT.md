# Cursos - authoritative curriculum maintenance

One job: maintain current curricular definitions and generate their products.

## Inputs
- Reference for recovered design intent: [CHAT_CONTEXT.md](CHAT_CONTEXT.md).
- Working: `inputs/cursos/` (select EE course JSONs by official code).
- Fixed references: `inputs/referencias_externas.json` (other schools; no programs).
- Reference: `AGENTS.md`, `README.md`, `inputs/catalogos.json`, and the selected
  bibliography under `inputs/bibliografias/` when the task needs them.
- Reference: `scripts/gen_programa.py` for its actual input list and remote
  faculty dependencies; select another generator only for its affected product.

Load selected rows and their linked definitions, not all generated programs.
Official curriculum definitions live here. Individual course repositories own
teaching materials; Transductores is `EE0305`; `IEE0305` is a compatibility alias only.

## Process
1. Inspect the existing diff and select the source JSONs. Preserve unrelated work.
2. Edit authoritative JSON inputs and run `python scripts/validate_curriculum.py`.
   Schemas live in `schemas/`; CSVs under `outputs/csv/` are optional exports.
   PDFs and `outputs/mallas/areas.csv` are derived.
   Shared courses have one EE definition with multiple placements. External
   references remain fixed; `scripts/import_malla.py` builds the small malla view
   without writing back to any input. TFG totals exclude that activity explicitly.
3. Run only affected generators from this repository root, as documented in
   README. For that course: `python scripts/gen_programa.py EE0305` generates
   both PDF and complete Markdown with rendered BibTeX references.
   Markdown exports use `python scripts/export_program_md.py EE0305` and live
   beside PDFs under `outputs/programas` with the same EE-code basename.
   With `--course-dir ../EE0305-Transductores`, the default refresh updates Part I
   and preserves local Part II; replacement requires `--reset-part-ii`.
4. If saber/area definitions change, run `python scripts/proc_areas.py` before
   affected malla/graph generation. Review the input lists of table generators.
5. Record mode and hashes of faculty inputs. Program builds now prefer the
   sibling `profes` checkout (or --profes-dir); standalone builds use published
   records. `profes/asignaciones_docentes.json` owns current-period teams.
   Course JSON docente codes are fallback reference lists, not term assignments.
   Render names and known titles; label provisional/reference states explicitly.
   Local changes are not publication and CV/contact data stay in profes.
6. Hand off affected definitions and products to `base` and teaching materials.
   If sibling repositories are absent, name the handoff; do not invent completion.

## Outputs
- Updated authoritative JSONs and affected products under `outputs/programas/`,
  `outputs/mallas/`, `outputs/graficos/`, or `outputs/tablas/`.
- A real task's change record under `changes/` when it crosses repositories.

## Check
The editor compares changed fields and referenced IDs with the source diff,
opens the affected rendered products, and records content/layout checks and
downstream handoffs. A generator's success alone does not prove synchronization,
publication, or institutional approval.

## Consumers
- `base` consumes published PDFs; text and tables require explicit maintenance.
- `EE0305-Transductores` aligns delivery to EE0305; no automatic synchronization exists.
- Historical consumers in `profes` and `transicion` still point to `CLIE`;
  review their baseline before proposing a source change.

## Faculty-only local refresh

`export_program_md.py --course-dir PATH --part II --refresh-faculty` updates
only section 8, preserving all other local content and the protected Part I.
The faculty owner remains profes; agreement period/status must stay visible.
