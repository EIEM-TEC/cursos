# Docencia provisional 2027-I y programas locales

La fuente sigue siendo profes/asignaciones_docentes.json (actualizada 2026-12-07,
en definición). cursos ya resolvía estos acuerdos; el desfase estaba en las
copias locales de la II parte, preservadas deliberadamente por refresh.

Se agrega --part II --refresh-faculty para reemplazar solo la sección 8 del
programa local. No cambia metodología, evaluación, bibliografía, notas posteriores
ni I parte. Verifica el baseline antes de escribir; falta/duplicidad del encabezado
falla sin escritura. No se reinicia la II parte completa. Los wrappers de las
plantillas ofrecen la acción faculty. La fuente de profes no se duplica en
los JSON curriculares, y no se exportan contactos/CV de los perfiles.

Pruebas: 8 del exportador (incluyen preservación de contenido local, idempotencia,
check de solo lectura y rechazo de encabezado ausente), 5 de resolución docente
y 1 del generador conjunto PDF/Markdown: todas pasan. Se regeneran los programas
centrales de los 11 acuerdos y se actualizan los cursos locales, manteniendo
el estado en definición. El registro de coordinación detalla repositorios y
validación final; no se atribuye nombramiento ni aprobación curricular.
