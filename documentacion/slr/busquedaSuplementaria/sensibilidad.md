# Validación de sensibilidad de la cadena canónica

**Fecha:** 2026-11-14. **Protocolo:** `protocolo.md` §6, inscrito antes de calcular (commit `baa42ee`).
**Responde a:** auditoría 13, §5.2 y acción a9. Sustituye la validación circular con cuatro «estudios indicadores» tomados de la propia muestra del piloto 2.
**Datos:** `datos/qgs_union.json`, `datos/qgs_decisiones.tsv`, `datos/qgs_cribado.md`, `datos/sensibilidad.json`, `datos/sensibilidad_miembros.tsv`. **Guiones:** `guiones/qgs_extraer.py`, `guiones/competidoras_solape.py`, `guiones/sens01_qgs.py`, `guiones/sens02_decisiones_qgs.py`, `guiones/sens03_sensibilidad.py`.

## 1. Conjunto de referencia (cuasi estándar de oro)

**Criterio declarado.** Primarios de estudios secundarios cuyo título nombra microservicios y cuyo objeto es la energía, el carbono o la sostenibilidad ambiental de esos sistemas, publicados de 2024 a 2026, con lista de primarios legible. Lista fijada en el protocolo antes de calcular:

| Revisión | Semilla de la bola de nieve | De dónde sale la lista | Primarios extraídos |
|---|---|---|---:|
| O'Dea, Capuano, Avgeriou y Muccini 2026, arXiv:2608.04070 | no (QGS-E) | 40 referencias marcadas en la lista de referencias, cotejadas 1 a 1 con `final-dataset.csv` de su paquete de replicación (pp. 32–35) | 40 |
| Xiao 2024, arXiv:2407.16706 | no (QGS-E) | §3.5 y columna «Research» de la Tabla 2 (PDF p. 3 y 7) | 22 |
| Araujo et al. 2024, `MP2NQLGA` | sí (QGS-I) | Reconstruida: la revisión no publica tabla de primarios; se tomaron las referencias a estudios de §4–5 y de la introducción (32 de 37 declarados). Indicador más débil | 32 |
| Perdigão Batista et al. 2026, `YIT7ZVC9` | sí (QGS-I) | Lista explícita S1–S25 (PDF p. 17–18) | 25 |
| Vali et al. 2026, `WAFLHJ86` | sí (QGS-I) | Filas de las Tablas 2, 4, 6, 8 y 10 (PDF p. 11, 18, 22, 28 y 34) | 134 |

No apareció durante las búsquedas otra revisión que cumpliera el criterio y tuviera lista de primarios legible, así que no hubo añadidos.

**De primarios a miembros.**

| Paso | Registros |
|---|---:|
| Primarios extraídos (con repeticiones entre revisiones) | 253 |
| Primarios únicos | 230 |
| Publicados de 2020 a 2027 | 203 |
| Miembros: pasan CI3 y CI4 en título y resumen | **37** (QGS-E 26, QGS-I 11) |

La decisión de cada primario se toma de la vía donde ya se cribó con los mismos criterios: el cribado del corpus canónico (pertenece a los 118 que pasaron), la bola de nieve, la búsqueda suplementaria o, si no se había cribado en ninguna, un cribado propio de 137 registros (`datos/qgs_cribado.md`: 134 excluidos, casi todos no-CI3 porque son colocación o planificación en fog y edge sin microservicios; 1 frontera; 2 incluidos). La mayoría de los primarios de Vali et al. no son de microservicios en título y resumen, por eso QGS-I queda pequeño.

