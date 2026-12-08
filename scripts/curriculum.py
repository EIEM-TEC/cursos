"""Authoritative JSON curriculum and derived tabular views (never input CSVs)."""
import csv
from io import StringIO
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
_validated_roots = set()


def ensure_valid(root=ROOT):
    root = Path(root).resolve()
    if root not in _validated_roots:
        from validate_curriculum import validate
        issues = validate(root)
        if issues:
            raise ValueError('\n'.join(issues))
        _validated_roots.add(root)


def unique_keys(pairs):
    result = {}
    for key, value in pairs:
        if key in result:
            raise ValueError(f'Duplicate JSON key: {key}')
        result[key] = value
    return result
# Legacy table names are projections for existing generators and CSV exports.
TABLES = {
    'cursos_malla': ('malla', 'id propio codigo nombre area semestre fila horasTeoria horasPractica creditos requisitos correquisitos esrequisito tipoActividad plan'),
    'cursos_detalles': ('detalles', 'id tipo electivo asistencia suficiencia reconocimiento aprobacion'),
    'cursos_programas': ('programas', 'id programa semestre'),
    'cursos_obj': ('objetivos', 'id consecutivo objetivo'),
    'cursos_conten': ('contenidos', 'id contenidos'),
    'cursos_metodo': ('metodologia', 'id consecutivo metodologia'),
    'cursos_evalua': ('evaluacion', 'id tipoEval'),
    'cursos_bibtex': ('bibliografia', 'id bibtex'),
    'cursos_profes': ('docentes', 'id profesores'),
    'cursos_rasgos': ('saberes', 'id codSaber'),
    'cursos_cursos': ('relaciones', 'id antes despues'),
    'cursos_equiv': ('equivalencias', 'id codigo nombre'),
    'cursos_atributo': ('atributos', 'id atributo nivel'),
}
SHARED = {
    'descri_metodo': 'tipo descripcion',
    'descri_evalua': 'evaluacion descripcion',
    'tipos_evalua': 'tipo tipoEval consecutivo evaluacion cantidad porcentaje',
    'saberes': 'nombre codArea codSaber porcTRC porcINS porcAER porcSCF',
    'rasgos': 'codSaber codRasgo rasgo',
}
LIST_FIELDS = {'requisitos', 'correquisitos', 'esrequisito', 'antes', 'despues', 'bibtex', 'profesores', 'codSaber', 'aprobacion'}
INT_FIELDS = {'propio', 'semestre', 'fila', 'horasTeoria', 'horasPractica', 'creditos', 'tipo', 'electivo', 'asistencia', 'suficiencia', 'reconocimiento', 'consecutivo', 'tipoEval', 'cantidad', 'porcentaje'}
NUMBER_FIELDS = {'porcTRC', 'porcINS', 'porcAER', 'porcSCF'}


def encode_cell(key, value):
    if key in LIST_FIELDS:
        return value.split(';') if value else []
    if key in INT_FIELDS:
        return int(value)
    if key in NUMBER_FIELDS:
        return float(value)
    return value


def decode_cell(value):
    if isinstance(value, list):
        return ';'.join(value)
    return str(value)


def content_text(units):
    lines = []
    def topic(unit, depth):
        if isinstance(unit, str):
            lines.append('&' * depth + ' ' + unit)
        else:
            lines.append('&' * depth + ' ' + unit['tema'])
            for child in unit['subtemas']:
                topic(child, depth + 1)
    for unit in units:
        if 'texto' in unit:
            lines.append(unit['texto'])
        else:
            topic(unit, 1)
    return '\n' + '\n'.join(lines) + '\n'


