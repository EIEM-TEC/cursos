# Persona docente from profes JSON

Owner and evidence: [profes change record](../../../profes/changes/2026-12-07-json-cv-docencia/change.md).

Current agreements are in the single profes/asignaciones_docentes.json (2027-I,
en_definicion). Both generators use the same name/title resolver, preferring the
local profes checkout or --profes-dir. Standalone use reads the published minimal
JSON directory; no legacy faculty CSV fallback or private CV/contact output remains.
The actual agreement teams override older course-reference codes; other courses
are labeled reference teams pending assignment. All 81 central Markdown programs
were refreshed; local editable Part II documents were preserved.

The teacher-aware PDF batch compiled 81 programs and checked 491 rendered pages,
including teacher names and status. Profile conversion then preserved all name/title
values and a real EE0305 PDF+Markdown build verified the JSON-only reader.
New source files are local and require deliberate publication for standalone users.
