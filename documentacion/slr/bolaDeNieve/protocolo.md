# Protocolo de la bola de nieve (búsqueda de citas)

**Estado:** inscrito el 2026-11-14, antes de ejecutar ninguna consulta de citas. Lo que se cambie después se registra como enmienda fechada al final de este archivo.
**Relación con el protocolo principal:** amplía la identificación por «otros métodos» (PRISMA 2020, columna derecha; PRISMA-S ítem 5). No modifica la cadena congelada (§4.1 de `documentacion/protocoloRevisionSistematica.md`), ni el corpus de 273, ni la caja de Scopus. Revierte, para esta caja, la decisión de no hacer bola de nieve (§8.2 de ese protocolo); esa reversión es una enmienda que los autores deben registrar en el protocolo principal.
**Guía de método:** Wohlin (2014), doi:10.1145/2601248.2601268, con la variante de búsqueda híbrida de Mourão et al. (2020), doi:10.1016/j.infsof.2020.106294, y Wohlin et al. (2022), doi:10.1016/j.infsof.2022.106908.

## 1. Conjunto semilla

1. Las 41 fichas admitidas a texto completo (`documentacion/slr/extraccion/`, una por clave). La lista de claves y DOI se toma de `documentacion/mejora/analisis/revision/inc41.json` y el guion comprueba que coincide con las 41 fichas.
2. No son semilla los 67 registros del lote 3 ni los 9 informes no recuperados: no se evaluaron a texto completo. Si la elegibilidad a texto completo cambia el conjunto de incluidos, los estudios nuevos requerirían su propia bola de nieve de un nivel, fuera de este protocolo; los que salgan no invalidan a sus candidatos, que se criban por sus propios méritos.
3. Las revisiones incluidas entre los 41 (Araujo 2024, Perdigão Batista 2026, Vali 2026 y las demás secundarias) son semilla como cualquier otra. Por eso sus referencias entran por construcción en el nivel 1. Esto se tiene en cuenta en la validación de sensibilidad (`busquedaSuplementaria/protocolo.md` §6).

## 2. Sentido y alcance: un solo nivel

1. **Ambos sentidos en paralelo.** Hacia atrás: la lista de referencias de cada semilla. Hacia adelante: los trabajos que citan a cada semilla.
2. **Un solo nivel**, sobre las 41 semillas. No se itera sobre los candidatos que pasen el cribado.
3. **Límite declarado.** Wohlin (2014) recomienda iterar hasta que no aparezcan estudios nuevos. Aquí no se hace: la bola de nieve es un refuerzo acotado del corpus canónico, no una segunda vía de identificación completa. No hay regla de saturación ni se afirma saturación. Lo que solo se alcanzaría en un segundo nivel queda fuera, y así se declara en los límites de la revisión. Como indicio, `resumen.md` informa cuántos candidatos que pasan el cribado son citados por, o citan a, otros candidatos que pasan (enlaces internos del nivel 1), sin abrir un segundo nivel.
4. Se reporta: semillas, referencias y citas obtenidas por fuente, únicos, duplicados, descartes del prefiltro por regla, cribados y pasan.

## 3. Fuentes de citas

Se consultan todas las que respondan y se toma la **unión**, con la procedencia de cada enlace (fuente, semilla y sentido).

| Fuente | Hacia atrás | Hacia adelante | Acceso |
|---|---|---|---|
| OpenAlex (`api.openalex.org`) | `referenced_works` de la obra | `filter=cites:<id>` | Anónimo. Presupuesto diario compartido por IP sin clave (aviso de la API el 2026-11-14). Peticiones pausadas, cliente genérico. |
| Crossref (`api.crossref.org`) | `reference` depositada por la editorial | No ofrece | Anónimo. |
| Semantic Scholar Graph API | `/paper/DOI:<doi>/references` | `/paper/DOI:<doi>/citations` | Anónimo, con límite de frecuencia compartido; pausa ≥ 1,2 s y reintento con espera ante 429. |
| OpenCitations Index v2 (`api.opencitations.net`) | `/references/doi:<doi>` | `/citations/doi:<doi>` | Anónimo. |

