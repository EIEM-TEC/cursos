# Generación de cursos y mallas

Este repositorio es la fuente de verdad para mantener actualizados los datos curriculares y los programas de curso de Ingeniería Electromecánica. Genera programas, mallas, gráficos y tablas auxiliares que alimentan el documento curricular vigente del repositorio `EIEM-TEC/base`.

## Origen y propósito

El repositorio `EIEM-TEC/CLIE` conserva el documento original con el que se creó la carrera. Ese documento ya fue aprobado y no debe modificarse: permanece como referencia histórica. `cursos` y `base` se mantienen por separado para reflejar la evolución del programa sin alterar el original aprobado.

Los datos vigentes se modifican en `cursos`, respetando la estructura `inputs`, `scripts` y `outputs`. `base` mantiene el documento que reúne la estructura curricular actualizada. Los archivos históricos de `CLIE` y las copias de recursos de `base` no sustituyen a los insumos de `cursos` como fuente de verdad.

## Alcance de cada actualización

Todo cambio en un programa de curso o en la estructura curricular general debe quedar registrado aquí y reflejarse en las salidas y en las partes afectadas del documento de `base`. Esto incluye, según corresponda, contenidos, objetivos, evaluación, bibliografía, requisitos, créditos, plan de estudios, saberes, rasgos, ejes y mallas.

Actualice primero los insumos de `cursos`, regenere las salidas afectadas y revise su impacto en `base`. Documente qué cambió y por qué, y distinga propuestas pendientes de cambios aprobados cuando corresponda. Modificar archivos no constituye por sí mismo una aprobación institucional.

La descarga de mallas y gráficos publicados está automatizada en `base`, pero el texto y las tablas del documento todavía requieren actualización explícita. Si queda trabajo pendiente en el otro repositorio, indíquelo al entregar el cambio; no dé por sincronizado todo el documento por haber regenerado los PDF.

## Estructura

- `inputs/cursos/EE####.json`: 86 registros EE por código oficial; 81 tienen
  programa completo, dos son espacios electivos y tres son actividades de TFG
  cuyo programa detallado está pendiente. Un curso compartido tiene un solo archivo.
- `inputs/referencias_externas.json`: 29 referencias fijas de otras escuelas,
  con datos básicos para la malla. No contiene objetivos ni programas.
- `inputs/catalogos.json`: saberes, rasgos, esquemas de evaluación, etiquetas de
  planes y aliases de compatibilidad de los identificadores anteriores.
- `inputs/bibliografias`: registros BibTeX por área curricular.
- `schemas`: contratos de los cursos EE, referencias externas y catálogos.
- `outputs/mallas/cursos_malla.json`: importación ligera generada para la malla.
- `outputs/csv/malla.csv`: vista ligera de ubicaciones, créditos, horas y códigos relacionados.
- `outputs/csv/equivalencias.csv`: relaciones entre códigos de curso y equivalencia.
- `inputs/figuras`: imágenes de portada, encabezado y pie.
- `outputs/mallas/areas.csv`: porcentajes calculados de cada área curricular en la malla.
- `outputs/mallas/datos_malla.csv`: datos calculados durante la generación de la malla.
- `scripts`: generadores y procesos de mantenimiento.
- `outputs/programas`: 81 programas completos en PDF y Markdown, con nombres EE coincidentes.
- `outputs/mallas`: malla EM, datos y exportaciones visuales.
- `outputs/graficos`: gráficos curriculares vectoriales usados por el documento base.
- Los CSV internos `outputs/mallas/areas.csv` y `datos_malla.csv` son cálculos numéricos derivados; no fuentes editables.

## Instalación

```powershell
python -m pip install -r requirements.txt
```

La generación de PDF requiere una instalación de LaTeX con `lualatex` y
`biber`.

