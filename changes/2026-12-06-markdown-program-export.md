---
type: change
status: complete
stage: 04-reconcile
approval: tooling-only
---

# Exportaciones Markdown de programa y copia semestral

## Alcance

El propietario pidió corregir `transductores/program/program.md`, exportar
ambas partes desde CSV y conservar la II parte tras la inicialización.
Se añadió `scripts/export_program_md.py`; no se modificaron los CSV ni
las definiciones curriculares, los generadores PDF o `base`.
Se preservaron los cambios locales previos de Transductores.

## Procedencia

Modo: insumos locales. Revisión central de entrada:
`a747ea310062351bae3f6cf22fe004a39cfc9d67`.
Cada exportación identifica SHA-256 de los CSV usados, revisión Git y huella
del generador en su archivo `source.json`. La copia local conserva esa
información en `transductores/program/baseline.json`.
La extracción original de la I parte y su huella se conservan como antecedente;
se verificó que la conversión Markdown mantuviera palabras y números en orden,
eliminando solo paginación, cortes de línea y guiones de partición del PDF.

## Resultados

- Exportaciones I y II separadas, con selección por curso o todos los `propio=1`.
- Inicialización local con ambas partes; actualización normal de I sin tocar II.
- Incluso `--part both` preserva una II parte existente. La sustitución requiere
  `--reset-part-ii`; una I parte local alterada impide el refresco silencioso.
- Semilla II: metodología, evaluación, claves bibliográficas y códigos docentes.
  Los datos de contacto y las referencias legibles se completan localmente;
  no se descargan datos personales de docentes.
- Contenidos no jerárquicos se exportan como párrafos; la jerarquía `&` se
  convierte en encabezados y listas. Como en el generador PDF, el primer objetivo
  ordenado por consecutivo es el general, aunque su numeración empiece en 1.

## Comprobaciones

| Comprobación | Resultado |
| --- | --- |
| Exportación I+II de IEE0305 y `--check` | PASS |
| Exportación I+II de 81 cursos a carpeta temporal y `--check` | PASS |
| Cinco pruebas de preservación, reset explícito, base alterada, inicialización y modo sin escritura | PASS |
| Refresco real de Transductores y `--check` central | PASS, II parte conservada |
| `python program/check_program.py` local | PASS |
| Parser CommonMark con tablas, programa local | 2 tablas, 26 encabezados; sin pies de página |
| `git diff --check` en ambos repositorios | PASS |

## Estado y handoff

Productos y herramientas locales, no publicados ni confirmados en Git.
No se requiere actualizar `base` porque esta tarea no cambia el currículo.
Las ponderaciones nuevas de evaluación y la validación de hardware de la guía
siguen siendo pendientes del curso y quedan fuera de esta herramienta.