Dos miembros son tesis de máster citadas por Xiao 2024 (Dell'Oro 2022; Gebreweld 2023). Cumplen CI3 y CI4 pero no CI1, y ninguna base bibliográfica de artículos las indexaría. Se informa la sensibilidad con ellas y sin ellas.

## 2. Resultados

Canónica = el miembro está entre los 273 registros cribables. Ampliada (identificado) = está en los 273 o lo identificó la bola de nieve o la búsqueda suplementaria, en cualquier estado. Ampliada (llega al cribado) = está en los 273 o superó el prefiltro en alguna de las dos vías. Intervalo de Wilson al 95 %.

| Conjunto | n | Canónica | Ampliada, identificado | Ampliada, llega al cribado |
|---|---:|---|---|---|
| **QGS-E** (revisiones que no son semilla): medida principal | 26 | 19/26 = **73,1 %** [53,9–86,3] | 24/26 = **92,3 %** [75,9–97,9] | 23/26 = 88,5 % [71,0–96,0] |
| QGS-E sin tesis | 24 | 19/24 = 79,2 % [59,5–90,8] | 24/24 = 100 % [86,2–100] | 23/24 = 95,8 % [79,8–99,3] |
| QGS-I (solo revisiones semilla) | 11 | 7/11 = 63,6 % [35,4–84,8] | 11/11 = 100 % [74,1–100] | 11/11 = 100 % [74,1–100] |
| Total | 37 | 26/37 = **70,3 %** [54,2–82,5] | 35/37 = **94,6 %** [82,3–98,5] | 34/37 = 91,9 % [78,7–97,2] |
| Total sin tesis | 35 | 26/35 = 74,3 % [57,9–85,8] | 35/35 = 100 % [90,1–100] | 34/35 = 97,1 % [85,5–99,5] |

**Advertencia de circularidad.** La bola de nieve hacia atrás recupera por construcción los primarios de las revisiones que son semilla, así que el 100 % de QGS-I en el conjunto ampliado no mide nada. La cifra que vale para el conjunto ampliado es la de QGS-E. Aun en QGS-E hay dependencia parcial: varios primarios de O'Dea 2026 también los citan nuestras semillas, que es exactamente el mecanismo por el que la bola de nieve complementa a la cadena.

## 3. Los 11 miembros ausentes de los 273

| DOI | Año | Partición | Revisiones | Cómo lo alcanza el conjunto ampliado | Facetas P, V, L en título y resumen |
|---|---:|---|---|---|---|
| 10.1109/tnsm.2024.3497155 | 2024 | E | O'Dea | búsqueda suplementaria, ruta S-L (BS112, incluir) | P V, sin L |
| 10.1007/s10723-024-09789-9 | 2024 | E | O'Dea | bola de nieve (BN044, incluir) | P V en el título; sin resumen abierto |
| 10.1109/ic2e59103.2023.00011 | 2023 | E | O'Dea, Perdigão | identificado por la bola de nieve, retirado por P4 (no dice «microservice»); frontera en el cribado propio | solo L |
| 10.1145/3412841.3441888 | 2021 | E | Araujo, O'Dea, Perdigão, Xiao | bola de nieve (BN091, frontera) | P V, sin L |
| 10.1007/978-3-031-07472-1_6 | 2022 | E | O'Dea, Perdigão | bola de nieve (BN006, frontera) | sin resumen abierto; el título no dice «microservice» |
| Dell'Oro 2022 (tesis, sin DOI) | 2022 | E | Xiao | no alcanzado | P V en la cita |
| Gebreweld 2023 (tesis, sin DOI) | 2023 | E | Xiao | no alcanzado | P V en la cita |
| 10.1109/tsusc.2020.3014943 | 2021 | I | Perdigão | bola de nieve (BN090, incluir) | P V, sin L |
| 10.1109/sc41405.2020.00082 | 2020 | I | Perdigão | bola de nieve (BN088, incluir) | P V, sin L |
| 10.1109/globecom54140.2023.10437798 | 2023 | I | Vali | bola de nieve (BN080, incluir) | P V, sin L |
| 10.1109/percomworkshops59983.2024.10502788 | 2024 | I | Vali | bola de nieve (BN087, incluir) | P V, sin L |

Lectura:

- **La pérdida es de la tercera faceta.** De los 9 ausentes con DOI, 7 tienen población y ancla verde en título y resumen pero no la lente (`architectur*`, `monitor*`, `metric*`…), o solo tienen título. Confirma con un conjunto independiente lo que la auditoría 13 (§5.2) dedujo con OpenAlex. Salvedad: Scopus también busca en las palabras clave indexadas; sin acceso a Scopus no se puede descartar que alguno falte por cobertura y no por la cadena.
- **Son casi todos operacionales** (autoescalado, aprovisionamiento, gestión de potencia, scheduling energético). La cadena canónica pierde sobre todo evidencia de la capa operacional, no de diseño. Para la hipótesis de reglas arquitectónicas el sesgo es menos grave que para la caracterización de la capa operacional.
- **La búsqueda suplementaria lo confirma por otra vía:** la ruta S-L (OpenAlex sin la tercera faceta) aporta 22 candidatos que pasan el cribado, frente a 19 de la ruta principal (`resumen.md` §1).

## 4. Cómo informarlo

Formulación propuesta para el capítulo, con el denominador: «Contra un conjunto de referencia independiente de 26 estudios elegibles, tomados de los primarios de dos revisiones que no forman parte del corpus (O'Dea et al. 2026; Xiao 2024), la cadena canónica recupera 19 (73 %; IC 95 % 54–86 %); con la bola de nieve de un nivel y la búsqueda suplementaria en fuentes abiertas, 24 (92 %; IC 95 % 76–98 %). Los dos no recuperados son tesis de máster.»

## 5. Límites

- Es un cuasi estándar de oro (Zhang, Babar y Tell 2011): depende de la búsqueda de cada revisión fuente, no es la población.
- La lista de Araujo 2024 es una reconstrucción; la de Vali 2026 sale de tablas de taxonomía.
- La pertenencia se decide con el primer cribado de este trabajo (o con el cribado original del corpus, cuyos motivos de exclusión no están todos registrados). Un segundo cribado puede mover algún miembro.
- QGS-I es circular para el conjunto ampliado (§2).
- n pequeño: los intervalos son anchos.
