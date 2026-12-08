"""Consolidate v1 placement files into EE course definitions (version 2)."""
import argparse
from collections import defaultdict
import copy
import json
from pathlib import Path

from curriculum import write_json

COMMON = {'ADD', 'AUT', 'CIB', 'CYD', 'FPH', 'IEE', 'IMM'}


def consolidate(source, destination, official=None):
    source, destination = Path(source), Path(destination)
    old_catalog = json.loads((source / 'inputs/catalogos.json').read_text(encoding='utf-8'))
    old = [json.loads((source / f'inputs/cursos/{cid}.json').read_text(encoding='utf-8')) for cid in old_catalog['orden_cursos']]
    aliases = {c['id']: c['malla']['codigo'] for c in old}
    grouped = defaultdict(list)
    for c in old:
        grouped[c['malla']['codigo']].append(c)
    public = {(plan, r['codigo']): r for plan, entry in (official or {}).items() for r in entry['rows']}
    def refs(values):
        return list(dict.fromkeys(aliases[v] for v in values))
    courses, external = {}, []
    for code, group in grouped.items():
        full = [c for c in group if c['objetivos']]
        if len(full) > 1:
            raise ValueError(f'{code}: multiple full programs require review')
        primary = full[0] if full else group[0]
        m = primary['malla']
        record = {'codigo': code, 'nombre': m['nombre'], 'creditos': m['creditos'], 'ubicaciones': []}
        for c in [primary, *[r for r in group if r is not primary]]:
            cm = c['malla']
            if cm['creditos'] != m['creditos'] or cm['nombre'] != m['nombre']:
                raise ValueError(f'{code}: conflicting shared course metadata')
            plan = 'TRC' if cm['area'] in COMMON else cm['area']
            placement = {'plan': plan, 'area': cm['area'], 'semestre': cm['semestre'], 'fila': cm['fila'],
                         'modalidad': 'opcion_electiva' if 11 <= cm['semestre'] <= 14 else 'obligatorio',
                         'horasTeoria': cm['horasTeoria'], 'horasPractica': cm['horasPractica'],
                         'requisitos': refs(cm['requisitos']), 'correquisitos': refs(cm['correquisitos']),
                         'saberes': copy.deepcopy(c['saberes'])}
            official_rows = [public[(p, code)] for p in ('INS', 'AER', 'SCF') if (p, code) in public] if plan == 'TRC' else [public[(plan, code)]] if (plan, code) in public else []
            if placement['modalidad'] == 'obligatorio' and official_rows:
                values = {(r['semestre'], int(r['circles'][0]), tuple(r['requisitos']), tuple(r['correquisitos'])) for r in official_rows}
                if len(values) != 1:
                    raise ValueError(f'{code}: common placement differs between official plans')
                row = official_rows[0]
                if int(row['circles'][0]) != record['creditos']:
                    raise ValueError(f'{code}: public credits differ; explicit review required')
                placement.update(semestre=row['semestre'], requisitos=row['requisitos'], correquisitos=row['correquisitos'])
            record['ubicaciones'].append(placement)
        if code.startswith('EE'):
            record = {'$schema': '../../schemas/curso.schema.json', 'version': 2, **record,
                      'tipoActividad': 'curso' if full else 'espacio_electivo' if code in {'EE1103', 'EE1104'} else 'trabajo_final_graduacion',
                      'estadoPrograma': 'disponible' if full else 'no_aplica' if code in {'EE1103', 'EE1104'} else 'pendiente'}
            if full:
                for section in ('detalles', 'objetivos', 'contenidos', 'metodologia', 'evaluacion', 'bibliografia', 'docentes', 'atributos'):
                    record[section] = copy.deepcopy(primary[section])
                record['relaciones'] = [{k: refs(v) for k, v in r.items()} for r in primary['relaciones']]
            record['equivalencias'] = list({json.dumps(r, sort_keys=True): r for c in group for r in c['equivalencias']}.values())
            courses[code] = record
        else:
            record['equivalencias'] = copy.deepcopy(primary['equivalencias'])
            external.append(record)
    # Official TFG activities have separate identities, not a shared LEM placement.
    if official:
        for plan, code in [('INS', 'EE1501'), ('AER', 'EE1502'), ('SCF', 'EE1503')]:
            row = public[(plan, code)]
            template = courses['EE1501']
            record = copy.deepcopy(template)
            record.update(codigo=code, nombre=row['nombre'][0].upper() + row['nombre'][1:], creditos=int(row['circles'][0]))
            occupied = [u['fila'] for c in courses.values() for u in c['ubicaciones'] if u['plan'] == plan and u['semestre'] == row['semestre']]
            free_row = next(i for i in range(1, max(occupied, default=0) + 2) if i not in occupied)
            record['ubicaciones'] = [{'plan': plan, 'area': plan, 'semestre': row['semestre'], 'fila': free_row,
                                     'modalidad': 'obligatorio', 'horasTeoria': 0, 'horasPractica': 21,
                                     'requisitos': row['requisitos'], 'correquisitos': row['correquisitos'], 'saberes': []}]
            record['equivalencias'] = []
            courses[code] = record
        # Missing external reference; public hours do not specify contact-hour split.
        row = public[('INS', 'FH1000')]
        external.append({'codigo': 'FH1000', 'nombre': 'Centros de formación humanística', 'creditos': int(row['circles'][0]),
                         'equivalencias': [], 'ubicaciones': [{'plan': 'TRC', 'area': 'FPH', 'semestre': row['semestre'], 'fila': 6,
                         'modalidad': 'obligatorio', 'horasTeoria': None, 'horasPractica': None,
                         'requisitos': row['requisitos'], 'correquisitos': row['correquisitos'], 'saberes': []}]})
    catalog = {k: copy.deepcopy(v) for k, v in old_catalog.items() if k not in {'orden_cursos', 'version'}}
    catalog.update(version=2, orden_cursos=sorted(courses), alias_anteriores=aliases)
    catalog['planes'] = {'TRC': 'Tronco común', 'INS': 'Instalaciones Electromecánicas', 'AER': 'Aeronáutica', 'SCF': 'Sistemas Ciberfísicos'}
    catalog['fuentes_publicas'] = {p: {'url': e['url'], 'sha256': e['sha256'], 'consultado': '2026-12-06'} for p, e in (official or {}).items()}
    outputs = {destination / f'inputs/cursos/{code}.json': course for code, course in courses.items()}
    outputs[destination / 'inputs/catalogos.json'] = catalog
    outputs[destination / 'inputs/referencias_externas.json'] = {'$schema': '../schemas/externos.schema.json', 'version': 2, 'cursos': external}
    for path in outputs:
        if path.exists():
            raise FileExistsError(path)
    for path, data in outputs.items():
        write_json(path, data)
    return courses, external


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--source', type=Path, required=True)
    parser.add_argument('--destination', type=Path, required=True)
    parser.add_argument('--official', type=Path, required=True, help='Verified public TEC plan snapshot')
    args = parser.parse_args()
    consolidate(args.source, args.destination, json.loads(args.official.read_text(encoding='utf-8')))
