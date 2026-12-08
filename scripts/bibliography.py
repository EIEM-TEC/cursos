"""Render readable Markdown references from the same BibTeX used by PDF builds."""
import codecs
import hashlib
from pathlib import Path
import re

import latexcodec  # Registers the Unicode LaTeX decoder used by Pybtex.
from pybtex.database import parse_file


def plain_text(value):
    """Decode accents, corporate-name braces and common LaTeX text wrappers."""
    value = re.sub(r'\\url\s*\{([^{}]+)\}', r'\1', str(value))
    value = re.sub(r'\\href\s*\{([^{}]+)\}\s*\{([^{}]+)\}', r'\2 (\1)', value)
    value = codecs.decode(value, 'ulatex')
    value = re.sub(r'\\(?:textit|textbf|emph|textrm|texttt|textsc)\s*', '', value)
    value = value.replace('{', '').replace('}', '').replace('–', '-').replace('—', '-')
    return ' '.join(value.split())


def markdown_text(value):
    return re.sub(r'([\\`*_\[\]<>])', r'\\\1', plain_text(value))


def linked_text(value):
    """Preserve notes while making embedded publication URLs clickable."""
    value = plain_text(value)
    def escape(text):
        return re.sub(r'([\\`*_\[\]<>])', r'\\\1', text)
    result, start = [], 0
    for match in re.finditer(r'https?://[^\s]+', value):
        result.append(escape(value[start:match.start()]))
        url = match[0].rstrip('.,;')
        target = url.replace('(', '%28').replace(')', '%29')
        result.append('[' + escape(url) + '](' + target + ')' + match[0][len(url):])
        start = match.end()
    result.append(escape(value[start:]))
    return ''.join(result)


def person_name(person):
    parts = [*person.first_names, *person.middle_names, *person.prelast_names, *person.last_names]
    name = markdown_text(' '.join(parts))
    if person.lineage_names:
        name += ', ' + markdown_text(' '.join(person.lineage_names))
    return name


class Bibliography:
    def __init__(self, root):
        self.root = Path(root)
        self.entries = {}
        self.used = {}
        for path in sorted((self.root / 'inputs/bibliografias').glob('*.bib')):
            self.used[path.relative_to(self.root).as_posix()] = hashlib.sha256(path.read_bytes()).hexdigest()
            for key, entry in parse_file(str(path), bib_format='bibtex').entries.items():
                if key in self.entries:
                    raise ValueError(f'Duplicate BibTeX key: {key}')
                self.entries[key] = entry

    def reference(self, key):
        if key not in self.entries:
            raise ValueError(f'Unknown bibliography key: {key}')
        entry = self.entries[key]
        fields = entry.fields
        if not fields.get('title'):
            raise ValueError(f'Bibliography entry {key} has no title')
        authors = entry.persons.get('author', [])
        editors = entry.persons.get('editor', []) if not authors else []
        names = [person_name(p) for p in authors or editors]
        parts = []
        if names:
            parts.append('; '.join(names) + (' (eds.)' if editors else ''))
        parts.append('*' + markdown_text(fields['title']) + '*')
        if fields.get('edition'):
            edition = markdown_text(fields['edition'])
            parts.append(edition + ('.ª ed' if edition.isdigit() else ' ed'))
        publication = []
        for field in ('journal', 'booktitle', 'series', 'publisher', 'institution', 'organization', 'address', 'location'):
            if fields.get(field):
                text = markdown_text(fields[field])
                if text not in publication:
                    publication.append(text)
        if publication:
            parts.append(', '.join(publication))
        for field, label in [('volume', 'Vol.'), ('number', 'N.º'), ('pages', 'pp.')]:
            if fields.get(field):
                parts.append(label + ' ' + markdown_text(fields[field]))
        if fields.get('year') or fields.get('date'):
            parts.append(markdown_text(fields.get('year') or fields['date']))
        for field in ('howpublished', 'note'):
            if fields.get(field):
                parts.append(linked_text(fields[field]))
        for field, label in [('isbn', 'ISBN'), ('issn', 'ISSN')]:
            if fields.get(field):
                parts.append(label + ': ' + markdown_text(fields[field]))
        for field, label in [('doi', 'DOI'), ('url', 'Enlace')]:
            if fields.get(field):
                url = plain_text(fields[field])
                if field == 'doi' and not url.startswith('http'):
                    url = 'https://doi.org/' + url
                url = url.replace(' ', '%20').replace('(', '%28').replace(')', '%29')
                parts.append(f'[{label}]({url})')
        return '. '.join(part.rstrip('.') for part in parts if part) + '.'

    def markdown(self, keys):
        # Order matches the course's nocite order in the generated PDF.
        return '\n'.join(f'{i}. {self.reference(key)}' for i, key in enumerate(keys, 1))
