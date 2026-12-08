"""Build a small disposable malla view from EE courses and fixed external references."""
import argparse
from pathlib import Path

from curriculum import Curriculum, ROOT, ensure_valid, write_json


def import_malla(root=ROOT, output=None):
    root = Path(root)
    ensure_valid(root)
    src = Curriculum(root)
    rows = src.simple_malla()
    target = Path(output) if output else root / 'outputs/mallas/cursos_malla.json'
    if target.resolve().is_relative_to((root / 'inputs').resolve()):
        raise ValueError('Malla imports are generated outputs; cannot write inside inputs/')
    write_json(target, {'version': 1, 'source_json_sha256': src.used, 'ubicaciones': rows})
    return target


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--output', type=Path)
    args = parser.parse_args()
    print(import_malla(output=args.output))
