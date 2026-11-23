# Protocolo de revisión sistemática de literatura

**Trabajo:** Plataforma de apoyo al diseño de microservicios sostenibles: un enfoque basado en métricas verdes y reglas de refactorización arquitectónica  
**Autores:** Christopher Timbi Garnica y Darwin Chuqui Calle  
**Estado:** identificación congelada el 2026-10-18. El corpus cribable es el RIS de 273 registros, verificado en Zotero.  
**Base de identificación:** Scopus. Una sola cadena booleana.  
**Enmiendas:** E1–E6 del 2026-11-14 (§15). El texto anterior a cada enmienda se conserva; donde una enmienda lo modifica, se indica con una nota.

Este protocolo es el registro replicable de la identificación. No es un capítulo de la memoria. La denuncia de titulación es el piso contractual del trabajo, no el límite de lo que esta revisión puede encontrar.

## 1. Objetivo

Identificar, con una consulta reproducible, la evidencia que permite unir un atributo de calidad verde, una métrica estimable en ejecución y una táctica, y distinguir la táctica que cambia el diseño del software de la que solo cambia su ejecución.

La revisión no pretende inventariar el computing continuum, la seguridad de Kubernetes ni la energía de dominios de aplicación que usan microservicios como vehículo de implementación.

## 2. Decisiones cerradas

1. La identificación canónica se hace en Scopus, con una sola cadena. IEEE Xplore, ACM DL u otras bases no se suman como segundas consultas. Lo que no esté en Scopus solo puede entrar por la identificación suplementaria, en una caja distinta de PRISMA.
2. Idioma: inglés. La literatura arbitrada de esta área está en inglés. Un trabajo en español no entra al corpus. Esa ausencia posible se declara como limitación, no se reabre la búsqueda.
3. Ventana: desde 2020 hasta el año de ejecución de la cadena congelada (`PUBYEAR > 2019 AND PUBYEAR < 2028`).
4. El catálogo que sostendrá la hipótesis se limita a 5–7 reglas de refactorización arquitectónica: contratos, desacoplamiento, comunicación, granularidad o acoplamiento. Autoscaling, scheduling, scale-to-zero y carbon shifting no se descartan como evidencia. Se extraen y se etiquetan como táctica operacional, capa complementaria, y no cuentan como refactorización arquitectónica.
5. No hay piloto 3. Bajar el volumen a costa de `monitor*`, `metric*` o `measurement` arriesga estudios de medición que responden la RQ1 y que no siempre dicen "architecture" en título, abstract o keywords. El ruido observado se resuelve en el cribado, no con otro booleano.
6. No se usan operadores `NOT` para drones, seguridad o continuum. Un criterio escondido en la cadena no es auditable y puede expulsar un estudio pertinente que mencione ese término una sola vez.

## 3. Preguntas de investigación

Un estudio puede informar más de una pregunta. La asignación se hace en la extracción, no en la búsqueda.

**RQ1.** ¿Qué atributos de calidad verdes se han definido para microservicios, y qué métricas operacionales o energéticas se han usado para estimar su valor en ejecución?

**RQ2.** ¿Qué tácticas se han propuesto para mejorar esos atributos, bajo qué condiciones observables se consideran aplicables, y cuáles modifican el diseño del software frente a cuáles solo modifican su ejecución?

**RQ3.** ¿Qué herramientas o plataformas conectan esas observaciones con recomendaciones, y qué eslabón de la cadena atributo, métrica y táctica queda sin cubrir?

## 4. Estrategia de búsqueda

### 4.1. Cadena congelada

La cadena se ejecuta en búsqueda avanzada de Scopus. El registro auditable es la forma reescrita por Scopus, no una paráfrasis.

```text
TITLE-ABS-KEY ( ( microservice* OR "micro-service*" ) AND ( "energy consumption" OR "energy efficiency" OR "energy-efficient" OR "energy efficient" OR "power consumption" OR "energy-aware" OR "power-aware" OR "carbon-aware" OR "carbon intensity" OR "carbon footprint" OR "software carbon" OR "green software" OR "green computing" OR greenability OR ( sustainab* W/3 microservice* ) OR ( sustainab* W/3 "micro-service*" ) ) ) AND TITLE-ABS-KEY ( architectur* OR refactor* OR tactic* OR "design pattern*" OR observability OR monitor* OR metric* OR measurement ) AND ( LIMIT-TO ( LANGUAGE , "English" ) ) AND PUBYEAR > 2019 AND PUBYEAR < 2028
```

Tres facetas, en unión interna y intersección entre facetas:

1. **Población.** Microservicio. Kubernetes, cloud-native, container orchestration y containerized application no son alternativas: un estudio de microservicios sobre Kubernetes sigue diciendo microservicio. Esas alternativas fueron la fuga principal del piloto 1.
2. **Ancla verde.** Energía, carbono o green software, más `sustainab*` solo a tres palabras de microservicio. Así se conserva un título como "sustainable microservices" sin reabrir "sustainable software", que en esta disciplina también significa mantenibilidad.
3. **Lente.** Decisión de diseño u observación de esa decisión. `monitor*`, `metric*` y `measurement` se conservan a propósito para no perder evidencia de la RQ1.

### 4.2. Qué cambió respecto del piloto 1, y por qué no hay piloto 3