Los nombres y títulos docentes se resuelven desde `profes/personas/*.json`. El
archivo único `profes/asignaciones_docentes.json` aporta los equipos del período;
actualmente 2027-I y en definición. Los nombres de referencia de los otros cursos
se marcan como pendientes de asignación, sin presentarlos como equipos confirmados.
En este workspace se usa el checkout vecino local; `--profes-dir RUTA` lo elige
explícitamente. Sin checkout local se consultan el directorio JSON publicado de profes (`outputs/directorio_docente.json`).
Los programas muestran nombres, títulos disponibles, período y estado; no publican
cédulas, contactos personales, CVs ni grados detallados. Las huellas y el modo de
fuente se registran en la procedencia; editar localmente no publica los acuerdos.

## Cursos EE y referencias externas

La identidad del curso es su código oficial, por ejemplo `EE0806`, no su área,
semestre o posición en la malla. `EE0806.json` contiene una sola vez los objetivos,
contenidos, metodología y demás secciones de Máquinas y mecanismos, junto con
sus `ubicaciones` en Aeronáutica y Sistemas Ciberfísicos. No existen copias
`AER0806.json` y `SCF0806.json`.

Cada ubicación expresa `plan` (`TRC`, `INS`, `AER`, `SCF`), `area`, `semestre`,
`fila`, modalidad, horas presenciales, requisitos, correquisitos y saberes
asociados. Los requisitos usan códigos oficiales, incluso para cursos externos.
`fila` es una coordenada local de dibujo, no una aprobación curricular.
La primera ubicación se usa como referencia para el programa generado; las demás
ubicaciones también se enumeran en él. Las opciones electivas conservan sus
posiciones auxiliares de semestres 12–14.

Los 81 programas completos conservan sus textos. `EE1103` y `EE1104` se marcan
como `espacio_electivo` con `estadoPrograma=no_aplica`. Los TFG son distintos:
`EE1501` (Instalaciones), `EE1502` (Aeronáutica) y `EE1503` (Ciberfísicos),
verificados contra los planes públicos TEC 1317–1319. Se marcan
`estadoPrograma=pendiente` porque las fichas públicas no aportan objetivos,
contenidos ni metodología de esos programas. No se fabrican secciones vacías.
Las fuentes consultadas y sus huellas se registran en el catálogo y en
`changes/ee-course-identity/`.

Solo los cursos EE tienen definiciones curriculares mantenidas aquí. Las otras
escuelas conservan la autoridad sobre sus cursos. `referencias_externas.json`
es una referencia fija para construir la malla; no se edita durante el trabajo
de objetivos, contenidos o evaluación y ninguna importación la modifica.
Los datos personales docentes siguen en `profes`, y las bibliografías en BibTeX.

## Importación ligera para la malla

```powershell
python scripts/import_malla.py
```

Este comando valida y combina los datos básicos de los EE con las referencias
externas en `outputs/mallas/cursos_malla.json`. Esa vista contiene únicamente
códigos, nombres, planes, áreas, posiciones, créditos, horas y requisitos.
No contiene objetivos ni copia programas. Puede borrarse y regenerarse;
**no es otra fuente editable**. `gen_malla.py` utiliza la misma importación y
la actualiza automáticamente. `proc_req.py` ahora regenera esa vista: los
vínculos inversos se calculan, no se almacenan en una segunda fuente.

El TFG se muestra en el semestre 10 del énfasis correspondiente, pero se excluye
explícitamente por `tipoActividad` de los totales curriculares: se conservan
180 créditos por énfasis y 25 % de especialización. Las horas teóricas/prácticas
de `FH1000` quedan sin especificar: la ficha pública publica dos horas sin
desglosarlas. La malla muestra `?` para no inventar esa distribución.

## Esquema y validación

Un **esquema** es el contrato de estructura, no una copia de los datos. Exige
campos como `codigo`, `nombre` y `ubicaciones`, créditos enteros y contenidos
organizados en temas y subtemas. Rechaza campos desconocidos y no permite añadir
objetivos a las referencias externas. Cada archivo enlaza su esquema con
`$schema`; los editores compatibles pueden señalar errores al escribir.

El validador comprueba además los códigos referenciados, las posiciones, las
asignaciones de saberes y los esquemas de evaluación. No determina calidad
pedagógica ni constituye aprobación institucional.