- Prueba de disponibilidad hecha el 2026-11-14, antes de inscribir este protocolo, con una sola semilla: las cuatro fuentes respondieron 200. OpenAlex aceptó una petición con `cursor=*` sin clave; si al paginar exige clave o agota el presupuesto, se declara y se completa con las otras tres.
- Ninguna petición lleva nombre, correo ni proyecto. Cliente: `generic-research-client/1.0`.
- **Fecha de consulta:** 2026-11-14. Las respuestas crudas se guardan en `datos/` tal como llegaron (JSON), una por semilla, fuente y sentido.

## 4. Unidad de identificación y deduplicación

1. **Unidad:** la obra. Clave: DOI normalizado (minúsculas, sin `https://doi.org/`). Sin DOI: identificador de la fuente (OpenAlex `W…`, Semantic Scholar `paperId`) y, si se resuelve después a DOI, se fusiona.
2. Referencias de Crossref sin DOI (cadena `unstructured`): se conservan como texto y se les aplica el prefiltro léxico de §5 sobre la propia cadena; las que lo superan se intentan resolver a una obra.
3. **Contra el corpus.** Primero por DOI contra los 273 registros del RIS congelado (`scopus_slr_p2_congelado_20261018.ris`). Después por título normalizado (minúsculas, solo alfanuméricos) con coincidencia exacta o razón de similitud ≥ 0,93 (`difflib.SequenceMatcher`) y año a ±1, para capturar el mismo estudio con otro DOI o sin DOI. Los casos entre 0,85 y 0,93 se revisan a mano y se anotan.
4. **Contra los 335.** Los 62 registros retirados antes del cribado son 61 volúmenes de actas (Conference review) y 1 carta. No están en el RIS, así que no se pueden cotejar uno a uno sin Scopus. Cualquier candidato que sea un volumen de actas o una carta sale por el prefiltro de tipo (§5, P2). El residuo se declara.
5. **Entre candidatos:** por DOI y por título normalizado, entre semillas, sentidos y fuentes. Un candidato que llega por varias vías se cuenta una vez y conserva todas sus procedencias.
6. Las 41 semillas no son candidatos de sí mismas.

## 5. Prefiltro reproducible

El prefiltro es estricto a propósito: el número de candidatos que se criban a mano debe quedar en pocos cientos. Se aplica por guion, en este orden, a los candidatos únicos que no son duplicados del corpus. Cada descarte guarda su código.

| Código | Regla | Por qué es reproducible y conservadora |
|---|---|---|
| P1 | Año de publicación de 2020 a 2027 (equivale a `PUBYEAR > 2019 AND PUBYEAR < 2028` de la cadena congelada). Sin año en ninguna fuente: pasa a la regla siguiente. | Es el CI5 del protocolo aplicado a un campo bibliográfico. |
| P2 | Tipo de documento: pasan artículo de revista, artículo de conferencia, capítulo de libro y artículo de revisión. Salen: volumen o libro completo, tesis, conjunto de datos, editorial, carta, errata, paratexto, informe, norma. Los preprints solo pasan si se localiza su versión arbitrada (campo `journal_ref` o DOI editorial, o la misma obra en OpenAlex o Crossref con tipo arbitrado); si no, salen con el código P2-preprint y se listan aparte. Sin tipo en ninguna fuente: pasa. | Es el CI1 y el CE1 sobre un campo bibliográfico. La lista de preprints se conserva porque alguno puede publicarse después. |
| P3 | Idioma: pasa si la fuente dice inglés o no dice nada. | CI2. |
| P4 | Términos mínimos en título más resumen: al menos un término de población (`microservic*`, `micro-servic*`) **y** al menos un término de ancla verde (`energ*`, `power consum*`, `power-aware`, `power usage`, `power efficien*`, `carbon`, `green`, `sustainab*`, `emission*`, `watt*`, `joule*`). Si ninguna fuente da resumen, basta con que el **título** contenga un término de cualquiera de las dos facetas para pasar al cribado manual, marcado «sin resumen». | Es la condición léxica necesaria de CI3 (sin microservicio en título y resumen el registro es no-CI3) y de CI4 frente a CE6 (sin energía ni carbono es CE6). Es más laxa que la cadena congelada: no exige la tercera faceta ni la proximidad de `sustainab*`. |