El piloto 1, con la población en unión amplia, devolvió 564 documentos y trajo seguridad de plataforma, computing continuum y aplicaciones de dominio. El piloto 2 cambió solo la población y la polisemia de "sustainable software". El resto se mantuvo para que la diferencia fuera atribuible.

| Piloto | Cambio | Resultado | Decisión |
|---|---|---|---|
| 1 | Población = microservicio o Kubernetes o cloud-native o aplicación contenerizada o orquestación de contenedores | 564 | Sustituido. No entra a PRISMA. |
| 2 | Población = solo microservicio; sostenibilidad solo en proximidad al microservicio | 335 | Congelado. Es la identificación. |
| 3 | No ejecutado | — | Rechazado: el ruido restante se excluye por criterios, y apretar la tercera faceta amenaza el recall de la RQ1. |

### 4.3. Evidencia del piloto 2

Los autores inspeccionaron 31 registros ordenados por relevancia: 15 de la página 1 y 16 de la página 9.

| Clase observada | Registros | Lectura |
|---|---:|---|
| Útiles para atributo, medición o diseño verde | 7 | La cadena alcanza sedes y autores centrales del área: ICSA, MODELS, ICWS, Malavolta y Bogner, entre otros. |
| Frontera operacional | 8 | Autoscaling, scheduling, CI/CD energético y colocación. Alimentan la distinción de la RQ2. No son ruido. |
| Ruido excluible por CE1, CE2 o CE3 | 16 | Volúmenes de actas, y dominios o hardware donde el microservicio es solo el vehículo. |

Quince de 31 registros son material de la revisión si se cuenta la frontera operacional, que la RQ2 necesita. Dieciséis son ruido barato de título. Eso no es una precisión estadística excelente. Es un punto de parada defendible: el ruido se reconoce en el título y los estudios que un piloto 3 podría perder no se reconocen hasta que ya no están.

La muestra está sesgada hacia la cabeza y el medio del ranking de relevancia. No es aleatoria y no mira la cola. Se acepta ese residuo. Lo cubren los criterios de exclusión, no otra cadena.

Aparecer en esta muestra no incluye el estudio. La inclusión se decide solo con los criterios de las secciones 6 y 7.

Indicadores de recall observados, no una lista de incluidos: Bogner, ICSA 2025, sobre granularidad y consumo energético; Malavolta y otros, ICWS 2024, sobre anomalías y causa raíz del consumo; el estudio de ICSA 2025 sobre medición y sostenibilidad; y el de MODELS 2024 sobre arquitecturas sostenibles de microservicios. Kepler no tiene por qué aparecer: si no dice microservicio, entra por el corpus normativo, no por esta caja.

## 5. Filtro de tipo de documento, antes de exportar

El booleano permanece congelado. Antes de generar el RIS se aplica en el panel de refinamiento de Scopus, y se anota el nuevo total, un filtro bibliográfico equivalente a CE1. No es un piloto nuevo.

Se excluyen, si aparecen:

- Conference review. En Scopus es el volumen o la reseña de las actas, no un estudio. Fue el patrón de las actas GREENS, ECSA, ICSA, HPDC e ICSOFT vistas en la muestra.
- Editorial, Letter, Note, Erratum y Short survey, si el panel los lista.

No se limita el corpus a Article. En esta área los estudios están en Conference paper. Excluir ese tipo destruiría el recall que el piloto acaba de mostrar.

El filtro ya se aplicó. Salieron 61 Conference review (`cr`) y 1 Letter (`le`). El total resultante, 273, es el número de la primera caja de PRISMA y el tamaño del corpus cribable. El 335 queda como resultado del booleano, no como denominador del cribado.

## 6. Criterios de inclusión

- **CI1.** Artículo de revista, artículo de conferencia con revisión por pares o capítulo de libro, con texto completo localizable.
- **CI2.** Inglés.
- **CI3.** El objeto de estudio es un sistema de microservicios. Mencionar la palabra no basta.
- **CI4.** Aporta al menos una de estas tres cosas: un atributo verde, o una métrica para estimar su valor a nivel de servicio o contenedor; una táctica, patrón o refactorización para mejorarlo, con o sin condición de aplicabilidad; una herramienta o plataforma que use observaciones en ejecución para informar una decisión de diseño o de operación de esos sistemas.
- **CI5.** Publicado desde 2020 hasta la ventana de la cadena congelada.

## 7. Criterios de exclusión