```powershell
python scripts/validate_curriculum.py
python scripts/validate_curriculum.py --export-csv
python scripts/test_curriculum.py
python scripts/test_export_program_md.py
```

Los únicos CSV de intercambio son `outputs/csv/malla.csv` y
`outputs/csv/equivalencias.csv`. El primero consolida las ubicaciones, créditos,
horas, áreas, tipos de actividad, requisitos, correquisitos y códigos de saberes;
el segundo conserva las relaciones de equivalencia. Los arreglos de códigos se
separan con `;` y los valores desconocidos quedan vacíos. No se exportan objetivos,
metodología, evaluación narrativa, bibliografía ni datos docentes a CSV.
Los generadores leen JSON; no hay lectura de retorno ni edición manual de CSV.
El exportador retira solo sus 18 rutas antiguas conocidas y conserva archivos
ajenos. Se retiraron las tablas redundantes de `outputs/tablas`; los dos CSV
numéricos internos de áreas y resumen de malla se mantienen en `outputs/mallas`. La numeración original de objetivos
y metodología se conserva, incluidas las cuatro advertencias de consecutivos
repetidos; el primer objetivo es general. Las dos asignaciones huérfanas de
saberes siguen registradas para revisión y no se asignaron a otros cursos.

Los identificadores antiguos solo se aceptan como aliases de compatibilidad en
comandos y manifiestos existentes. Los archivos y las nuevas exportaciones usan
EE. La actualización de un curso conserva su II parte local y acepta convertir
la identidad antigua a la nueva, sin modificar el contenido protegido a escondidas.
Los conversores `migrate_csv_to_json.py` (v1 histórico) y
`migrate_course_codes.py` (v1 a v2) sirven para reproducir la migración desde
una copia preservada; no forman parte del mantenimiento habitual.

## Comandos principales

### Exportar el programa en Markdown

El exportador usa los JSON locales, los registros BibTeX, los acuerdos y nombres
de profes y la validación de esquemas. No requiere LaTeX. Con el checkout vecino
de profes funciona sin red; un clon independiente consulta las fuentes publicadas. `bibliography.py` interpreta BibTeX con
Pybtex y genera referencias numeradas legibles, en el mismo orden del curso:
autoría, título, edición, publicación, año e identificadores/enlaces disponibles.
No inventa campos ausentes ni imprime solamente claves de cita. No modifica datos curriculares. Por defecto genera un programa
completo por curso, con ambas partes, junto a su PDF y con el mismo nombre base:

```powershell
python scripts/export_program_md.py EE0305
python scripts/export_program_md.py --all
python scripts/export_program_md.py --all --check
```

Por ejemplo, `outputs/programas/EE0305-Transductores.md` acompaña a
`EE0305-Transductores.pdf`. No hay una carpeta `programas_md` ni copias centrales
separadas por parte. Un comentario al final del Markdown registra procedencia,
revisión y huellas de fuente/generador. Estos archivos son salidas regenerables.
`--output-dir RUTA` permite otro destino; `--part I` o `--part II` siguen disponibles
para una exportación parcial explícita. `--all` incluye los 81 programas disponibles.
El primer objetivo ordenado por consecutivo es general, incluso si empieza en 1.

Para iniciar desde cero un repositorio de curso:

```powershell
python scripts/export_program_md.py EE0305 --part both --course-dir ../EE0305-Transductores
```

Se crea `program/program.md` y su manifiesto. Si ya existe, se actualiza la
I parte y **se conserva la II parte**, incluso con `--part both`.
La actualización habitual y su comprobación sin escritura son:

```powershell
python scripts/export_program_md.py EE0305 --course-dir ../EE0305-Transductores
python scripts/export_program_md.py EE0305 --course-dir ../EE0305-Transductores --check
```

Solo para reemplazar deliberadamente la II parte local por la semilla central:

```powershell
python scripts/export_program_md.py EE0305 --part II --course-dir ../EE0305-Transductores --reset-part-ii
```

