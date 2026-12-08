# Cursos: decisiones recuperadas y criterios de diseño

Fecha: 2026-12-06. Leer primero [AGENTS.md](AGENTS.md) y [CONTEXT.md](CONTEXT.md).
Esta nota conserva intención de diseño; los JSON actuales son la fuente para
modificaciones. Los borradores históricos no deben importarse automáticamente.

## Decisiones operativas

- Conservar `inputs`, `scripts`, `outputs`; bibliografías en
  `inputs/bibliografias`, figuras en `inputs/figuras`, rasgos y saberes compartidos en
  `inputs/catalogos.json` (migrados desde `inputs/saberes`).
- `propio=1` identifica cursos con programa generado localmente; `propio=0`
  conserva cursos de servicio en la malla. No eliminar cursos de servicio de la
  malla por carecer de programa local.
- `outputs/mallas/areas.csv` y `datos_malla.csv` son derivados. No editarlos como
  definiciones maestras. El cálculo de áreas precede los productos que lo usan.
- Mantener la dependencia externa de docentes publicados por `EIEM-TEC/profes`.
  `PDPI` (por definir profesor) y `PPC0` (por contratar) no son personas reales.
- Malla completa y cuatro piezas: `malla.pdf`, `mallaTRC.pdf`, `mallaINS.pdf`,
  `mallaAER.pdf`, `mallaCIB.pdf`. Gráficos mediante Matplotlib y PDF vectorial;
  no reintroducir SVG/TikZ ni Inkscape para este flujo sin nuevo alcance.
- Historial de asignaciones solicitado: AER1002 a Juan José Montero, AER1202 a
  Vaquerano y SCF1203 a Juan J. Rojas. Es antecedente, no verificación actual de
  carga docente; consultar la tabla vigente antes de usarlo.

## Estilo reiterado por el usuario

- Un objetivo general y normalmente tres o cuatro específicos; un verbo rector
  en infinitivo por objetivo. Poner primero la acción y contenido principales.
  El taller EE9001 tuvo una excepción explícita de cinco específicos.
- Para nuevos contenidos, usar unidades y subtemas en JSON (antes `&` y `&&`).
  La migración preserva los niveles adicionales ya existentes. Respetar
  mayúsculas normales y nombres propios; no añadir semanas salvo solicitud.
- Metodología como actividades de estudiantes en tercera persona plural y
  futuro: «Recibirán», «Analizarán», «Realizarán», «Seleccionarán». Habitualmente
  cuatro o cinco actividades; respetar el límite concreto del curso.
- No convertir cursos teóricos en laboratorios por añadir metodología. Evitar
  marcas de simuladores en objetivos y contenidos cuando se pidió generalidad.
- Bibliografía en BibTeX. Verificar autoría, edición, ISBN y existencia antes de
  incorporar propuestas del chat: algunas entradas históricas no son fiables.
  Escapar caracteres de LaTeX como el ampersand editorial (`\&`).

## Intenciones por curso que conviene preservar