- **CE1.** Sin texto completo; editorial, carta, nota, errata o resumen sin método; o registro que es el volumen de actas y no un estudio. En Scopus, ese volumen corresponde al tipo Conference review. Un artículo publicado en GREENS, ICSA, ECSA, MODELS o ICWS no se excluye por el nombre de la sede.
- **CE2.** El objeto es solo infraestructura física: enfriamiento, red eléctrica, silicio o microarquitectura, sin una decisión de software a nivel de servicio.
- **CE3.** El objeto principal es un dominio de aplicación, como UAV, incendio, agricultura, tráfico, bomba de agua, vehículo, satélite, hogar, almacén o red eléctrica, y el microservicio es el vehículo de implementación o el módulo que se programa dentro de esa infraestructura. Si la infraestructura de dominio domina el objeto, se excluye aunque el abstract diga que programa microservicios para ahorrar energía. No cae aquí un estudio cuyo objeto son los microservicios y cuya energía es objetivo del scheduling en un clúster o edge genérico: ese entra como táctica operacional.
- **CE4.** El aporte es placement, scheduling u orquestación del continuo edge-fog-cloud, sin una decisión sobre el diseño del microservicio. Un estudio de microservicios que evalúe autoscaling, scale-to-zero o desplazamiento de carga sí puede entrar, y se etiqueta en la extracción como táctica operacional.
- **CE5.** El aporte es un mecanismo de seguridad, y la energía aparece solo como efecto secundario, sin una táctica ligada a un atributo verde. Excepción, que se anota caso a caso y no se automatiza: si el estudio cuantifica el costo energético de una decisión arquitectónica de comunicación, puede entrar como evidencia de trade-off.
- **CE6.** Rendimiento, escalado o utilización sin energía, carbono ni atributo verde. Si el abstract nombra energía o carbono pero no los estudia, no se usa CE6.
- **CE7.** Duplicado del mismo estudio. Se conserva el reporte más completo. El otro se conserva en el corpus, marcado como duplicado, y no se borra.
- **no-CI3.** En título y abstract el objeto no es un sistema de microservicios. No se fuerza este caso a CE3.
- **no-CI4.** El abstract nombra energía, carbono o low power solo como requisito, desafío abierto o beneficio lateral, sin un aporte de métrica, táctica o herramienta. Se excluye en título y abstract. No pasa a texto completo por una frase.

## 8. Identificación suplementaria

Estas fuentes no se suman al conteo de Scopus. Cada una tiene su propia caja y su propio número.

1. **Corpus normativo y de herramientas.** No son estudios de la revisión: ISO/IEC 21031, la familia ISO/IEC 25000, el catálogo de patrones de la Green Software Foundation, y la documentación de versión fijada de Kepler y de Prometheus.
2. **Sin bola de nieve hacia atrás.** *(Modificado por la enmienda E5 del 2026-11-14, §15.)* La identificación se circunscribe a la búsqueda canónica en Scopus. Como la ventana de inclusión es 2020–2026, buena parte de las referencias de un nivel hacia atrás quedaría fuera de ella. Enmienda del 2026-11-11: la versión anterior de este punto preveía un nivel de bola de nieve sobre los incluidos a texto completo, que no se ejecutó; el corpus procede íntegramente de la búsqueda canónica.
3. **Sensibilidad.** *(Ver la enmienda E5, §15.)* No hay una tercera cadena planificada. Si un estudio centinela conocido faltara en los 335, se documenta la ausencia y se decide entonces. No se reabre la población por un hallazgo suelto.

## 9. Cribado

Dos etapas: título y abstract, luego texto completo.

1. El corpus cribable es el conjunto exportado, no una reejecución posterior de Scopus. El índice cambia.
2. La muestra de calibración son 30 registros, fijados antes de leer los abstracts, en `documentacion/slr/muestraCalibracion30.md`. El registro comparado está en `documentacion/slr/cribadoMuestra30.md`. Los autores confirmaron el 2026-10-18 tres reglas para el resto del corpus: dominio que domina se excluye con CE3; la mención lateral de energía se excluye en título y abstract con no-CI4; fallar CI3 se codifica no-CI3 y no pasa a texto completo. No se calcula un kappa decorativo. *(Modificado por la enmienda E1 del 2026-11-14, §15: se calcula kappa con un segundo cribado independiente.)* El registro de desacuerdos se conserva. Tras la calibración, el corpus se criba por lotes y los autores verifican cada lote: revisan las decisiones y los códigos de criterio aplicados, y corrigen los mal aplicados.
3. La decisión de título y abstract usa el abstract, no el texto completo y no la reputación de la sede.
4. Cada exclusión a texto completo guarda el identificador y el criterio aplicado. "No parece útil" no es un criterio. *(Desarrollado por la enmienda E2, §15.)*
5. Un estudio de la frontera operacional no se excluye por no ser refactorización. Se incluye y se clasifica. *(Regla de aplicación frente a CE3 y CE4 en la enmienda E4, §15.)*

## 10. Matriz de extracción

La matriz es el puente con la taxonomía. No es un resumen del paper. Si el dato no está, se escribe "no reportado". No se infiere.

| Campo | Qué se registra |
|---|---|
| Identificador | DOI, EID de Scopus o clave de Zotero |
| Atributo verde | Nombre usado por el estudio, y si puede anclarse a la taxonomía o queda sin correspondencia |
| Métrica y fuente | Señal, unidad, herramienta, y si el propio estudio la presenta como medición o como estimación |
| Clase de aporte | Medición, táctica arquitectónica, táctica operacional, plataforma, o revisión |
| Condición de activación | Explícita, vaga, o ausente |
| Evidencia | Experimento, propuesta, caso o revisión |
| Sistema | Benchmark o aplicación, si lo nombran |
| Preguntas que informa | RQ1, RQ2, RQ3, una o varias *(el formulario real lo omitió; la enmienda E6 lo repone en la síntesis, §15)* |
| Limitación que el estudio declara | Texto breve o "no reportado" |

La evaluación de calidad de los incluidos se regula en la enmienda E3 (§15).

La clase de aporte es el campo que protege la hipótesis. Una táctica operacional extraída aquí no se convierte después en regla de refactorización arquitectónica.

## 11. Contabilidad PRISMA

