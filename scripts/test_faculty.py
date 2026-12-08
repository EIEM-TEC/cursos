"""Check provisional teams, missing titles, source priority and publication mode."""
import json
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

from curriculum import ROOT
from faculty import FacultyDirectory, display_name, team_description
from export_program_md import Source, export_ii


class FacultyChecks(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.profes = Path(self.temp.name) / 'profes'
        self.profes.mkdir()
        (self.profes / 'personas').mkdir()
        people = [{'codigo': 'ONE0', 'nombre': 'Persona Uno', 'titulo': '', 'cedula': 'private-id', 'correo': 'private@example.invalid'},
                  {'codigo': 'TWO0', 'nombre': 'Persona Dos', 'titulo': 'Ph.D.'}]
        (self.profes / 'personas.json').write_text(json.dumps({'version': 1, 'personas': [p['codigo'] for p in people]}), encoding='utf-8')
        for person in people:
            (self.profes / f"personas/{person['codigo']}.json").write_text(json.dumps({'codigo': person['codigo'], 'datos': {k: v for k,v in person.items() if k != 'codigo'}}), encoding='utf-8')
        self.path = self.profes / 'asignaciones_docentes.json'
        self.data = {'periodo': '2027-I', 'estado': 'en_definicion', 'actualizado': '2026-12-07',
                     'asignaciones': {'EE0305': ['Persona Uno', 'Persona Dos']}}
        self.save()

    def save(self):
        self.path.write_text(json.dumps(self.data, ensure_ascii=False), encoding='utf-8')

    def test_provisional_agreement_overrides_old_reference(self):
        directory = FacultyDirectory(ROOT, self.profes)
        team = directory.team('EE0305', ['TWO0'])
        self.assertEqual([p['nombre'] for p in team['personas']], ['Persona Uno', 'Persona Dos'])
        self.assertIn('I semestre de 2027', team_description(team))
        self.assertIn('en definición', team_description(team))
        self.assertEqual(display_name(team['personas'][0]), 'Persona Uno')
        self.assertIn('profes/asignaciones_docentes.json', directory.used)

    def test_other_courses_are_explicitly_reference_teams(self):
        team = FacultyDirectory(ROOT, self.profes).team('EE0405', ['TWO0', 'PDPI'])
        self.assertEqual(team['estado'], 'referencia')
        self.assertIn('pendiente de confirmación', team_description(team))
        self.assertEqual(display_name(team['personas'][0]), 'Persona Dos, Ph.D.')
        self.assertEqual(team['personas'][1]['nombre'], 'Por definir')

    def test_unknown_name_is_not_silently_replaced(self):
        self.data['asignaciones']['EE0305'] = ['Unknown Person']
        self.save()
        with self.assertRaisesRegex(ValueError, 'unknown or ambiguous'):
            FacultyDirectory(ROOT, self.profes).team('EE0305', [])

    def test_markdown_has_names_period_status_and_no_private_fields(self):
        src = Source(ROOT, profes_dir=self.profes)
        text = export_ii(src, 'EE0305').split('### 8. Persona docente', 1)[1]
        self.assertIn('Persona Uno', text)
        self.assertIn('Persona Dos, Ph.D.', text)
        self.assertIn('2027', text)
        self.assertNotIn('private-id', text)
        self.assertNotIn('private@example.invalid', text)
        self.assertNotIn('ONE0', text)

    def test_explicit_missing_checkout_fails_instead_of_switching_source(self):
        with self.assertRaises(FileNotFoundError):
            FacultyDirectory(ROOT, self.profes / 'missing')


if __name__ == '__main__':
    unittest.main()
