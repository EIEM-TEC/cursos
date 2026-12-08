---
type: change
status: complete-local
stage: 04-reconcile
approval: technical-change-authorized
---

# JSON como fuente única del currículo

## Alcance y autorización

Solicitud explícita del usuario: migrar `cursos` a JSON con esquemas y mantener
CSV solo como producto generado. Los 139 cursos, incluidos los 58 de servicio,
se conservan. No se revisan objetivos ni se modifica contenido curricular.

Se preservaron las modificaciones locales previas de README, CONTEXT, el
exportador Markdown, sus pruebas, cambios documentados y salidas existentes.
Los PDF y Markdown preexistentes en outputs no se sobrescribieron durante las
pruebas; las comparaciones se ejecutaron en carpetas temporales aisladas.

## Insumos y procedencia

Los 18 CSV locales al iniciar fueron la referencia. Sus SHA-256, número de filas,
revisión Git y las huellas de la instantánea docente publicada están en
[verification.json](verification.json). No se usaron copias históricas de CLIE.
Los dos generadores comparados consumieron los mismos bytes docentes de profes.

## Implementación

- Una definición JSON por curso en inputs/cursos; catálogos en inputs/catalogos.json.
- Dos esquemas JSON Schema 2020-12 y validación de referencias y campos requeridos.
- Generadores adaptados a vistas tabulares en memoria de los JSON.
- CSV opcionales solo bajo outputs/csv; eliminados los CSV fuente verificados.
- Mantenimiento de requisitos escribe JSON; nombres de rasgos se exportan sin
  duplicar el nombre maestro. Corrección de compatibilidad de pandas en proc_rasgos.
- Documentación del repositorio y enlaces de coordinación raíz actualizados.
- Manifiestos Markdown nuevos usan source_json_sha256; los existentes conservan
  sus huellas históricas hasta una actualización explícita del curso.

## Comprobaciones

Véase [check.md](check.md) y la evidencia estructurada en verification.json.
Las 18 tablas preservan sus datos; la comparación de contenidos conserva texto
y jerarquía y normaliza solo espacios exteriores y líneas vacías. Los porcentajes
se comparan por valor numérico. Se omitió una columna final sin nombre ni datos
en cursos_equiv.csv. Se conserva la anidación de tercer nivel de IEE0604 y las
líneas sin marcador de IMM0708.

## Advertencias conservadas

CIB0105 y SCF1003 tienen asignaciones de saberes sin curso en la malla; permanecen
en catalogos.saberes_sin_curso. AER0901/metodologia, AER1003/objetivos,
INS0807/metodologia e INS1003/metodologia conservan consecutivos repetidos.
El orden de los arreglos conserva el comportamiento original. No se renumeró
ni eliminó contenido para silenciar estas advertencias.

## Impacto y entrega

base consume los PDF publicados, cuyos contenidos y representaciones comprobadas
son equivalentes; no requiere edición curricular por esta migración técnica.
Transductores conserva su programa y II parte local; no se ejecutó un refresh
sobre ese repositorio. La siguiente exportación explícita registrará las nuevas
fuentes JSON sin reemplazar la II parte local.

profes y transicion mantienen sus dependencias históricas de CLIE. Ningún dato
docente fue trasladado a cursos. Los consumidores externos desconocidos deben
adoptar JSON o las exportaciones bajo outputs/csv antes de depender de las rutas
CSV retiradas; no se afirma haber inventariado consumidores externos.

Estado: cambios locales, sin commit ni publicación. No se atribuye aprobación
institucional a la migración ni a los valores de aprobación ya presentes en datos.

## Etapa posterior

La estructura inicial de 139 archivos fue sustituida por la normalización
[por código EE y referencias externas](../ee-course-identity/change.md).
Las comprobaciones de esta nota documentan la etapa CSV a JSON original.