1. Identificación en Scopus: total del booleano congelado, y total después del filtro de tipo de documento. Los dos números se reportan. El segundo es el denominador del cribado.
2. Identificación suplementaria, en cajas separadas, cuando exista.
3. Duplicados marcados, no borrados.
4. Excluidos por título y abstract, con criterio.
5. Excluidos a texto completo, con criterio. *(Registro en `documentacion/slr/elegibilidad/registro.csv`, enmienda E2.)*
6. Incluidos, con la clase de aporte.

La primera caja no se reabre porque apareció un paper suelto. Si aparece, se anota en la caja suplementaria o se deja fuera.

### Informes no recuperados

Decisión de los autores, 2026-10-18, después de la extracción del núcleo: los informes de los lotes 1 y 2 que siguen sin PDF usable no frenan el diseño de los artefactos. Entran en la caja de informes no recuperados. No se excluyen y no se cuentan como leídos.

Sin PDF: `2MRU8ERV`, `7FIVZKAA`, `6QUAV7DF`, `DE3C9Y5F`, `JV2UC4TQ`, `NS7ULEKG`, `QLU22X7R`, `3J75RDXS`, `BPSZQHJ9`.

`T7P48XJA` no entra en la caja de no recuperados. Los autores corrigieron el adjunto: el registro queda con el PDF de Brondolin. La ficha de extracción sigue sin hacerse. No se lee para escribir reglas.

*(Estado al 2026-11-14 y cambios de procedimiento: enmiendas E2 y E4, §15. `NS7ULEKG` tiene hoy PDF en Zotero y `T7P48XJA` se evaluó a texto completo.)*

El lote 3 no se lee para cerrar esta caja. Que la mayoría de sus PDF esté ya en Zotero no los incluye ni los convierte en reglas. La caja de incluidos a texto completo sigue abierta: 41 fichas alimentan el diseño; no son el recuento final de inclusión.

## 12. Línea de auditoría

| Campo | Valor |
|---|---|
| Fecha de registro | 2026-10-18 |
| Quién ejecutó la búsqueda | Los autores. La marca de tiempo del historial de Scopus se copia aquí si difiere de esta fecha. |
| Cadena | La de la sección 4.1, tal como Scopus la reescribió |
| Límites | Inglés; `PUBYEAR > 2019 AND PUBYEAR < 2028` |
| Total del booleano | 335 |
| Filtro de tipo de documento | Aplicado. `EXCLUDE ( DOCTYPE , "cr" )` : 61 Conference review. `EXCLUDE ( DOCTYPE , "le" )` : 1 Letter. Total resultante: 273. En el historial de Scopus los dos `EXCLUDE` aparecen unidos por `OR`; el conteo 335 − 61 − 1 = 273 muestra que ambos se aplicaron. |
| Archivo RIS | `scopus_slr_p2_congelado_20261018.ris`, 273 registros, descargado el 2026-10-18. Casillas: Citation information, Bibliographical information, Abstract & keywords. Sin Funding details ni References. |
| Biblioteca de trabajo | Grupo de Zotero `Tesis-Timbi-Chuqui` (groupID 6718873), colección `01-identificacion-scopus` (key `H2KMHFAC`). Verificada después de corregir el sync: 273 ítems. Una primera importación duplicada (546) fue descartada por los autores y no es el corpus. |
| Muestra de validación | 31 registros: 15 de la página 1 y 16 de la página 9, orden de relevancia. 7 útiles, 8 de frontera operacional, 16 de ruido excluible. |
| Piloto 1 | 564. Sustituido. No es el corpus. |

El archivo RIS es el corpus. Una búsqueda repetida que devuelva otro número no lo reemplaza. Dentro de los 273 hay un par de mismo título y mismos autores con DOI distintos: 10.1109/EESPE63401.2025.10987500 (clave `ADS6R3UM`) y 10.1109/ICCSIE65832.2025.00113 (clave `3H8C7T6Z`). No se fusionaron. Si son el mismo estudio, se decide con CE7 en el cribado.

## 13. Manejo del corpus en Zotero

Zotero es el registro bibliográfico. Este protocolo no autoriza a borrar ítems del conjunto identificado.

1. Seleccionar la biblioteca de grupo `Tesis-Timbi-Chuqui` antes de importar. Si la biblioteca activa es "My Library", el corpus no queda compartido.
2. La colección congelada es `01-identificacion-scopus`. No se vacía durante el cribado.
3. El RIS ya está importado. El número de ítems coincide con el total posterior al filtro de tipo de documento: 273.
4. La interfaz de Zotero no permitió etiquetar los 273 en bloque. La colección es el conjunto de partida. Las decisiones de cribado se registran en `documentacion/slr/`, no se sacan ítems de la colección. Si más adelante se etiquetan, las etiquetas son `screen-include-ta`, `screen-exclude-ta`, `screen-include-ft`, `screen-exclude-ft` y `ce-CE1` … `ce-CE7`.
5. Los duplicados se marcan. No se fusionan ni se eliminan hasta que los dos autores confirmen que son el mismo estudio.
6. No se descargan PDF de los 273 antes del cribado de título y abstract. El PDF se busca para los que superen esa etapa.
7. Las referencias citadas dentro de cada paper no se importan en esta carga. No hay bola de nieve (§8.2).

## 14. Qué no afirma este protocolo

