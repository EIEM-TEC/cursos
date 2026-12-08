"""Check course identity, shared programs, external isolation and malla import."""
import json
import csv
from pathlib import Path
import shutil
import tempfile
import unittest

from curriculum import Curriculum, ROOT, export_csv, unique_keys, write_json
from import_malla import import_malla
from validate_curriculum import validate, audit_warnings


class CurriculumChecks(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name)
        shutil.copytree(ROOT / 'inputs', self.root / 'inputs')
        shutil.copytree(ROOT / 'schemas', self.root / 'schemas')
        self.path = self.root / 'inputs/cursos/EE0305.json'

    def edit(self, action):
        data = json.loads(self.path.read_text(encoding='utf-8'))
        action(data)
        write_json(self.path, data)

    def test_only_ee_files_and_all_sources_validate(self):
        self.assertFalse(list((self.root / 'inputs').rglob('*.csv')))
        self.assertTrue(all(p.stem.startswith('EE') for p in (self.root / 'inputs/cursos').glob('*.json')))
        self.assertEqual(validate(self.root), [])

    def test_shared_course_has_one_full_program_and_both_placements(self):
        c = json.loads((self.root / 'inputs/cursos/EE0806.json').read_text(encoding='utf-8'))
        self.assertEqual(len(c['objetivos']), 5)
        self.assertEqual({u['plan'] for u in c['ubicaciones']}, {'AER', 'SCF'})
        self.assertEqual(Curriculum(self.root).resolve('AER0806'), 'EE0806')
        self.assertEqual(Curriculum(self.root).resolve('SCF0806'), 'EE0806')
        self.assertEqual(len([r for r in Curriculum(self.root).rows('cursos_obj') if r['id']=='EE0806']),5)

    def test_missing_field_wrong_type_and_unknown_reference_fail(self):
        self.edit(lambda c: c.pop('nombre'))
        self.assertTrue(any('nombre' in e for e in validate(self.root)))
        self.edit(lambda c: c.update(nombre='Transductores', creditos='two'))
        self.assertTrue(any('creditos' in e for e in validate(self.root)))
        self.edit(lambda c: c.update(creditos=2))
        self.edit(lambda c: c['ubicaciones'][0]['requisitos'].append('EE9999'))
        self.assertTrue(any('unknown course EE9999' in e for e in validate(self.root)))

    def test_unknown_saber_and_duplicate_position_fail(self):
        self.edit(lambda c: c['ubicaciones'][0]['saberes'][0]['codSaber'].append('UNKNOWN'))
        self.assertTrue(any('unknown saber UNKNOWN' in e for e in validate(self.root)))
        self.edit(lambda c: c['ubicaciones'].append(c['ubicaciones'][0].copy()))
        self.assertTrue(any('duplicate placement' in e for e in validate(self.root)))

    def test_missing_bibliography_key_fails_before_pdf_generation(self):
        self.edit(lambda c: c['bibliografia'][0]['bibtex'].append('missing_book'))
        self.assertTrue(any('unknown bibliography key missing_book' in e for e in validate(self.root)))

    def test_duplicate_json_key_is_rejected(self):
        with self.assertRaisesRegex(ValueError, 'Duplicate JSON key'):
            json.loads('{"creditos": 2, "creditos": 9}', object_pairs_hook=unique_keys)

    def test_external_courses_cannot_acquire_owned_program_sections(self):
        p=self.root / 'inputs/referencias_externas.json'
        d=json.loads(p.read_text(encoding='utf-8'))
        self.assertTrue(all(not r['codigo'].startswith('EE') for r in d['cursos']))
        d['cursos'][0]['objetivos']=[]
        write_json(p,d)
        self.assertTrue(any('objetivos' in e for e in validate(self.root)))

    def test_three_official_tfg_codes_and_explicit_missing_program_status(self):
        for code,plan in [('EE1501','INS'),('EE1502','AER'),('EE1503','SCF')]:
            c=json.loads((self.root / f'inputs/cursos/{code}.json').read_text(encoding='utf-8'))
            self.assertEqual(c['tipoActividad'],'trabajo_final_graduacion')
            self.assertEqual(c['estadoPrograma'],'pendiente')
            self.assertEqual(c['ubicaciones'][0]['plan'],plan)
            self.assertEqual(c['ubicaciones'][0]['requisitos'],['EE1101'])
            self.assertEqual(c['ubicaciones'][0]['correquisitos'],['EE1102'])
            self.assertNotIn('objetivos',c)

    def test_import_is_small_has_resolved_links_and_does_not_change_sources(self):
        before={str(p):p.read_bytes() for p in (self.root / 'inputs').rglob('*') if p.is_file()}
        path=import_malla(self.root)
        data=json.loads(path.read_text(encoding='utf-8'))
        self.assertEqual(len(data['ubicaciones']),142)
        self.assertTrue(all('objetivos' not in r for r in data['ubicaciones']))
        known={r['codigo'] for r in data['ubicaciones']}
        self.assertTrue(all(ref in known for r in data['ubicaciones'] for k in ('requisitos','correquisitos') for ref in r[k]))
        for plan in ('INS','AER','SCF'):
            rows=[r for r in data['ubicaciones'] if r['plan'] in ('TRC',plan) and r['semestre']<=10 and r['tipoActividad']!='trabajo_final_graduacion']
            self.assertEqual(sum(r['creditos'] for r in rows),180)
        self.assertEqual(before,{str(p):p.read_bytes() for p in (self.root / 'inputs').rglob('*') if p.is_file()})
        first=path.read_bytes();import_malla(self.root);self.assertEqual(first,path.read_bytes())
        with self.assertRaises(ValueError):import_malla(self.root,self.root/'inputs/generated.json')

    def test_csv_exports_are_derived_and_protect_inputs(self):
        legacy=self.root/'outputs/csv/cursos/cursos_obj.csv'
        legacy.parent.mkdir(parents=True)
        legacy.write_text('legacy',encoding='utf-8')
        before={str(p):p.read_bytes() for p in (self.root/'inputs').rglob('*') if p.is_file()}
        output=export_csv(self.root)
        self.assertEqual({p.name for p in output.rglob('*.csv')},{'malla.csv','equivalencias.csv'})
        with (output/'malla.csv').open(encoding='utf-8',newline='') as stream:
            reader=csv.DictReader(stream);rows=list(reader)
            self.assertEqual(len(rows),142)
            self.assertNotIn('objetivo',reader.fieldnames)
            self.assertNotIn('metodologia',reader.fieldnames)
            self.assertEqual(sum(int(r['creditos']) for r in rows if r['plan'] in ('TRC','INS') and int(r['semestre'])<=10 and r['tipoActividad']!='trabajo_final_graduacion'),180)
        with (output/'equivalencias.csv').open(encoding='utf-8',newline='') as stream:
            rows=list(csv.DictReader(stream))
            self.assertTrue(any(r['codigo_curso']=='FI1201' and r['codigo_equivalente']=='FI2201' for r in rows))
        keep=output/'unrelated.csv';keep.write_text('keep',encoding='utf-8')
        export_csv(self.root)
        self.assertEqual(keep.read_text(encoding='utf-8'),'keep')
        self.assertEqual(before,{str(p):p.read_bytes() for p in (self.root/'inputs').rglob('*') if p.is_file()})
        with self.assertRaises(ValueError):export_csv(self.root,self.root/'inputs/csv')

    def test_existing_anomalies_remain_reviewable(self):
        warnings='\n'.join(audit_warnings(self.root))
        self.assertIn('CIB0105',warnings)
        self.assertIn('SCF1003',warnings)
        for code, section, expected in [
            ('EE4807', 'metodologia', [1, 2, 3, 4]),
            ('EE5003', 'metodologia', [1, 2, 3, 4, 5]),
            ('EE6901', 'metodologia', [1, 2, 3, 4]),
            ('EE7003', 'objetivos', [0, 1, 2, 3, 4]),
        ]:
            data=json.loads((self.root/'inputs/cursos'/f'{code}.json').read_text(encoding='utf-8'))
            self.assertEqual([row['consecutivo'] for row in data[section]], expected)
            self.assertNotIn(f'{code}/{section}',warnings)


if __name__ == '__main__':
    unittest.main()
