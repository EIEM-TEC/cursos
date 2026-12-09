"""Export course-program Markdown from authoritative JSON; preserve local Part II."""
import argparse
from datetime import date
import hashlib
import json
from pathlib import Path
import re
import subprocess
from curriculum import Curriculum, ensure_valid
from faculty import FacultyDirectory, display_name, team_description

ROOT = Path(__file__).resolve().parents[1]
MARKER = "<!-- PART_II: editable semester section -->\n"


def digest(data):
    return hashlib.sha256(data).hexdigest()


class Source:
    def __init__(self, root, profes_dir=None, faculty_directory=None):
        self.root = root
        self.curriculum = Curriculum(root)
        self.used = self.curriculum.used
        self.bib_used = {}
        self._bibliography = None
        self.faculty = faculty_directory or FacultyDirectory(root, profes_dir)

    def rows(self, name):
        return self.curriculum.rows(name)

    def selected(self, name, course):
        course = self.curriculum.resolve(course)
        return [r for r in self.rows(name) if r["id"] == course]

    def one(self, name, course):
        rows = self.selected(name, course)
        if len(rows) != 1:
            raise ValueError(f"{course}: expected one row in {name}, found {len(rows)}")
        return rows[0]

    def references(self, keys):
        from bibliography import Bibliography
        if self._bibliography is None:
            self._bibliography = Bibliography(self.root)
            self.bib_used = self._bibliography.used
        return self._bibliography.markdown(keys)


def flat(text):
    return " ".join(text.split()).replace("|", "\\|")


def ids(text):
    return [v.strip() for v in text.split(";") if v.strip()]


def lower(text):
    return text[0].lower() + text[1:]


def joined(values):
    return "; ".join(values[:-1]) + "; y " + values[-1] if len(values) > 1 else values[0]