- **Regla de volumen, fijada de antemano.** Si después de P4 quedan más de 400 candidatos, se aplica P5: el término de ancla verde debe ser uno de los de la faceta verde de la cadena congelada (`energy consumption`, `energy efficiency`, `energy-efficient`, `energy efficient`, `power consumption`, `energy-aware`, `power-aware`, `carbon-aware`, `carbon intensity`, `carbon footprint`, `software carbon`, `green software`, `green computing`, `greenability`) o `sustainab*` a tres palabras o menos de `microservic*`. Si quedan 400 o menos, P5 no se aplica. En ambos casos se informa cuántos registros salen por cada regla.
- El resumen se toma, por orden, de OpenAlex (`abstract_inverted_index`), Semantic Scholar y Crossref. Se anota de qué fuente salió.
- El prefiltro no decide la inclusión. Solo descarta lo que no podría cumplir CI1, CI2, CI3, CI4 o CI5 por su propio registro bibliográfico.

## 6. Cribado de título y resumen

1. Mismos criterios CI1–CI5 y CE1–CE7, no-CI3 y no-CI4 de `documentacion/protocoloRevisionSistematica.md` §6–7, y las tres reglas confirmadas el 2026-10-18 (§9.2), con las instrucciones de `documentacion/slr/ola1-A.md`.
2. Formato del registro: `| id | clave | decisión | criterio | clase | evidencia | nota |`, con el DOI como clave (o el identificador de la fuente si no hay DOI). `evidencia` es una frase copiada del resumen. `clase`: arquitectónica, mixta, medición, operacional, plataforma o revisión, para los que pasan.
3. Decisiones: `incluir`, `excluir` o `frontera`. La frontera pasa a texto completo.
4. Primer cribado en `cribado.md`. Se prepara un paquete ciego (`paqueteCandidatos.md`: título, año, autores, DOI y resumen, con las instrucciones de `ola1-A.md` y sin decisiones) para un segundo cribado independiente. Hasta que exista ese segundo cribado y su adjudicación, las decisiones de `cribado.md` son provisionales y se marcan así.
5. Ni la sede ni el número de citas deciden. Un estudio operacional no se excluye por no ser refactorización (§9.5 del protocolo principal).

## 7. Texto completo

1. Solo versiones abiertas legales: la URL de acceso abierto que informan OpenAlex o Semantic Scholar (Unpaywall), arXiv, HAL, repositorios institucionales y páginas de autor. No se eluden muros de pago ni se usan sitios no autorizados.
2. Las copias se guardan en `material-local/slr-candidatos/<id>/`, que no se versiona.
3. Un candidato que pasa el cribado y no tiene versión abierta se registra como **«identificado, no recuperado»**, con su motivo (por ejemplo, «sin versión abierta localizada el 2026-11-14»). No se pide a los autores ni a la biblioteca y no bloquea nada. En PRISMA 2020 es un informe no recuperado de la caja de otros métodos.
4. No se añade nada a Zotero. Se genera `candidatosParaZotero.bib` para importar después.
5. La elegibilidad a texto completo de estos candidatos no forma parte de este protocolo.

## 8. Contabilidad

`resumen.md` deja las cifras para la caja «búsqueda de citas» de PRISMA 2020: semillas, enlaces obtenidos por fuente y sentido, únicos, duplicados del corpus, duplicados internos, descartes del prefiltro por código, cribados, excluidos por criterio, pasan a texto completo, recuperados en versión abierta e identificados no recuperados.

## 9. Reproducibilidad

- Guiones en `guiones/`, solo con la biblioteca estándar de Python 3, con fecha y parámetros en la cabecera, y que leen sus entradas por argumento.
- Las respuestas de las API se guardan sin modificar. Las tablas derivadas se regeneran desde ellas.
- Las bases cambian: una reejecución en otra fecha puede devolver otras cifras. El registro de esta caja son los datos del 2026-11-14, no una reejecución posterior.

## 10. Enmiendas

Ninguna a la fecha de inscripción.
