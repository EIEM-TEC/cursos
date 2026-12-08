"""Historical CSV-to-v1 converter; follow with migrate_course_codes.py for v2."""
import argparse
import csv
from pathlib import Path
import re

from curriculum import TABLES, SHARED, encode_cell, write_json


def migrate(source, destination):
    def rows(folder, name):
        with (source / 'inputs' / folder / (name + '.csv')).open(encoding='utf-8-sig', newline='') as stream:
            return list(csv.DictReader(stream))

    malla = rows('cursos', 'cursos_malla')
    courses = {}
    for row in malla:
        cid = row['id']
        if cid in courses:
            raise ValueError(f'Duplicate course {cid}')
        courses[cid] = {'$schema': '../../schemas/curso.schema.json', 'version': 1, 'id': cid}
        for name, (section, _) in TABLES.items():
            courses[cid][section] = {} if section == 'malla' else []
    orphan_traits = []
    for name, (section, fields) in TABLES.items():
        fields = fields.replace(' tipoActividad plan', '')
        for row in rows('cursos', name):
            if row['id'] not in courses and name == 'cursos_rasgos':
                orphan_traits.append({'id': row['id'], 'codSaber': encode_cell('codSaber', row['codSaber'])})
                continue
            course = courses[row['id']]
            if section == 'contenidos':
                stack = []
                for line in row['contenidos'].splitlines():
                    if not line.strip():
                        continue
                    match = re.fullmatch(r'\s*(&+)\s*(.+)', line)
                    if not match:
                        course[section].append({'texto': line.strip()})
                        stack = []
                    else:
                        depth = len(match[1])
                        if depth > len(stack) + 1:
                            raise ValueError(f'{row["id"]}: subtopic without parent')
                        stack = stack[:depth - 1]
                        unit = {'tema': match[2].strip(), 'subtemas': []}
                        (stack[-1]['subtemas'] if stack else course[section]).append(unit)
                        stack.append(unit)
                def compact(unit):
                    if 'texto' in unit:
                        return unit
                    unit['subtemas'] = [child['tema'] if not child['subtemas'] else compact(child) for child in unit['subtemas']]
                    return unit
                course[section] = [compact(unit) for unit in course[section]]
                continue
            entry = {k: encode_cell(k, row[k]) for k in fields.split() if k != 'id'}
            if section == 'malla':
                course[section] = entry
            else:
                course[section].append(entry)
    catalog = {'$schema': '../schemas/catalogos.schema.json', 'version': 1, 'orden_cursos': list(courses), 'saberes_sin_curso': orphan_traits}
    for name, fields in SHARED.items():
        catalog[name] = [{k: (row[k] if name == 'saberes' and k == 'codSaber' else encode_cell(k, row[k])) for k in fields.split()} for row in rows('saberes' if name in {'saberes', 'rasgos'} else 'cursos', name)]
    outputs = {destination / 'inputs' / 'cursos' / (cid + '.json'): course for cid, course in courses.items()}
    outputs[destination / 'inputs' / 'catalogos.json'] = catalog
    for path in outputs:
        if path.exists():
            raise FileExistsError(path)
    for path, data in outputs.items():
        write_json(path, data)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--source', type=Path, required=True, help='Old CSV repository checkout')
    parser.add_argument('--destination', type=Path, required=True, help='New empty JSON destination')
    args = parser.parse_args()
    migrate(args.source, args.destination)
