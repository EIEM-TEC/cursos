# Full PDF batch

- pass: all 81 complete EE programs compiled using LuaLaTeX and Biber.
- pass: final full batch has 541 pages; every page rendered.
- pass: codes, names, every objective, eight program sections and 100% evaluation totals found.
- pass: zero unresolved citation warnings, missing-character warnings, blank pages or text spans outside page bounds.
- pass: faculty blocks kept together; visual spot checks include the former EE4801 trailing-page case.
- pass: 81 installed PDFs match their recorded hashes. Source faculty bytes are recorded in build-provenance.json.

# PDF filenames

- pass: exactly 81 PDF filenames start EE####-; no area-prefixed legacy copies remain.
- pass: all 81 prior generated PDFs backed up before replacement; retired names/hashes recorded separately.
- pass: graphs and malla PDFs preserved; no non-EE-school course PDFs were present in the program folder.

# Markdown and references

- pass: 81 complete Markdown files share their PDF basenames under outputs/programas.
- pass: all 447 selected references rendered from existing BibTeX, with correct course order and titles.
- pass: corporate authors, escaped characters, publication links, series and optional fields covered by tests.
- pass: obsolete programas_md folder removed; its prior check note retained here.
- pass: standalone --all --check passes. Local Part II preservation and old-ID compatibility tests pass.

# Combined generator

- pass: gen_programa.py generates both artifacts by default.
- pass: real CLI run for EE0305 produced the PDF and complete referenced Markdown; all PDF pages equal its checked batch version.
- pass: offline regression test verifies the paired-file behavior without network or TeX dependencies.
- pass: 25 automated tests across curriculum, Markdown, bibliography and combined generation.

# Consolidated CSVs

- pass: only outputs/csv/malla.csv and equivalencias.csv remain as interchange exports.
- pass: 18 split exports and four duplicate table exports retired; old entry points use the consolidated writer.
- pass: no objectives, methodology, evaluation prose, bibliography prose or faculty contacts exported to CSV.
- pass: the two internal numeric malla/area calculation CSVs remain.
- pass: source JSON, fixed external references and unrelated export files remain unchanged by export.

All results are local. No commit, publication, base synchronization or institutional approval is implied.
