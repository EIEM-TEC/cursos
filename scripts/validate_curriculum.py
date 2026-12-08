"""Validate EE programs, fixed external references and curriculum placements."""
import argparse
import json
import re
from pathlib import Path
from jsonschema import Draft202012Validator
from curriculum import Curriculum, ROOT, export_csv, unique_keys


def validate(root=ROOT):
    root = Path(root)
    errors = []
    validators = {}
    for name in ('curso', 'catalogos', 'externos'):
        schema = json.loads((root / 'schemas' / (name + '.schema.json')).read_text(encoding='utf-8'))
        Draft202012Validator.check_schema(schema)
        validators[name] = Draft202012Validator(schema)
    src = Curriculum(root)
    try:
        catalog = src.read('inputs/catalogos.json')
        external_doc = src.read('inputs/referencias_externas.json')
    except (ValueError, OSError) as exc:
        return [str(exc)]
    for name, data in [('catalogos', catalog), ('externos', external_doc)]:
        errors.extend(f'{name}/{e.json_path}: {e.message}' for e in validators[name].iter_errors(data))
    courses = {}
    for path in sorted((root / 'inputs/cursos').glob('*.json')):
        try:
            course = json.loads(path.read_text(encoding='utf-8'), object_pairs_hook=unique_keys)
        except (ValueError, OSError) as exc:
            errors.append(f'{path.name}: {exc}')
            continue
        errors.extend(f'{path.name}/{e.json_path}: {e.message}' for e in validators['curso'].iter_errors(course))
        if course.get('codigo') != path.stem:
            errors.append(f'{path.name}: codigo must match filename')
        courses[path.stem] = course
    if errors:
        return errors
    if set(catalog['orden_cursos']) != set(courses):
        errors.append('orden_cursos must list every EE course file exactly once')
    external = external_doc['cursos']
    external_codes = [c['codigo'] for c in external]
    if len(external_codes) != len(set(external_codes)):
        errors.append('Duplicate external course code')
    known = set(courses) | set(external_codes)
    for alias, code in catalog['alias_anteriores'].items():
        if code not in known:
            errors.append(f'Alias {alias}: unknown course {code}')
    saber_ids = {r['codSaber'] for r in catalog['saberes']}
    for row in catalog['rasgos']:
        for ref in row['codSaber']:
            if ref not in saber_ids:
                errors.append(f'{row["codRasgo"]}: unknown saber {ref}')
    eval_keys = {(r['tipo'], r['tipoEval']) for r in catalog['tipos_evalua']}
    bibliography_keys = set()
    for path in (root / 'inputs/bibliografias').glob('*.bib'):
        bibliography_keys.update(re.findall(r'@\w+\s*\{\s*([^,\s]+)', path.read_text(encoding='utf-8')))
    positions = {}
    for course in [*courses.values(), *external]:
        code = course['codigo']
        own_positions = set()
        for u in course['ubicaciones']:
            key = (u['plan'], u['semestre'], u['fila'])
            if key in own_positions:
                errors.append(f'{code}: duplicate placement {key}')
            own_positions.add(key)
            if key in positions:
                errors.append(f'{code}: placement {key} already occupied by {positions[key]}')
            positions[key] = code
            if (u['plan'] == 'TRC') != (u['area'] not in {'INS','AER','SCF'}):
                errors.append(f'{code}: inconsistent plan and area')
            for field in ('requisitos', 'correquisitos'):
                for ref in u[field]:
                    if ref not in known:
                        errors.append(f'{code}/{field}: unknown course {ref}')
            for row in u['saberes']:
                for ref in row['codSaber']:
                    if ref not in saber_ids:
                        errors.append(f'{code}: unknown saber {ref}')
        for row in course.get('relaciones', []):
            for field, values in row.items():
                for ref in values:
                    if ref not in known:
                        errors.append(f'{code}/{field}: unknown course {ref}')
        for section in ('objetivos', 'metodologia'):
            numbers = [r['consecutivo'] for r in course.get(section, [])]
            if numbers != sorted(numbers):
                errors.append(f'{code}/{section}: consecutivo must be ordered')
        if course.get('estadoPrograma') == 'disponible':
            for row in course['bibliografia']:
                for key in row['bibtex']:
                    if key not in bibliography_keys:
                        errors.append(f'{code}: unknown bibliography key {key}')
            key = (course['detalles'][0]['tipo'], course['evaluacion'][0]['tipoEval'])
            if key not in eval_keys:
                errors.append(f'{code}: undefined evaluation scheme {key}')
    return errors


def audit_warnings(root=ROOT):
    src = Curriculum(root)
    warnings = [f'{r["id"]}: preserved saber assignment without a known course (historical review item)' for r in src.read('inputs/catalogos.json')['saberes_sin_curso']]
    for course in src.courses():
        for section in ('objetivos', 'metodologia'):
            numbers = [r['consecutivo'] for r in course.get(section, [])]
            if len(numbers) != len(set(numbers)):
                warnings.append(f'{course["codigo"]}/{section}: repeated original sequence numbers; array order preserved')
    return warnings


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--export-csv', action='store_true', help='Write derived CSV views under outputs/csv after validation')
    args = parser.parse_args()
    issues = validate()
    if issues:
        raise SystemExit('\n'.join(issues))
    print('EE schemas, external references and placements: OK')
    for warning in audit_warnings():
        print('REVIEW: ' + warning)
    if args.export_csv:
        print(f'CSV exports: {export_csv()}')
