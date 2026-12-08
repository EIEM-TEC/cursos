"""Check the combined artifact contract offline; real TeX is checked by batch builds."""
import importlib.util
import io
import json
from pathlib import Path
import subprocess
import tempfile
import unittest
from contextlib import redirect_stdout
from unittest.mock import patch

from pypdf import PdfWriter

from curriculum import ROOT
from faculty import FacultyDirectory


class CombinedGeneratorChecks(unittest.TestCase):
    def test_pdf_builder_also_writes_markdown_with_rendered_references(self):
        source = json.loads((ROOT / 'inputs/cursos/EE0305.json').read_text(encoding='utf-8'))
        codes = source['docentes'][0]['profesores']
        real_run = subprocess.run

        def no_biber(command, *args, **kwargs):
            if command[0] == 'biber':
                return subprocess.CompletedProcess(command, 0)
            return real_run(command, *args, **kwargs)

        def fake_tex(document, output, **kwargs):
            writer = PdfWriter()
            writer.add_blank_page(width=612, height=792)
            with Path(output).with_suffix('.pdf').open('wb') as stream:
                writer.write(stream)

        spec = importlib.util.spec_from_file_location('combined_generator_under_test', ROOT / 'scripts/gen_programa.py')
        module = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(module)
        with tempfile.TemporaryDirectory() as folder:
            module.PROGRAM_OUTPUTS = Path(folder)
            data_root = Path(folder) / 'profes'
            (data_root / 'personas').mkdir(parents=True)
            (data_root / 'personas.json').write_text(json.dumps({'personas': codes}), encoding='utf-8')
            names = []
            for i, code in enumerate(codes):
                name = f'Test Person {i}'
                names.append(name)
                (data_root / f'personas/{code}.json').write_text(json.dumps({'codigo': code, 'datos': {'nombre': name, 'titulo': ''}}), encoding='utf-8')
            (data_root / 'asignaciones_docentes.json').write_text(json.dumps({'periodo': '2027-I', 'estado': 'en_definicion', 'actualizado': '2026-12-07', 'asignaciones': {'EE0305': names}}), encoding='utf-8')
            module.FACULTY = FacultyDirectory(ROOT, data_root)
            with patch.object(module.Document, 'generate_pdf', autospec=True, side_effect=fake_tex), \
                 patch.object(subprocess, 'run', side_effect=no_biber), redirect_stdout(io.StringIO()):
                pdf, markdown = module.generar_programa('EE0305')
            self.assertEqual(pdf.stem, markdown.stem)
            self.assertEqual(pdf.name, 'EE0305-Transductores.pdf')
            self.assertTrue(pdf.exists())
            text = markdown.read_text(encoding='utf-8')
            self.assertIn('## I parte:', text)
            self.assertIn('## II parte:', text)
            self.assertIn('Sensors, actuators, and their interfaces', text)
            self.assertNotIn('ida2020sensors', text)
            self.assertIn('Test Person 0', text)
            self.assertIn('I semestre de 2027', text)


if __name__ == '__main__':
    unittest.main()