def export_i(src, course):
    course = src.curriculum.resolve(course)
    courses = {r["id"]: r for r in src.rows("cursos_malla")}
    c = courses[course]
    d = src.one("cursos_detalles", course)
    relations = src.one("cursos_cursos", course)
    objectives = sorted(src.selected("cursos_obj", course), key=lambda r: int(r["consecutivo"]))
    if not objectives:
        raise ValueError(f"{course}: missing general objective")
    def refs(value, with_code=True):
        return "; ".join((courses[v]["codigo"][:2] + "-" + courses[v]["codigo"][2:] + " " if with_code else "") + courses[v]["nombre"] for v in ids(value)) or "Ninguno"
    def names(value):
        values = [courses[v]["nombre"] for v in ids(value)]
        if len(values) <= 1:
            return "".join(values)
        conjunction = "e" if values[-1].lower().startswith("i") else "y"
        return ", ".join(values[:-1]) + f", {conjunction} " + values[-1]
    placements = []
    suffixes = {1: "er", 2: "do", 3: "er", 4: "to", 5: "to", 6: "to", 7: "mo", 8: "vo", 9: "no", 10: "mo"}
    for p in src.selected("cursos_programas", course):
        n = int(p["semestre"])
        placements.append(f"Curso de {n}{suffixes.get(n, '')} semestre en {p['programa']}" if n <= 10 else f"Curso electivo en {p['programa']}")
    if not placements:
        raise ValueError(f"{course}: missing program placement")
    approval = d["aprobacion"].split(";")
    if len(approval) != 4:
        raise ValueError(f"{course}: invalid approval field")
    hours = int(c["horasTeoria"]) + int(c["horasPractica"])
    yes = {"0": "No", "1": "Sí"}
    data = [
        ("Nombre del curso:", c["nombre"]), ("Código:", c["codigo"][:2] + "-" + c["codigo"][2:]),
        ("Tipo de curso:", {"0": "Teórico", "1": "Práctico", "2": "Teórico - Práctico"}[d["tipo"]]),
        ("Obligatorio o electivo:", {"0": "Obligatorio", "1": "Electivo"}[d["electivo"]]),
        ("Nº de créditos:", c["creditos"]), ("Nº horas de clase por semana:", str(hours)),
        ("Nº horas extraclase por semana:", str(int(c["creditos"]) * 3 - hours)),
        ("Ubicación en el plan de estudios:", "; ".join(placements)),
        ("Requisitos:", refs(c["requisitos"])), ("Correquisitos:", refs(c["correquisitos"])),
        ("El curso es requisito de:", refs(c["esrequisito"])),
        ("Asistencia:", {"0": "Libre", "1": "Obligatoria"}[d["asistencia"]]),
        ("Suficiencia:", yes[d["suficiencia"]]), ("Posibilidad de reconocimiento:", yes[d["reconocimiento"]]),
        ("Aprobación y actualización del programa:", "/".join(approval[:3]) + " en sesión de Consejo de Escuela " + approval[3]),
    ]
    out = [f"# {c['codigo']} — {c['nombre']}", "## I parte: Aspectos relativos al plan de estudios", "### 1. Datos generales",
           "| Dato | Información |\n| --- | --- |\n" + "\n".join(f"| {k} | {flat(v)} |" for k, v in data), "### 2. Descripción general"]
    if int(c["semestre"]) <= 10:
        know = set(ids(src.one("cursos_rasgos", course)["codSaber"]))
        traits = list(dict.fromkeys(r["rasgo"] for r in src.rows("rasgos") if know.intersection(ids(r["codSaber"]))))
        if not traits:
            raise ValueError(f"{course}: no matching traits")
        out.append(f"El curso de {c['nombre']} aporta en el desarrollo " + ("de los siguientes rasgos del plan de estudios: " if len(traits) > 1 else "del siguiente rasgo del plan de estudios: ") + joined([lower(t) for t in traits]) + ".")
    else:
        out.append(f"El curso de {c['nombre']} es del tipo electivo y por esta razón no se incluye en los rasgos del plan de estudios.")
    specifics = [r["objetivo"] for r in objectives[1:]]
    if not specifics:
        raise ValueError(f"{course}: missing specific objectives")
    out.append("Los aprendizajes que los estudiantes desarrollarán en el curso son: " + joined([lower(t) for t in specifics]) + ".")
    if c["codigo"] != "EE0108" and ids(relations["antes"]):
        out.append("Para desempeñarse adecuadamente en este curso, los estudiantes deben poner en práctica lo aprendido en los cursos de: " + names(relations["antes"]) + ".")
    if int(c["semestre"]) < 10 and ids(relations["despues"]):
        out.append("Una vez aprobado este curso, los estudiantes podrán emplear algunos de los aprendizajes adquiridos en los cursos de: " + names(relations["despues"]) + ".")
    out += ["### 3. Objetivos", "Al final del curso la persona estudiante será capaz de:", "#### Objetivo general", objectives[0]["objetivo"].rstrip(".") + ".", "#### Objetivos específicos", "\n".join("- " + t.rstrip(".") + "." for t in specifics), "### 4. Contenidos"]
    out.append("En el curso se desarrollaran los siguientes laboratorios:" if d["tipo"] == "1" and c["codigo"] not in ["EE9001", "EE1102"] else "En el curso se desarrollaran los siguientes temas:")
    counts = [0] * 8
    for line in src.one("cursos_conten", course)["contenidos"].splitlines():
        if not line.strip():
            continue
        match = re.fullmatch(r"\s*(&+)\s*(.+)", line)
        if not match:
            out.append(flat(line))
            continue
        depth = len(match[1])
        if depth > len(counts):
            raise ValueError("Content nesting is too deep")
        counts[depth - 1] += 1
        counts[depth:] = [0] * (len(counts) - depth)
        number = ".".join(str(v) for v in counts[:depth]) + "."
        out.append(("#### " if depth == 1 else "  " * (depth - 2) + "- ") + number + " " + flat(match[2]))
    return re.sub(r"(?m)^(- .+)\n\n(?=- )", r"\1\n", "\n\n".join(out)) + "\n\n"


def export_ii(src, course):
    course = src.curriculum.resolve(course)
    d = src.one("cursos_detalles", course)
    intro = next(r["descripcion"] for r in src.rows("descri_metodo") if r["tipo"] == d["tipo"])
    methods = src.selected("cursos_metodo", course)
    if not methods:
        raise ValueError(f"{course}: missing methodology")
    out = ["## II parte: Aspectos operativos", "### 5. Metodología", intro,
           "Las personas estudiantes podrán desarrollar actividades en las que:",
           "\n".join("- " + flat(r["metodologia"]) for r in methods),
           "Este enfoque metodológico permitirá a la persona estudiante " + lower(sorted(src.selected("cursos_obj", course), key=lambda r: int(r["consecutivo"]))[0]["objetivo"]) + ".",
           "Si un estudiante requiere apoyos educativos, podrá solicitarlos a través del Departamento de Orientación y Psicología.", "### 6. Evaluación"]
    kind = src.one("cursos_evalua", course)["tipoEval"]
    evaluation = sorted([r for r in src.rows("tipos_evalua") if r["tipo"] == d["tipo"] and r["tipoEval"] == kind], key=lambda r: int(r["consecutivo"]))
    descriptions = {r["evaluacion"]: r["descripcion"] for r in src.rows("descri_evalua")}
    if not evaluation or sum(float(r["porcentaje"]) for r in evaluation) != 100:
        raise ValueError(f"{course}: evaluation does not total 100%")
    out += ["La evaluación se distribuye en los siguientes rubros:", "\n".join(f"- **{r['evaluacion']}:** {flat(descriptions[r['evaluacion']])}" for r in evaluation),
            "| Rubro | Cantidad | Porcentaje |\n| --- | ---: | ---: |\n" + "\n".join(f"| {r['evaluacion']} | {r['cantidad']} | {r['porcentaje']} % |" for r in evaluation) + "\n| **Total** | | **100 %** |"]
    theoretical = d["tipo"] == "0"
    out.append("De conformidad con el artículo 78 del Reglamento del Régimen Enseñanza-Aprendizaje del Instituto Tecnológico de Costa Rica y sus Reformas, en este curso la persona estudiante " + ("tiene derecho a presentar un examen de reposición si su nota luego de redondeo es 60 o 65." if theoretical else "no tiene derecho a presentar un examen de reposición."))
    keys = ids(src.one("cursos_bibtex", course)["bibtex"])
    out += ["### 7. Bibliografía", src.references(keys), export_faculty(src, course).rstrip()]
    return "\n\n".join(out) + "\n"


