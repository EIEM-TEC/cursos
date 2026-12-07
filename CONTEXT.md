# Cursos - authoritative curriculum maintenance

One job: maintain current curricular definitions and generate their products.

## Inputs
- Reference for recovered design intent: [CHAT_CONTEXT.md](CHAT_CONTEXT.md).
- Working: `inputs/cursos/` (select the CSVs and course IDs relevant to the task).
- Reference: `AGENTS.md`, `README.md`, `inputs/saberes/`, and the selected
  bibliography under `inputs/bibliografias/` when the task needs them.
- Reference: `scripts/gen_programa.py` for its actual input list and remote
  faculty dependencies; select another generator only for its affected product.

Load selected rows and their linked definitions, not all generated programs.
Official curriculum definitions live here. Individual course repositories own
teaching materials; Transductores is curriculum ID `IEE0305`, code `EE0305`.

## Process
1. Inspect the existing diff and select the source CSVs. Preserve unrelated work.
2. Edit authoritative inputs. PDFs and `outputs/mallas/areas.csv` are derived.
3. Run only affected generators from this repository root, as documented in
   README. For that course: `python scripts/gen_programa.py IEE0305`.
4. If saber/area definitions change, run `python scripts/proc_areas.py` before
   affected malla/graph generation. Review the input lists of table generators.
5. Record the revision/hash of published faculty inputs used by program builds.
   They come from GitHub, not automatically from a sibling `profes` checkout.
6. Hand off affected definitions and products to `base` and teaching materials.
   If sibling repositories are absent, name the handoff; do not invent completion.

## Outputs
- Updated authoritative CSVs and affected products under `outputs/programas/`,
  `outputs/mallas/`, `outputs/graficos/`, or `outputs/tablas/`.
- A real task's change record under `changes/` when it crosses repositories.

## Check
The editor compares changed fields and referenced IDs with the source diff,
opens the affected rendered products, and records content/layout checks and
downstream handoffs. A generator's success alone does not prove synchronization,
publication, or institutional approval.

## Consumers
- `base` consumes published PDFs; text and tables require explicit maintenance.
- `transductores` aligns delivery to IEE0305; no automatic synchronization exists.
- Historical consumers in `profes` and `transicion` still point to `CLIE`;
  review their baseline before proposing a source change.
