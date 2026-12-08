---
type: change
status: complete-local
stage: 04-reconcile
approval: technical-restructure-and-public-code-reconciliation-authorized
---

# Una definición por código EE y una vista ligera de malla

## Alcance y autorización

El usuario pidió sustituir los IDs de área/posición por el código EE, reunir
programas compartidos, retirar los archivos de cursos ajenos y verificar los
códigos oficiales públicos, incluidos los TFG por énfasis. Después precisó que
la malla debía combinar datos mínimos importados de los EE con referencias
fijas de otras escuelas, sin abrir un rediseño gráfico.

## Resultado

- 86 archivos EE: 81 programas completos, dos espacios electivos y tres TFG.
- Una definición por código; EE0806 reúne sus ubicaciones AER y SCF.
- 29 referencias externas básicas en inputs/referencias_externas.json, sin programas.
- Ubicaciones con plan, área, semestre, fila, horas, requisitos y saberes.
- Importador a outputs/mallas/cursos_malla.json, 142 ubicaciones sin objetivos.
- Identificadores antiguos solo como aliases de compatibilidad; referencias actuales con códigos oficiales.
- Nuevos programas PDF nombrados por EE y nombre; vistas y CLI actualizados.

## Autoridad y procedencia

Se verificaron las 239 fichas de los planes públicos TEC 1317 (INS), 1318 (AER)
y 1319 (SCF), consultados el 6 de diciembre de 2026. Los códigos, semestres,
créditos, requisitos y correquisitos actuales coinciden con esas fichas.
public-plans.json conserva el extracto factual fechado y sus URL/huellas;
verification.json registra el estado inicial, el resultado y las comprobaciones.
Ese extracto es evidencia histórica y no se lee como fuente operativa.

Se conservaron los nombres mantenidos localmente y las horas de contacto;
las horas publicadas no siempre representan el desglose teórico/práctico.
El sitio público llama «Instalaciones Electrónicas» al plan 1317; se conserva
la denominación institucional Instalaciones Electromecánicas ya verificada.
Los nueve cursos de opción electiva ausentes de las fichas principales se
mantienen de los insumos locales, sin atribuirles verificación pública completa.

EE1501 corresponde a Instalaciones, EE1502 a Aeronáutica y EE1503 a Ciberfísicos.
Las tres fichas usan 7 créditos, 21 horas, requisito EE1101 y correquisito EE1102.
No proporcionan objetivos ni metodología: estadoPrograma=pendiente hace visible
esa ausencia. EE1103/EE1104 son espacios electivos: estadoPrograma=no_aplica.

FH1000 se incorpora solo como referencia externa básica; el desglose de sus dos
horas publicadas no se inventa. Las horas de contacto nulas se muestran como ?.
Las nuevas filas de dibujo usan huecos disponibles; no son datos atribuidos a DAR.

## Preservación y límites

Las ocho secciones de texto/datos de cada uno de los 81 programas completos se
compararon con el estado local anterior y son idénticas. Las relaciones
pedagógicas se traducen a códigos oficiales. Los seis avisos históricos siguen
abiertos; no se renumeraron objetivos/metodología ni se reasignaron saberes.

Los archivos no EE se retiraron como definiciones individuales, preservando
sus datos básicos de malla en la referencia fija. Los importadores y los
mantenimientos de EE no escriben en ella ni consultan otros programas externos.
Los cambios previos de README, contratos, exportador y pruebas se conservaron.
Las salidas PDF existentes del repositorio no se sustituyeron con las pruebas.

## Comprobaciones y entrega

Véase check.md. La malla conserva 180 créditos por énfasis y 45 créditos de
especialización (25 %), excluyendo TFG por tipo de actividad explícito.
Los programas generados ahora enumeran todas las ubicaciones del curso.
La II parte local de repositorios docentes sigue protegida y no se refrescó.

Se actualizaron las rutas y el procedimiento de coordinación raíz. base sigue
consumiendo malla/diagramas publicados; las rutas de los programas PDF nuevos
requieren publicar o seleccionar esos productos explícitamente. No se ejecutó
el descargador ni una reconciliación completa de base. Los consumidores de IDs
anteriores pueden usar los aliases mientras actualizan sus llamadas.

Estado: implementación y comprobaciones locales, sin commit ni publicación.
La verificación de metadatos públicos no aprueba cambios de contenido curricular.