- No afirma que 335 sea el número óptimo de una revisión. Es el número que devolvió la cadena congelada.
- No afirma que los 7 estudios útiles de la muestra estén incluidos.
- No afirma que la ausencia de Kepler en Scopus sea una pérdida. Es una consecuencia esperada de fijar la población en microservicios.
- No autoriza a convertir una táctica operacional en regla de refactorización arquitectónica.

## 15. Enmiendas

La revisión no se inscribió en un registro público (PRISMA 2020, ítem 24a). Este protocolo, con su
historial en el repositorio, es el registro. Cada enmienda lleva fecha y motivo, y no borra el texto que
modifica (PRISMA 2020, ítem 24c). Responden de este protocolo y de su aplicación los dos autores.

| Id | Fecha | Qué cambia | Dónde se documenta |
|---|---|---|---|
| E0 | 2026-11-11 | Se renuncia a la bola de nieve hacia atrás prevista (§8.2) | §8.2 |
| E1 | 2026-11-14 | Segundo cribado independiente de los 273 registros, con kappa | `documentacion/slr/segundoCribado/protocolo.md`; `documentacion/slr/registro/` |
| E2 | 2026-11-14 | Elegibilidad a texto completo con motivo para cada informe | `documentacion/slr/elegibilidad/` |
| E3 | 2026-11-14 | Evaluación de la calidad de los incluidos con un instrumento a priori | `documentacion/slr/calidad/instrumento.md` |
| E4 | 2026-11-14 | Tratamiento de los 67 registros operacionales (lote 3) | Esta sección; `documentacion/slr/elegibilidad/` |
| E4.3-bis | 2026-11-14 | Aclaración de la frontera «edge de un solo nivel» de E4.3, posterior a la lectura, por aplicación desigual entre lotes | Esta sección (E4.3-bis); `documentacion/slr/elegibilidad/armonizacion.csv` |
| E5 | 2026-11-14 | Bola de nieve y búsqueda suplementaria como refuerzo acotado | `documentacion/slr/bolaDeNieve/`; `documentacion/slr/busquedaSuplementaria/` |
| E6 | 2026-11-14 | Método de síntesis declarado y asignación de los estudios a RQ1–RQ3 | `documentacion/slr/sintesis/metodo.md` |

**Motivo común de E1–E6.** Una auditoría metodológica de la revisión, hecha el 2026-11-14 contra
PRISMA 2020, Kitchenham y Charters (2007) y Wohlin (2014), encontró que el cribado tuvo un solo revisor
en el 89 % de los registros, que 114 de las 155 exclusiones no conservan su código, que la etapa de texto
completo no registró decisiones de elegibilidad, que los 67 registros operacionales no tenían estado
PRISMA, y que faltaban la evaluación de calidad y el método de síntesis. Todas estas enmiendas son
posteriores a conocer los resultados de la extracción, y así se declara.

**Alcance común.** La revisión se refuerza sobre el corpus y los textos ya disponibles: los PDF
registrados en Zotero y las versiones de acceso abierto legítimas. No se abre ninguna tarea que dependa
de conseguir artículos de pago, ni se solicitan textos a los autores o por préstamo interbibliotecario.

### E1. Segundo cribado independiente con kappa

Modifica §9.2 («No se calcula un kappa decorativo»).

1. Los 273 registros se criban por segunda vez, a ciegas respecto del primer cribado, con los mismos
   paquetes y criterios. El procedimiento y el análisis se inscribieron antes de ejecutarlo en
   `documentacion/slr/segundoCribado/protocolo.md`.
2. El primer cribado se reconstruyó registro a registro en
   `documentacion/slr/registro/decisionesPrimerCribado.csv`: decisión final para los 273, código de
   exclusión para los 41 cuyo código consta en las notas de cribado, y «no registrado» para los 114
   restantes. Los códigos que faltan no se completan por deducción.
3. El acuerdo se calcula con `documentacion/slr/segundoCribado/kappa.py`: tabla 2×2, kappa de Cohen con
   intervalo de confianza del 95 % por remuestreo, acuerdo observado, positivo y negativo, PABAK, kappa por
   paquete y acuerdo de código entre las exclusiones compartidas.
4. **Adjudicación.** Cada discrepancia la resuelven los dos autores por consenso, con el resumen delante
   y, si hace falta, el texto completo. El guion genera `documentacion/slr/segundoCribado/discrepancias.md`
   con una entrada por discrepancia y los campos de resolución vacíos; los autores los rellenan con la
   decisión, el criterio y el motivo. Revisan además la muestra del 10 % de los acuerdos que el guion
   genera en `muestraAcuerdos.md`. Un registro que la adjudicación hace pasar entra a la elegibilidad a
   texto completo (E2) como cualquier otro.
5. **Declaración de los revisores.** El informe de la revisión declara quién hizo cada cribado (las dos
   ramas de la calibración, el cribado por lotes, su verificación y el segundo cribado), si trabajaron de
   forma independiente y si se usó alguna herramienta de apoyo y con qué papel (PRISMA 2020, ítem 8). Los
   documentos actuales del primer cribado no lo registran.

### E2. Elegibilidad a texto completo con motivo

Modifica la práctica registrada en `documentacion/slr/protocoloExtraccion.md:3` («Esta etapa no reabre
esas decisiones»). Pasar el título y el resumen no incluye un estudio: la etapa de texto completo aplica
otra vez CI1–CI5 y CE1–CE7 con la información del texto.

