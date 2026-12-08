# Checks: JSON migration

- pass: all 139 course files and shared catalogs satisfy both schemas and reference checks.
- pass: all 18 original source tables retain their data under the documented normalization rules.
- pass: both Markdown parts of all 81 local programs equal the CSV baseline exactly.
- pass: CLI exports all 81 programs to an isolated directory and --check reports no changes.
- pass: 8 curriculum tests plus 5 existing Markdown preservation tests.
- pass: Transductores PDF builds in both versions; extracted text and all seven rasterized pages match exactly at scale 1000. Contact sheet visually inspected.
- pass: all five malla PDFs and six graph PDFs build; text and rasterized pages match exactly at scale 700.
- pass: six generated CSV products match byte for byte (listed in verification.json).
- pass: CSV export writes 18 files under outputs/csv; generator builds run without source CSVs.
- pass: all Python scripts compile; source-path audit finds no remaining active local CSV input reads.
- review: six pre-existing data warnings retained and reported by validate_curriculum.py.

These are local generation and equivalence checks, not publication or institutional approval.