Revise antes su diff y conserve sus cambios en Git. La actualización rechaza
una I parte local alterada en vez de cambiar su huella silenciosamente.
En repositorios de curso, el manifiesto registra revisión Git y SHA-256 de los JSON realmente leídos
en `source_json_sha256`,
por lo que también identifica insumos locales aún sin publicar.

La semilla II contiene metodología y evaluación centrales, referencias
bibliográficas completas y equipos docentes con nombres, período y estado. No incorpora grados detallados ni contactos personales;
el equipo docente desarrolla su copia local de la II parte y confirma los datos del semestre.
La revisión visual y el historial de aprobación del currículo son independientes
de esta exportación. Pruebas: `python scripts/test_export_program_md.py`.

Calcular los porcentajes por área curricular:

```powershell
python scripts/proc_areas.py
```

Este proceso genera `outputs/mallas/areas.csv`. Debe ejecutarse nuevamente
cuando cambien las definiciones de saberes en `inputs/catalogos.json`. Si el archivo
no existe, el generador de la malla lo crea automáticamente.

Generar PDF y Markdown juntos para uno o más programas:

```powershell
python scripts/gen_programa.py EE9002
python scripts/gen_programa.py EE9002 EE6901
```

Generar los 81 programas completos en ambos formatos:

```powershell
python scripts/gen_programa.py --all
```

Cada llamada genera `EE####-Nombre.pdf` y `EE####-Nombre.md` en
`outputs/programas`. Ambos se derivan de los mismos JSON y referencias BibTeX.
El generador PDF llama directamente al exportador Markdown compartido; no hace
falta ejecutar dos comandos. Para actualizar solo Markdown, use
`python scripts/export_program_md.py --all`.

Pruebas de referencias y salida conjunta:

```powershell
python scripts/test_bibliography.py
python scripts/test_program_generator.py
```

Generar la malla curricular completa y sus cuatro PDF individuales:

```powershell
python scripts/gen_malla.py
```

Este comando produce `malla.pdf`, `mallaTRC.pdf`, `mallaINS.pdf`,
`mallaAER.pdf` y `mallaCIB.pdf` en `outputs/mallas`.

Generar los gráficos curriculares:

```powershell
python scripts/gen_graficos.py
```

Este comando usa los saberes de `inputs/catalogos.json` y
`outputs/mallas/areas.csv`, y produce `TRC.pdf`, `porcTRC.pdf`, `INS.pdf`,
`AER.pdf`, `SCF.pdf` y `ENF.pdf` en `outputs/graficos`.

Generar los dos CSV consolidados para consumo automático:

```powershell
python scripts/validate_curriculum.py --export-csv
```

Los comandos antiguos `proc_plan_est.py`, `proc_rasgos.py`, `proc_cursos.py`,
`proc_cursos_profes.py` y `nombre_cursos_rasgos.py` se conservan como aliases del
mismo exportador, para no volver a crear tablas duplicadas. Los análisis más
específicos leen directamente los JSON o los dos CSV según necesiten.

## Archivos excluidos de la migración

- La carpeta histórica `programas`, porque contiene salidas generadas.
- `gen_programa_resumen.py` y los CSV de resumen.
- `malla_MI.*`, `cursos_malla_MI.csv` y `proc_req_MI.py`.
- `proc_descrip.py`, porque depende de un archivo inexistente y no tiene salidas activas.

## Actualizar docentes de un programa local sin reiniciar la II parte

Los equipos se resuelven desde profes/asignaciones_docentes.json. No copie sus
asignaciones a los JSON curriculares como una segunda fuente de período.

```powershell
python scripts/export_program_md.py EE0305 --course-dir ../EE0305-Transductores --part II --refresh-faculty
python scripts/export_program_md.py EE0305 --course-dir ../EE0305-Transductores --part II --refresh-faculty --check
```

Solo cambia la sección 8. Las demás secciones locales y la I parte se conservan.
El comando es explícito: refresh normal sigue preservando toda la II parte.
Una sección docente ausente/duplicada, una I parte alterada o un curso sin
inicializar producen error sin escribir. Los acuerdos en definición se muestran
como provisionales; no se exportan contactos ni expedientes de CV.