1. Cada informe que pasó el título y el resumen tiene un destino en
   `documentacion/slr/elegibilidad/registro.csv`: incluido, excluido a texto completo (con criterio,
   página y frase del PDF), no recuperado (con motivo) o duplicado de otro informe (CE7).
2. Las 41 fichas admitidas reciben su decisión de elegibilidad explícita. Las que la auditoría señala
   como posibles exclusiones (columna `criterio_candidato` del registro) se deciden con el PDF delante.
3. **Quién.** Cada decisión se registra con su criterio, la página y la frase del texto que la sostiene.
   Toda exclusión a texto completo la confirman los dos autores.
4. **CE7.** Los informes del mismo estudio se identifican y se conserva el más completo; el otro queda en
   el corpus marcado como duplicado. Se deciden así los pares `SGGNRE7P`/`2ELB7TYN` (DRACeo y PISCO) y
   `LMZZLYG5`/`RLKRDDYE`.
5. **No recuperados.** Un informe sin PDF en Zotero se busca en versiones de acceso abierto legítimas
   (repositorio institucional, servidor de preprints, versión abierta del editor). Si se localiza, se
   evalúa sobre esa versión y se declara que no es la publicada. Si no, queda como no recuperado, con su
   motivo.
6. **Estado al 2026-11-14.** `NS7ULEKG` tiene PDF en Zotero y sale de la caja de no recuperados.
   `T7P48XJA`, `KGNC2NVS`, `SMADXT43`, `2PLYRDJJ` y `NS7ULEKG` se evaluaron a texto completo; la decisión
   propuesta (los cinco, incluidos) está en el registro, pendiente de la confirmación de los autores
   (punto 3).

### E3. Evaluación de la calidad

Añade una etapa que el protocolo no tenía.

1. El instrumento está en `documentacion/slr/calidad/instrumento.md` y se inscribió antes de aplicarlo a
   ningún estudio. Un piloto sobre seis estudios de tipos distintos permitió un solo ajuste de redacción,
   registrado en `documentacion/slr/calidad/piloto.md`.
2. Se aplica a todos los incluidos con texto disponible (las 41 fichas admitidas lo tienen, y los
   incluidos que añada E2 o E4 también). Cada estudio se evalúa una vez, con la página que sostiene cada
   juicio. Una muestra aleatoria del 20 % de los incluidos (semilla 20261114) se evalúa por segunda vez
   de forma independiente, sin ver la primera evaluación, para informar el acuerdo por ítem y por banda;
   las diferencias las concilian los autores.
3. La calidad no es un criterio de exclusión. Se usa como columna de la tabla de características, como
   moderador en el análisis de sensibilidad y como componente de la confianza de cada hallazgo.

### E4. Tratamiento de los registros operacionales (lote 3)

Modifica la decisión de §11 («El lote 3 no se lee para cerrar esta caja»). Los 67 registros del lote 3
pasaron el cribado de título y resumen y no tenían estado PRISMA. Se leen y se clasifican con el mismo
procedimiento que los demás.

1. **Con texto.** Los que tienen PDF en Zotero o una versión abierta localizada (42 al 2026-11-14) se
   evalúan a texto completo con E2. Los incluidos reciben una ficha ligera (subtipo operacional, fuente de
   la energía —medida, modelo o simulación—, si modela la comunicación y la energía de red, relación con
   las reglas de la tesis y decisión de elegibilidad) o la ficha completa si su clase no es operacional.
2. **Sin texto.** Los demás (25 al 2026-11-14) se registran como informes no recuperados. Además se
   clasifican por título y resumen, y esa clasificación se declara como tal: no se usa como evidencia
   leída ni sostiene ninguna afirmación del catálogo o de las guardas.
3. **Regla de aplicación de CE3 y CE4.** En el texto completo: (a) el estudio cuyo aporte principal es
   decidir dónde se ejecutan los servicios entre niveles del continuo edge-fog-cloud (placement,
   offloading, scheduling o enrutamiento entre niveles), sin una decisión sobre el diseño del
   microservicio y sin un aporte de medición, se excluye por CE4; (b) el estudio de microservicios cuyo
   aporte es una táctica operacional dentro de un clúster o un edge genérico (autoscaling, réplicas,
   scale-to-zero, DVFS como política, consolidación, desplazamiento por carbono, scheduling en el clúster)
   se incluye con la clase «táctica operacional», como dicen la salvedad de CE3 y §9.5; (c) un estudio
   que aporta una métrica o un método de medición a nivel de servicio o contenedor entra por CI4 aunque
   su caso de uso sea de placement. La regla se fija antes de leer los textos del lote 3.
4. Los registros del lote 3 que se reclasificaron al leerlos (`KGNC2NVS`, `SMADXT43`, `2PLYRDJJ`) tienen
   su decisión y su ficha según E2.

### E4.3-bis. Aclaración de la frontera «edge de un solo nivel»

**Fecha:** 2026-11-14. **Posterior a la lectura:** se redacta después de leer a texto completo los
registros operacionales del lote 3 y de releer los 46 incluidos, y así se declara.

