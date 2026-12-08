"""Resolve readable faculty teams from profes, including provisional agreements."""
import csv
import hashlib
from io import StringIO
import json
from pathlib import Path
import re
import unicodedata
from urllib.error import HTTPError
from urllib.request import urlopen

PUBLIC = 'https://raw.githubusercontent.com/EIEM-TEC/profes/refs/heads/main/'


def normalized_name(value):
    return ' '.join(unicodedata.normalize('NFKD', value).encode('ascii', 'ignore').decode().casefold().split())


def validate_agreements(data, people):
    issues = []
    if set(data) != {'periodo', 'estado', 'actualizado', 'asignaciones'}:
        issues.append('Assignment file must contain periodo, estado, actualizado and asignaciones only')
    if not re.fullmatch(r'\d{4}-(I|II)', str(data.get('periodo', ''))):
        issues.append('Invalid periodo; use YYYY-I or YYYY-II')
    if data.get('estado') not in {'en_definicion', 'confirmada'}:
        issues.append('Invalid assignment estado')
    if not isinstance(data.get('asignaciones'), dict):
        return issues + ['asignaciones must map EE codes to lists of full names']
    names = {}
    for person in people.values():
        names.setdefault(normalized_name(person['nombre']), []).append(person)
    for code, team in data['asignaciones'].items():
        if not re.fullmatch(r'EE\d{4}', code):
            issues.append(f'{code}: expected official EE course code')
        if not isinstance(team, list) or not team or not all(isinstance(n, str) and n.strip() for n in team):
            issues.append(f'{code}: expected a nonempty list of full names')
            continue
        if len({normalized_name(n) for n in team}) != len(team):
            issues.append(f'{code}: duplicate teacher')
        for name in team:
            if len(names.get(normalized_name(name), [])) != 1:
                issues.append(f'{code}: teacher name is unknown or ambiguous: {name}')
    return issues


class FacultyDirectory:
    def __init__(self, course_root, profes_dir=None):
        self.root = Path(course_root)
        local = Path(profes_dir) if profes_dir else self.root.parent / 'profes'
        if profes_dir and not (local / 'personas.json').exists():
            raise FileNotFoundError(local / 'personas.json')
        self.local = local if (local / 'personas.json').exists() else None
        self.mode = 'local' if self.local else 'published'
        self.used = {}
        self._people = None
        self.agreements = None

    def read(self, name, optional=False):
        if self.local:
            path = self.local / name
            if optional and not path.exists():
                return None
            raw = path.read_bytes()
        else:
            try:
                raw = urlopen(PUBLIC + name, timeout=30).read()
            except HTTPError as exc:
                if optional and exc.code == 404:
                    return None
                raise
        self.used['profes/' + name] = hashlib.sha256(raw).hexdigest()
        return raw

    def load(self):
        if self._people is not None:
            return
        if self.local:
            index = json.loads(self.read('personas.json'))
            people = []
            for code in index['personas']:
                person = json.loads(self.read(f'personas/{code}.json'))
                people.append({'codigo': code, 'nombre': person['datos']['nombre'], 'titulo': person['datos']['titulo']})
        else:
            # The public derived directory excludes all private CV/contact fields.
            people = json.loads(self.read('outputs/directorio_docente.json'))['personas']
        registry = {r['codigo']: {k: r.get(k, '') for k in ('codigo', 'nombre', 'titulo')} for r in people}
        raw = self.read('asignaciones_docentes.json', optional=True)
        agreements = None
        if raw is not None:
            agreements = json.loads(raw)
            issues = validate_agreements(agreements, registry)
            if issues:
                raise ValueError('\n'.join(issues))
        self._people, self.agreements = registry, agreements

    def team(self, course, reference_codes):
        self.load()
        if self.agreements and course in self.agreements['asignaciones']:
            by_name = {normalized_name(r['nombre']): r for r in self._people.values()}
            people = [by_name[normalized_name(name)] for name in self.agreements['asignaciones'][course]]
            return {'estado': self.agreements['estado'], 'periodo': self.agreements['periodo'], 'personas': people}
        people = []
        for code in reference_codes:
            if code in {'PDPI', 'PPC0'}:
                people.append({'codigo': code, 'nombre': 'Por definir' if code == 'PDPI' else 'Por contratar', 'titulo': ''})
            elif code in self._people:
                people.append(self._people[code])
            else:
                raise ValueError(f'{course}: unknown teacher reference {code}')
        return {'estado': 'referencia', 'periodo': None, 'personas': people}


def display_name(person):
    title = person.get('titulo', '').strip()
    if title == 'Ph.D.':
        return person['nombre'] + ', Ph.D.'
    return (title + ' ' if title else '') + person['nombre']


def team_description(team):
    if team['estado'] == 'referencia':
        return 'Docentes de referencia. La asignación del período está pendiente de confirmación.'
    year, term = team['periodo'].split('-')
    label = 'Equipo docente en definición' if team['estado'] == 'en_definicion' else 'Equipo docente confirmado'
    return f'{label} para el {term} semestre de {year}.'