def export_faculty(src, course):
    """Only the operational teaching team, without profile/contact details."""
    out = ["### 8. Persona docente"]
    reference_codes = ids(src.one("cursos_profes", course)["profesores"])
    team = src.faculty.team(course, reference_codes)
    out.append(team_description(team))
    out.append("\n".join('- ' + display_name(person) for person in team['personas']) or 'Por definir.')
    return "\n\n".join(out) + "\n"


def refresh_faculty(part_ii, faculty):
    """Replace section 8 only; retain every byte outside that section."""
    headings = list(re.finditer(r"(?m)^### 8\. Persona docente\s*$", part_ii))
    if len(headings) != 1:
        raise ValueError("Local Part II must have exactly one '### 8. Persona docente' heading")
    start = headings[0].start()
    following = re.search(r"(?m)^### \d+\. ", part_ii[headings[0].end():])
    end = headings[0].end() + following.start() if following else len(part_ii)
    separator = "\n\n" if part_ii[end:] else "\n"
    return part_ii[:start] + faculty.rstrip() + separator + part_ii[end:]


def source_metadata(src, course):
    try:
        revision = subprocess.check_output(["git", "-C", str(src.root), "rev-parse", "HEAD"], text=True, stderr=subprocess.DEVNULL).strip()
    except subprocess.CalledProcessError:
        revision = None
    return {"course_id": course, "source_repository": "https://github.com/EIEM-TEC/cursos", "source_revision": revision,
            "source_json_sha256": dict(src.used), "source_bibtex_sha256": dict(src.bib_used),
            "source_faculty_sha256": dict(src.faculty.used), "faculty_source_mode": src.faculty.mode,
            "generator": "scripts/export_program_md.py", "generator_sha256": digest(Path(__file__).read_bytes()),
            "bibliography_renderer_sha256": digest((Path(__file__).parent / "bibliography.py").read_bytes()),
            "faculty_renderer_sha256": digest((Path(__file__).parent / "faculty.py").read_bytes())}


def central_program(src, course, part_i, part_ii, meta, part="both"):
    row = src.one("cursos_malla", course)
    suffix = "" if part == "both" else f".part-{part}"
    filename = f"{row['codigo']}-{row['nombre']}{suffix}.md"
    provenance = {k: v for k, v in meta.items() if k not in {"source_json_sha256", "source_bibtex_sha256", "source_faculty_sha256"}}
    inputs = {**meta["source_json_sha256"], **meta["source_bibtex_sha256"], **meta["source_faculty_sha256"]}
    provenance["source_fingerprint_sha256"] = digest(json.dumps(inputs, sort_keys=True).encode())
    content = (part_i or "") + (part_ii or "")
    content += "\n<!-- Generated from authoritative JSON and BibTeX: " + json.dumps(provenance, ensure_ascii=False, sort_keys=True) + " -->\n"
    return filename, content