**Motivo.** Los lotes aplicaron E4.3 de forma desigual a un mismo tipo de estudio: el lote 3-A excluyó
por CE4 `44ZIKGIP` (migración de microservicios entre servidores edge de un mismo nivel) y el lote 3-B
incluyó por E4.3(b) cuatro estudios análogos (`ETCED4GD`, `LMZZLYG5`, `NWDYEGS9`, `R3BKH983`), anotando
en cada uno la duda. La regla E4.3 dice «entre niveles» en (a) y «edge genérico» en (b), pero no dice
cómo tratar una red de sitios edge geodistribuidos de un mismo nivel. La aclaración no cambia CE3, CE4
ni E4.3: fija cómo se leen esas dos expresiones para que todos los lotes decidan igual.

1. **Entra como táctica operacional (E4.3 b):** la decisión tomada dentro de una red de sitios edge de un
   **mismo** nivel, o dentro de un clúster o un centro de datos, cuando la energía (o el carbono) es
   objetivo o restricción explícita de la decisión y lo que se despliega son microservicios. Es la lectura
   coherente con la regla que los autores confirmaron en la calibración del cribado: «Un scheduling
   energético cuyo objeto son los microservicios en un clúster o edge genérico sigue entrando como táctica
   operacional» (`documentacion/slr/cribadoMuestra30.md:74`; `ola1-A.md:6` y `ola1-B.md:6`). El
   desplazamiento por carbono entre centros de datos o regiones de nube, que E4.3(b) ya nombra, sigue
   en esta clase.
2. **Sale por CE4 (E4.3 a):** la decisión que reparte **entre** niveles (dispositivo–edge, edge–fog,
   edge–nube o el continuo), o aquella en que la energía es solo la del dispositivo del usuario o una
   métrica de resultado que no es objetivo ni restricción de la decisión.
3. E4.3(c) no cambia: un estudio que aporta una métrica o un método de medición a nivel de servicio o
   contenedor entra por CI4 aunque su caso de uso sea de colocación.
4. Salir de CE4 por esta aclaración no incluye por sí mismo: el estudio sigue sometido a CI1–CI5 y al
   resto de criterios de exclusión.

**Casos revisados con el PDF y decisión antes y después** (detalle, página y frase en
`documentacion/slr/elegibilidad/armonizacion.csv`; todas son decisiones propuestas, pendientes de la
confirmación de los autores según E2.3):

| Clave | Antes (lote) | Después | Motivo |
|---|---|---|---|
| `44ZIKGIP` | Excluido, CE4 (3-A) | **Incluido**, táctica operacional | Migración entre cinco servidores edge de un nivel; la energía del sistema es objetivo (PDF p. 3–6) |
| `9TQAQMH2` | Excluido, CE4 (3-A) | Excluido, CE4 | Energía solo del dispositivo IoT; descarga dispositivo–edge (PDF p. 3, 5) |
| `XSG6X6PF` | Excluido, CE4 (3-C) | **Excluido, no-CI3** | Sale de CE4 (nodos edge de un nivel, energía objetivo), pero cada «microservicio» es una tarea independiente que se ejecuta y libera recursos (PDF p. 3–4) |
| `EFV85Q5F` | Excluido, CE4 (3-A) | Excluido, CE4 | Selección de clúster en el continuo nube–edge (PDF p. 3–4) |
| `9EPN65BA` | Excluido, CE4 (3-A) | Excluido, CE4 | Colocación edge–nube; la energía es métrica de resultado (PDF p. 1–2) |
| `ETCED4GD` | Incluido (3-B) | Incluido | Federación fog de un nivel; energía de los nodos como objetivo (PDF p. 2, 10) |
| `LMZZLYG5` | Incluido (3-B) | Incluido | Red edge de un nivel; energía como restricción explícita (PDF p. 6–7) |
| `NWDYEGS9` | Incluido (3-B) | Incluido | Red MEC de un nivel; energía como objetivo conjunto (PDF p. 1, 10) |
| `R3BKH983` | Incluido (3-B) | Incluido | Red edge de un nivel; energía del sistema como objetivo (PDF p. 3, 12) |
| `CENJINRU` | Incluido (3-A) | **Excluido, CE4** | Asigna servicios a nodos y dispositivos del continuo edge–nube junto con la frecuencia (PDF p. 2–3) |
| `ELY9YAAQ` | Incluido (B) | Incluido, por E4.3(c) | No es una decisión de colocación sino un método de estimación; frontera anotada: la energía es por componente de infraestructura (PDF p. 2, 7) |

No se releyeron, porque sus notas de lote ya sitúan la decisión entre niveles, las demás exclusiones por
CE4 (`66LCBKFT`, `8CFAWE9Z`, `HAEV9RZI`, `QWHKM7JW`, `SH73UQ4Z`, `TTWQS6RY`, `NBVND9N9`, y las revisiones
`87P7XUS6` y `WAFLHJ86`), ni las inclusiones que sus notas sitúan en un clúster, un centro de datos o
una red de un mismo nivel (`3E8M7XQT`, `BDEJJIN8`, `F7QU7NSA`, `KEFHR37J`, `SENWCA8L`, `SXLVYU7M`,
`ZDJ9Z26V`, `2PLYRDJJ`). `ZI97FKET` desplaza réplicas entre instancias locales y de nube dentro de un
clúster híbrido: se mantiene como desplazamiento por energía renovable, pero si los autores consideran
que lo local y la nube son niveles distintos, le corresponde (a).

### E5. Bola de nieve y búsqueda suplementaria

Modifica §8.2 (enmienda E0) y concreta §8.3.