| Curso / tema | Alcance y restricciones recuperados |
|---|---|
| Aplicaciones de Circuitos Integrados, SCF0902 / EE0902 | Diseñar con CI comerciales COTS: potencia, drivers, sensado, acondicionamiento, protecciones y comunicaciones; leer datasheets, application notes, pin assignments y recommended layouts. No repetir compuertas/flip-flops ni microcontroladores de otros cursos. PCB: diseño y render, sin fabricación. Se retiró el proyecto integrador. Validación por simulación. |
| Modelos Inteligentes para Sistemas Ciberfísicos | Se amplió el enfoque original ML/IA: incluir a nivel introductorio lógica difusa, expertos, agentes, planificación, razonamiento simbólico y por casos, evolutivos, además de ML. Conservar restricciones operativas de los sistemas ciberfísicos; cotejar nombre y código actuales. |
| Taller de integración de sistemas, EE9001 | Taller práctico para construir un sistema ciberfísico desde cero: requisitos, arquitectura modular, integración HW/SW, pruebas, documentación y gestión ágil. Documentación: interfaces, ensamble y evidencia de validación. |
| Modelado numérico y simulación computacional | Introducción breve sin repetir Métodos Numéricos; énfasis en ODE/PDE, condiciones de frontera, modelado multifísico y casos eléctricos y mecánicos. Software genérico en contenido; bibliografía COMSOL sí fue aceptada. Cuatro libros en la selección solicitada. |
| Telemetría y comunicaciones aeronáuticas | Primera exposición a comunicaciones; visión global, conceptual y de estructuras de telemetría/frames; complementar Aviónica. Sin laboratorios, con casos y ejercicios de nivel de último semestre. Se pidió mayor profundidad que «comprender». |
| Manufactura en la cadena de valor aeroespacial | Programación de producción, capacidad, cuellos de botella, lean, mejora continua, AS9100/9110/9120, NADCAP, requisitos regulatorios y documentación de calidad. La unidad 5 fue retirada: no restaurarla sin revisar el programa actual. |
| Seguridad aeronáutica y aeronavegabilidad | Conservar enfoque de seguridad y normativa; se pidió agrupar el Convenio de Chicago y sus anexos en la bibliografía. Verificar individualmente versiones y referencias antes de citar. |
| Materiales en aeronáutica | Primero analizar comportamiento de materiales, aplicando mecánica e integrando modelado/simulación. Curso teórico, sin prácticas de laboratorio ni marcas de simulador. |
| Taller de Metrología Aeronáutica | Taller de 16 semanas, dos horas totales por semana dedicadas a prácticas; profundizar sin repetir Transductores/Instrumentación. No dividir contenidos por semana. Calibrar instrumentos, no «variables físicas». |
| Desarrollo de software para aplicaciones críticas | Objetivo general con «Desarrollar». Casos de aplicaciones críticas y normas; bibliografía corta. Las versiones normativas propuestas en chats necesitan comprobación. |
| Diseño de interfaces humano-máquina | Diseño centrado en personas y diversidad funcional; contenidos sin referencias a números de capítulos del libro. |
| Sistemas autónomos y multiagente | Incorporar base de autonomía además de coordinación multiagente. Bibliografía del chat es pista para revisión, no catálogo validado. |
| Introducción a la computación | Representación de información, modelos abstractos y arquitectura; dos niveles sin semanas. Metodología con cinco actividades como máximo. |
| Seminario de graduación I, EE1101 | Metodología de investigación y anteproyecto; referencia elegida: Research Methods for Engineers de David Thiel. Un general y tres específicos. |
| Seminario de graduación II, EE1102 | Acompaña la ejecución del TFG mediante avances y seguimiento; compatible con las modalidades institucionales, no limitado a práctica profesional. Objetivos de aprendizaje y reflexión crítica del estudiante. |

## Al retomar

Consultar [auditoría actual](../AUDITORIA_CURRICULAR.md) para EE0902, CI3202,
TFG y pendientes de `base`. Aclarar el alcance de la subdivisión de Instalaciones
Electromecánicas antes de modificar saberes. Comparar los borradores recuperados
con las filas actuales; un pedido en el chat no prueba que se haya incorporado.

Fuentes: «Cursos!» (`019fbb6f-0cb2-7da2-8df5-a711901859ce`), «Cursos»
(`019fbec6-51f0-7ee1-b378-af8bd774f024`) y los chats de diseño de los cursos
enumerados arriba. Las decisiones útiles están recogidas en esta nota; no se
conservan transcripciones. [Contexto de coordinación](../CHAT_CONTEXT.md).

## Identidad actual por código EE

Por instrucción posterior del usuario, los identificadores de área/posición que
aparecen en esta nota son históricos: los archivos actuales usan el código EE.
Cada curso tiene una sola definición y una lista de ubicaciones. Los aliases
antiguos se resuelven en el catálogo. Las referencias no EE son básicas y fijas;
la malla se importa como producto ligero, sin mantener programas externos.