def write_program_md(course, root=ROOT, output_dir=None, faculty_directory=None):
    """Shared API used by the PDF generator; no second source or network fetch."""
    src = Source(Path(root), faculty_directory=faculty_directory)
    ensure_valid(root)
    course = src.curriculum.resolve(course)
    part_i, part_ii = export_i(src, course), export_ii(src, course)
    filename, content = central_program(src, course, part_i, part_ii, source_metadata(src, course))
    target = Path(output_dir) if output_dir else Path(root) / "outputs/programas"
    target.mkdir(parents=True, exist_ok=True)
    path = target / filename
    path.write_text(content, encoding="utf-8")
    return path


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("courses", nargs="*")
    parser.add_argument("--all", action="store_true", help="Export all complete EE course programs")
    parser.add_argument("--part", choices=["I", "II", "both"], help="Default: both for central exports, I for --course-dir")
    parser.add_argument("--output-dir", type=Path, default=ROOT / "outputs/programas")
    parser.add_argument("--profes-dir", type=Path, help="Faculty checkout; defaults to sibling profes, then published data")
    parser.add_argument("--course-dir", type=Path, help="Refresh one course checkout; preserve local Part II")
    parser.add_argument("--reset-part-ii", action="store_true", help="Explicitly replace local Part II from central JSON")
    parser.add_argument("--refresh-faculty", action="store_true", help="Refresh only section 8 from current faculty agreements; preserve other local operational sections")
    parser.add_argument("--check", action="store_true", help="Check without writing")
    args = parser.parse_args()
    args.part = args.part or ("I" if args.course_dir else "both")
    ensure_valid(ROOT)
    src = Source(ROOT, profes_dir=args.profes_dir)
    ids_to_export = list(dict.fromkeys(src.curriculum.resolve(code) for code in args.courses))
    if args.all:
        if ids_to_export:
            parser.error("Use course IDs or --all, not both")
        ids_to_export = [r["id"] for r in src.rows("cursos_malla") if r["propio"] == "1"]
    if not ids_to_export or (args.course_dir and len(ids_to_export) != 1):
        parser.error("Select course IDs; --course-dir requires exactly one")
    if args.reset_part_ii and (not args.course_dir or args.part == "I"):
        parser.error("--reset-part-ii requires --course-dir and --part II or both")
    if args.refresh_faculty and (not args.course_dir or args.reset_part_ii or args.part == "I"):
        parser.error("--refresh-faculty requires --course-dir and --part II or both, without --reset-part-ii")
    pending = []
    for course in ids_to_export:
        part_i = export_i(src, course) if args.part != "II" else None
        part_ii = export_ii(src, course) if args.part != "I" and not args.refresh_faculty else None
        faculty = export_faculty(src, course) if args.refresh_faculty else None
        meta = source_metadata(src, course)
        if args.course_dir:
            target = args.course_dir / "program"
            path = target / "program.md"
            baseline_path = target / "baseline.json"
            old_meta = json.loads(baseline_path.read_text(encoding="utf-8")) if baseline_path.exists() else {}
            existing = path.read_text(encoding="utf-8") if path.exists() else None
            if existing is not None:
                if existing.count(MARKER) != 1:
                    raise ValueError("Local program has missing or duplicate Part II boundary")
                old_i, old_ii = existing.split(MARKER)
                expected = old_meta.get("protected_markdown_sha256", old_meta.get("protected_prefix_sha256"))
                if not expected or digest(old_i.encode()) != expected:
                    raise ValueError("Local Part I does not match its baseline; resolve edits before refresh")
            else:
                if args.refresh_faculty:
                    raise ValueError("Initialize both program parts before refreshing faculty")
                if args.part != "both":
                    raise ValueError("Initialize a new local program with --part both")
                old_i, old_ii = "", ""
            if src.curriculum.resolve(old_meta.get("course_id", course)) != course:
                raise ValueError("Target course identity does not match")
            new_i = part_i if part_i is not None else old_i
            new_ii = part_ii if existing is None or args.reset_part_ii else old_ii
            if args.refresh_faculty:
                new_ii = refresh_faculty(old_ii, faculty)
            updated = new_i + MARKER + new_ii
            if args.check:
                if existing != updated:
                    raise ValueError("Local program differs from the requested export")
                print(f"PASS: {course}; " + ("faculty current; other local sections preserved" if args.refresh_faculty else "local Part II preserved"))
                continue
            if part_i is not None:
                old_meta.update(meta)
                old_meta["protected_markdown_sha256"] = digest(new_i.encode())
                old_meta.setdefault("protected_prefix_sha256", digest(new_i.encode()))
            if existing is None or args.reset_part_ii:
                old_meta["part_ii_seed"] = meta
            if args.refresh_faculty:
                old_meta["faculty_refresh"] = meta
            pending += [(path, updated), (baseline_path, json.dumps(old_meta, ensure_ascii=False, indent=2) + "\n")]
            print(f"{course}: Part II " + ("faculty refreshed; other sections preserved" if args.refresh_faculty else "seeded/reset explicitly" if existing is None or args.reset_part_ii else "preserved"))
        else:
            filename, content = central_program(src, course, part_i, part_ii, meta, args.part)
            path = args.output_dir / filename
            if args.check:
                if not path.exists() or path.read_text(encoding="utf-8") != content:
                    raise ValueError(f"Outdated or missing export: {path}")
            else:
                pending.append((path, content))
    for path, content in pending:
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(content, encoding="utf-8")
    print(f"Completed: {len(ids_to_export)} course(s)")


if __name__ == "__main__":
    try:
        main()
    except (ValueError, KeyError, StopIteration) as error:
        raise SystemExit(f"Export failed: {error}") from error