def write_json(path, data):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(data, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')


class Curriculum:
    def __init__(self, root=ROOT):
        self.root = Path(root)
        self.used = {}
        self._cache = {}

    def read(self, relative):
        path = self.root / relative
        # Track actual source bytes for export provenance, including cached reads.
        import hashlib
        if relative not in self._cache:
            raw = path.read_bytes()
            self._cache[relative] = json.loads(raw, object_pairs_hook=unique_keys)
            self.used[relative] = hashlib.sha256(raw).hexdigest()
        return self._cache[relative]

    def courses(self):
        catalog = self.read('inputs/catalogos.json')
        return [self.read(f'inputs/cursos/{cid}.json') for cid in catalog['orden_cursos']]

    def external_courses(self):
        return self.read('inputs/referencias_externas.json')['cursos']

    def resolve(self, code):
        """Old IDs are accepted only as compatibility aliases; outputs use EE codes."""
        return self.read('inputs/catalogos.json')['alias_anteriores'].get(code, code)

    @staticmethod
    def placement_id(code, placement):
        return f'{code}-{placement["plan"]}-{placement["semestre"]}-{placement["fila"]}'

    def malla_rows(self, placements=False):
        """Import the small malla view from EE definitions and fixed external references."""
        all_courses = self.courses() + self.external_courses()
        by_code = {c['codigo']: c for c in all_courses}
        def node(code, plan):
            options = by_code[code]['ubicaciones']
            p = next((u for u in options if u['plan'] == plan), next((u for u in options if u['plan'] == 'TRC'), options[0]))
            return self.placement_id(code, p)
        result = []
        for course in all_courses:
            for u in (course['ubicaciones'] if placements else course['ubicaciones'][:1]):
                reverse = []
                for other in all_courses:
                    for target in other['ubicaciones']:
                        if course['codigo'] not in target['requisitos'] + target['correquisitos']:
                            continue
                        if placements:
                            if node(course['codigo'], target['plan']) == self.placement_id(course['codigo'], u):
                                reverse.append(self.placement_id(other['codigo'], target))
                        else:
                            reverse.append(other['codigo'])
                result.append({
                    'id': self.placement_id(course['codigo'], u) if placements else course['codigo'],
                    'propio': '1' if course.get('estadoPrograma') == 'disponible' else '0',
                    'codigo': course['codigo'], 'nombre': course['nombre'], 'creditos': str(course['creditos']),
                    'area': u['area'], 'plan': u['plan'], 'semestre': str(u['semestre']), 'fila': str(u['fila']),
                    'horasTeoria': '' if u['horasTeoria'] is None else str(u['horasTeoria']),
                    'horasPractica': '' if u['horasPractica'] is None else str(u['horasPractica']),
                    'requisitos': ';'.join(node(code, u['plan']) if placements else code for code in u['requisitos']),
                    'correquisitos': ';'.join(node(code, u['plan']) if placements else code for code in u['correquisitos']),
                    'esrequisito': ';'.join(dict.fromkeys(reverse)),
                    'tipoActividad': course.get('tipoActividad', 'externo')})
        return result

    def rows(self, name, placements=False):
        name = Path(name).stem
        if name in SHARED:
            values = self.read('inputs/catalogos.json')[name]
            return [{k: decode_cell(v) for k, v in row.items()} for row in values]
        section, _ = TABLES[name]
        if section == 'malla':
            return self.malla_rows(placements)
        result = []
        for course in self.courses() + self.external_courses():
            if section == 'programas':
                labels = self.read('inputs/catalogos.json')['planes']
                entries = [{'programa': 'Ingeniería Electromecánica (tronco común)' if u['plan'] == 'TRC' else 'Ingeniería Electromecánica con énfasis en ' + labels[u['plan']], 'semestre': u['semestre']} for u in course['ubicaciones']] if course.get('estadoPrograma') == 'disponible' else []
            elif section == 'saberes':
                if placements:
                    for u in course['ubicaciones']:
                        for row in u['saberes']:
                            result.append({'id': self.placement_id(course['codigo'], u), 'codSaber': decode_cell(row['codSaber'])})
                    continue
                values = list(dict.fromkeys(v for u in course['ubicaciones'] for row in u['saberes'] for v in row['codSaber']))
                entries = [{'codSaber': values}] if values else []
            elif section == 'contenidos':
                entries = [{'contenidos': content_text(course[section])}] if course.get(section) else []
            else:
                entries = course.get(section, [])
            for row in entries:
                result.append({'id': course['codigo'], **{k: decode_cell(v) for k, v in row.items()}})
        if section == 'saberes':
            result.extend({'id': r['id'], 'codSaber': decode_cell(r['codSaber'])} for r in self.read('inputs/catalogos.json')['saberes_sin_curso'])
        return result

    def simple_malla(self):
        """One machine-readable row per placement, without any syllabus text."""
        nodes = self.malla_rows(placements=True)
        codes = {r['id']: r['codigo'] for r in nodes}
        saberes = {r['id']: r['codSaber'].split(';') for r in self.rows('cursos_rasgos', placements=True)}
        rows = []
        for node in nodes:
            row = {k: node[k] for k in ('codigo', 'nombre', 'plan', 'area', 'tipoActividad')}
            row['ubicacion'] = node['id']
            for field in ('semestre', 'fila', 'creditos'):
                row[field] = int(node[field])
            for field in ('horasTeoria', 'horasPractica'):
                row[field] = int(node[field]) if node[field] else None
            for field in ('requisitos', 'correquisitos'):
                row[field] = [codes[v] for v in node[field].split(';') if v]
            row['saberes'] = saberes.get(node['id'], [])
            rows.append(row)
        return rows

    def dataframe(self, name, **kwargs):
        """Preserve pandas' previous dtype/empty-cell behavior without reading CSV."""
        import pandas as pd
        name = Path(name).stem
        columns = (TABLES[name][1] if name in TABLES else SHARED[name]).split()
        stream = StringIO()
        writer = csv.DictWriter(stream, fieldnames=columns)
        writer.writeheader()
        writer.writerows(self.rows(name, placements=kwargs.pop('placements', False)))
        stream.seek(0)
        return pd.read_csv(stream, **kwargs)


def read_table(name, **kwargs):
    ensure_valid()
    return Curriculum().dataframe(name, **kwargs)


def export_csv(root=ROOT, output=None):
    ensure_valid(root)
    src = Curriculum(root)
    output = Path(output) if output else Path(root) / 'outputs' / 'csv'
    # Do not allow generated CSVs to become source files again.
    if output.resolve().is_relative_to((Path(root) / 'inputs').resolve()):
        raise ValueError('CSV exports must be outside inputs/')
    output.mkdir(parents=True, exist_ok=True)
    rows = src.simple_malla()
    equivalents = [{'codigo_curso': c['codigo'], 'codigo_equivalente': r['codigo'], 'nombre_equivalente': r['nombre']}
                   for c in src.courses() + src.external_courses() for r in c['equivalencias']]
    exports = {'malla.csv': (list(rows[0]), rows),
               'equivalencias.csv': (['codigo_curso', 'codigo_equivalente', 'nombre_equivalente'], equivalents)}
    for filename, (columns, records) in exports.items():
        path = output / filename
        with path.open('w', encoding='utf-8', newline='') as stream:
            writer = csv.DictWriter(stream, fieldnames=columns)
            writer.writeheader()
            writer.writerows({k: ';'.join(v) if isinstance(v, list) else v for k, v in row.items()} for row in records)
    # Retire only the exact old generated exports, never unrelated CSV files.
    for name in [*TABLES, *SHARED]:
        folder = 'saberes' if name in {'saberes', 'rasgos'} else 'cursos'
        path = output / folder / (name + '.csv')
        if path.resolve().is_relative_to(output.resolve()) and path.exists():
            path.unlink()
    for folder in ('cursos', 'saberes'):
        path = output / folder
        if path.exists() and not any(path.iterdir()):
            path.rmdir()
    return output