1. Se hace una bola de nieve de un nivel, hacia atrás y hacia adelante, desde los estudios incluidos, y
   una búsqueda suplementaria acotada. Es un refuerzo de la búsqueda canónica, no una búsqueda
   exhaustiva: un nivel, fuentes bibliográficas abiertas, y texto completo solo cuando hay una versión
   abierta.
2. Su protocolo, sus datos y sus resultados se documentan en `documentacion/slr/bolaDeNieve/` y
   `documentacion/slr/busquedaSuplementaria/`. Lo que se identifique por estas vías va a la caja PRISMA de
   identificación por otros métodos, con su propio número, y no se suma a los 273 de Scopus.

### E6. Método de síntesis

Concreta §10 y §11.6.

1. La síntesis es temática, con presentación narrativa estructurada y tabular, sin combinación de
   efectos. Los pasos están en `documentacion/slr/sintesis/metodo.md`.
2. Cada estudio incluido se asigna a RQ1, RQ2 y RQ3 con una regla explícita; la asignación repone el
   campo «Preguntas que informa» de §10, que el formulario real omitió.
3. La selección de estudios para la tabla de síntesis del capítulo sigue una regla declarada en ese
   documento, no una elección caso a caso.
4. Lo que la síntesis cite sin pertenecer a los estudios incluidos (corpus normativo, estudios
   identificados por otros métodos) se identifica como tal.

### Pasos que dependen de una acción futura de los autores

Estado actualizado el 2026-11-14 al cerrar la integración de las otras fuentes. Ninguno de estos pasos
consta como hecho por los autores. Lista ordenada, con el número de casos, en
`documentacion/slr/README.md` §4.

| Paso | Registro preparado | Estado al 2026-11-14 |
|---|---|---|
| Adjudicar las discrepancias del segundo cribado y revisar la muestra de acuerdos | `segundoCribado/discrepancias.md`, `segundoCribado/muestraAcuerdos.md` (los genera `kappa.py`) | Pendiente: 19 discrepancias y 26 acuerdos de muestra (kappa 0,859; `segundoCribado/resultados.md`) |
| Adjudicar las discrepancias del cribado de los candidatos de la bola de nieve y de la búsqueda suplementaria | `bolaDeNieve/acuerdoCribado.md`, `busquedaSuplementaria/acuerdoCribado.md` (los genera `kappaCandidatos.py`) | Pendiente: 5 (kappa 0,863) y 15 (kappa 0,818); sin muestra de acuerdos generada |
| Decidir si la ruta S-L de la búsqueda suplementaria entra en la caja PRISMA | `busquedaSuplementaria/protocolo.md` §2; `sintesis/contabilidadPrisma.md` §3 | Pendiente; afecta a 2 incluidos (`BS088`, `BS155`) |
| Declarar quién cribó, verificó y extrajo, y si hubo herramientas de apoyo | Informe de la revisión | Pendiente |
| Confirmar las decisiones de elegibilidad a texto completo y decidir los candidatos a exclusión | `elegibilidad/registro.csv`, `elegibilidad/confirmacionesPendientes.md` | Pendiente: 34 exclusiones, 1 duplicado, 7 decisiones dudosas (§4) y 49 inclusiones, todas propuestas |
| Confirmar la elegibilidad de los evaluados por otros métodos | `bolaDeNieve/elegibilidad-1.csv`, `busquedaSuplementaria/elegibilidad-{1,2}.csv` | Pendiente: 18 decisiones (7 inclusiones, 11 exclusiones) |
| Conciliar las diferencias de la muestra de calidad evaluada dos veces | `calidad/evaluaciones/`, `calidad/segundaEvaluacion/`, `calidad/acuerdo.md`, `calidad/conciliacion.md` | Pendiente: 16 discrepancias de ítem en 10 estudios |
| Decidir las reglas de aplicación de la calidad, en particular R4 y R5 | `calidad/reglasDeAplicacion.md` | Pendiente; ninguna regla cambia hoy una banda |
| Leer y clasificar los 42 registros del lote 3 con texto | `elegibilidad/registro.csv`, `elegibilidad/lote3-{A,B,C}.csv` | Hecho como propuesta: los 42 tienen destino; 16 incluidos (los 13 operacionales nuevos, con ficha ligera y evaluación de calidad, y `KGNC2NVS`, `SMADXT43` y `2PLYRDJJ`), 24 excluidos y 2 no recuperados (`Y5RZUE4D`, `B9IF5KY2`, por un control de acceso que no se eludió). Pendiente de la confirmación de los autores (fila de elegibilidad) |
| Evaluar la calidad de los incluidos que no la tenían | `calidad/evaluaciones/`, `calidad/resumen.md` | Hecho: los 13 operacionales del lote 3 y los 7 incluidos por otros métodos (`calidad/resumen.md` §7), una sola evaluación |
| Completar la caja PRISMA de identificación por otros métodos | `sintesis/contabilidadPrisma.md` §3; `sintesis/contarOtrasFuentes.py` | Hecho: 7 incluidos por otros métodos; total 56 (escenario i) o 66 (ii), 54 o 64 sin la ruta S-L |
| Abrir a mano las versiones abiertas cuya descarga automática se rechazó | `elegibilidad/README.md` §5; `bolaDeNieve/textoCompleto.md`; `busquedaSuplementaria/textoCompleto.md` | Pendiente: 3 del corpus y 25 de las otras vías |
