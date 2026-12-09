"""Integration checks for semester-content preservation and explicit reset."""
import hashlib
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

import export_program_md as export


class ExportChecks(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.course = Path(self.temp.name)
        self.program = self.course / "program"
        self.program.mkdir()
        self.first = export.export_i(export.Source(export.ROOT), "IEE0305")
        self.local = "## II parte: Aspectos operativos\n\nLocal MEMS methodology and custom evaluation.\n"
        (self.program / "program.md").write_text(self.first + export.MARKER + self.local, encoding="utf-8")
        (self.program / "baseline.json").write_text(json.dumps({"course_id": "IEE0305", "protected_prefix_sha256": export.digest(self.first.encode())}), encoding="utf-8")

    def run_export(self, *options, success=True):
        result = subprocess.run([sys.executable, str(export.ROOT / "scripts/export_program_md.py"), "IEE0305", "--course-dir", str(self.course), *options], capture_output=True, text=True)
        self.assertEqual(result.returncode == 0, success, result.stdout + result.stderr)

    def text(self):
        return (self.program / "program.md").read_text(encoding="utf-8")

    def test_both_preserves_existing_part_ii(self):
        self.run_export("--part", "both")
        self.assertEqual(self.text().split(export.MARKER)[1], self.local)
        self.run_export("--check")

    def test_part_ii_export_requires_explicit_reset_to_replace_local(self):
        self.run_export("--part", "II")
        self.assertEqual(self.text(), self.first + export.MARKER + self.local)
        self.run_export("--part", "II", "--reset-part-ii")
        actual_i, actual_ii = self.text().split(export.MARKER)
        self.assertEqual(actual_i, self.first)
        self.assertNotEqual(actual_ii, self.local)
        self.assertIn("60 %", actual_ii)

    def test_corrupt_part_i_is_not_silently_rebaselined(self):
        path = self.program / "program.md"
        path.write_text(self.text().replace("Transductores", "Changed", 1), encoding="utf-8")
        old = path.read_bytes()
        self.run_export(success=False)
        self.assertEqual(path.read_bytes(), old)

    def test_check_does_not_write_files(self):
        paths = list(self.program.iterdir())
        before = {p.name: hashlib.sha256(p.read_bytes()).hexdigest() for p in paths}
        self.run_export("--check")
        self.assertEqual(before, {p.name: hashlib.sha256(p.read_bytes()).hexdigest() for p in paths})

    def test_new_course_requires_both_parts(self):
        (self.program / "program.md").unlink()
        (self.program / "baseline.json").unlink()
        self.run_export(success=False)
        self.assertFalse((self.program / "program.md").exists())
        self.run_export("--part", "both")
        self.assertTrue(self.text().startswith("# EE0305"))
        self.assertEqual(self.text().count(export.MARKER), 1)

    def test_faculty_refresh_preserves_local_sections_and_part_i(self):
        path = self.program / "program.md"
        before_team = self.local + "\n### 8. Persona docente\n\nOld Teacher\n\n"
        after_team = "### 9. Notas locales\n\nKeep these semester notes.\n"
        path.write_text(self.first + export.MARKER + before_team + after_team, encoding="utf-8")
        self.run_export("--part", "II", "--refresh-faculty")
        actual_i, actual_ii = self.text().split(export.MARKER)
        self.assertEqual(actual_i, self.first)
        self.assertTrue(actual_ii.startswith(self.local + "\n"))
        self.assertTrue(actual_ii.endswith(after_team))
        self.assertNotIn("Old Teacher", actual_ii)
        self.assertIn("Equipo docente en definición", actual_ii)
        self.assertIn("I semestre de 2027", actual_ii)
        self.assertNotIn("**Correo:**", actual_ii)
        saved = {p.name: p.read_bytes() for p in self.program.iterdir()}
        self.run_export("--part", "II", "--refresh-faculty", "--check")
        self.assertEqual(saved, {p.name: p.read_bytes() for p in self.program.iterdir()})
        self.run_export("--part", "II", "--refresh-faculty")
        self.assertEqual(path.read_bytes(), saved['program.md'])

    def test_faculty_refresh_missing_heading_does_not_write(self):
        before = {p.name: p.read_bytes() for p in self.program.iterdir()}
        self.run_export("--part", "II", "--refresh-faculty", success=False)
        self.assertEqual(before, {p.name: p.read_bytes() for p in self.program.iterdir()})

    def test_central_export_combines_both_parts_and_matches_pdf_basename(self):
        target = self.course / "central"
        command = [sys.executable, str(export.ROOT / "scripts/export_program_md.py"), "EE0305", "--output-dir", str(target)]
        result = subprocess.run(command, capture_output=True, text=True)
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        path = target / "EE0305-Transductores.md"
        content = path.read_text(encoding="utf-8")
        self.assertTrue(content.startswith("# EE0305"))
        self.assertIn("## I parte:", content)
        self.assertIn("## II parte:", content)
        self.assertIn("source_fingerprint_sha256", content)
        self.assertEqual([p.name for p in target.iterdir()], [path.name])
        before = path.read_bytes()
        result = subprocess.run(command + ["--check"], capture_output=True, text=True)
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        self.assertEqual(before, path.read_bytes())


if __name__ == "__main__":
    unittest.main()
