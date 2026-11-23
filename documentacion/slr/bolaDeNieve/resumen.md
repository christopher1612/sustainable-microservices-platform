# Bola de nieve, nivel 1: resumen y contabilidad

**Fecha de consulta:** 2026-11-14. **Protocolo:** `protocolo.md`, inscrito antes de ejecutar (commit `baa42ee`).
**Alcance:** un solo nivel, hacia atrás y hacia adelante, desde las 41 fichas admitidas. Sin iteración ni afirmación de saturación (protocolo §2.3).
**Estado del cribado:** primer cribado de título y resumen (`cribado.md`) y segundo cribado independiente con `paqueteCandidatos.md` (`cribado2.md`): kappa 0,863, 5 discrepancias, adjudicadas por los autores el 2026-11-18, con una muestra de 14 acuerdos revisada (`acuerdoCribado.md`). Las cifras de la caja son las de después de la adjudicación; el primer cribado daba 120 excluidos y 21 que pasan.

## 1. Caja PRISMA 2020 «búsqueda de citas» (otros métodos)

| Etapa | Registros |
|---|---:|
| Semillas | 41 |
| Enlaces de cita obtenidos (todas las fuentes y sentidos) | 5536 |
| Obras únicas identificadas, sin las semillas | 1930 |
| — hacia atrás / hacia adelante / en ambos sentidos | 1507 / 412 / 10 (1 sin sentido registrado) |
| Duplicados del corpus canónico (ya en los 273) | 27 |
| Duplicados internos detectados al resolver referencias sin DOI | 21 |
| Retirados por el prefiltro P1 (año fuera de 2020–2027) | 639 |
| Retirados por P2 (tipo de documento: libro, tesis, web, informe, conjunto de datos…) | 45 |
| Retirados por P2-preprint (sin versión arbitrada localizada) | 7 |
| Retirados por P3 (idioma distinto del inglés) | 10 |
| Retirados por P4 (sin término de microservicio y de ancla verde en título y resumen) | 1040 |
| P5 (regla de volumen) | no aplicada: tras P4 quedaron 141, por debajo del umbral de 400 |
| **Cribados en título y resumen** | **141** (101 sin resumen en ninguna fuente abierta: se decidió con el título) |
| Excluidos en título y resumen | 121 |
| **Pasan a texto completo** (incluir 9, frontera 11) | **20** |
| Recuperados en versión abierta | 4 (ver `textoCompleto.md`) |
| Identificados, no recuperados | 16 |

Exclusiones por criterio: no-CI3 53, CE6 32, no-CI4 10, CE3 9, CE4 7, CE1 6, CE7 3, no-CI5 1 (`cribado.md` con la resolución de `acuerdoCribado.md`: `BN126` sale por no-CI5 y `BN087` pasa como en el primer cribado; `BN078`, `BN079` y `BN102`, que solo pasaba el segundo, no pasan, con el criterio del primero).

Clases de los 20 que pasan: operacional 8, arquitectónica 6, medición 3, plataforma 3. Por sentido: 11 hacia atrás, 8 hacia adelante, 1 en ambos.

Comprobaciones de identidad: 143 enlaces apuntan de una semilla a otra semilla (no se cuentan como candidatos). Ninguno de los 27 duplicados del corpus está entre los 41, porque las semillas se retiran antes.

## 2. Por fuente

| Fuente | Enlaces hacia atrás | Enlaces hacia adelante | Obras en las que aparece | Obras que solo aporta ella |
|---|---:|---:|---:|---:|
| OpenAlex | 1233 | 419 | 1428 | 157 |
| Crossref | 1450 | — | 1280 | 350 |
| Semantic Scholar | 1060 | 334 | 1091 | 148 |
| OpenCitations | 840 | 200 | 896 | 1 |

Peticiones: 82 a OpenAlex, 41 a Crossref, 82 a Semantic Scholar y 82 a OpenCitations para la recolección (`datos/crudo/registro_peticiones.json`), más los lotes de metadatos en `datos/crudo/meta/`. Respuestas no 200: Semantic Scholar 404 para `Y2HZD6TC` en ambos sentidos (la obra no está en su índice) y Crossref 404 para una semilla. Semantic Scholar devuelve listas de referencias vacías para varias editoriales (lo indica en su respuesta); Crossref y OpenAlex las cubren. Que Crossref aporte 350 obras en exclusiva se debe en buena parte a referencias sin DOI (libros, páginas web), que el prefiltro retira después.

## 3. Lo que hace el prefiltro y lo que no

- P1–P3 aplican CI1, CI2 y CI5 sobre campos bibliográficos. P4 es la condición léxica necesaria de CI3 y CI4: un registro sin «microservice» en título y resumen sería no-CI3 en el cribado, y uno sin energía, carbono, *green* o sostenibilidad sería CE6. No exige la tercera faceta de la cadena congelada.
- Cuando ninguna fuente abierta da resumen (casi todos los capítulos de Springer y los artículos de Elsevier: esas editoriales no ceden el resumen a OpenAlex ni a Semantic Scholar), P4 se aplica al título con la regla laxa (basta una de las dos facetas), y el registro se criba con el título. Por eso 101 de los 141 cribados no tienen resumen. Es la principal limitación de esta caja: varias decisiones de exclusión se tomaron con el título, y así lo dice cada nota.
- Referencias de Crossref sin DOI: 19 se retiraron por P2 (páginas web, informes, libros); 27 se resolvieron por título contra Crossref (20 eran duplicados de obras ya presentes, 3 duplicados del corpus); 24 no se resolvieron y se cribaron con la cadena de la referencia.
- El número de obras únicas (1930) puede estar ligeramente sobrestimado: una referencia sin DOI que se retiró por P1, P2 o P4 sin resolverse puede ser la misma obra que otra con DOI.

## 4. Indicador para un segundo nivel (no ejecutado)

Las 16 obras con DOI de las 20 que pasan tienen 425 referencias en OpenAlex: 1 apunta a otra de las que pasan, 78 a obras ya vistas en este nivel y 338 a obras únicas no vistas en él (algunas pueden estar en los 273, que no se cotejaron aquí). Un segundo nivel habría tenido que filtrar del orden de 340 referencias más las citas de esas 20 obras. No se ejecutó por alcance (protocolo §2.3).

## 5. Candidatos que pasan

| id | DOI o referencia | Decisión | Clase | Texto completo |
|---|---|---|---|---|
| BN006 | 10.1007/978-3-031-07472-1_6 (Vitali 2022, *Towards Greener Applications*) | frontera | arquitectónica | recuperado |
| BN019 | 10.1007/978-3-032-19157-1_3 (*Green API Patterns*, 2026) | frontera | arquitectónica | no recuperado |
| BN029 | 10.1007/978-3-032-39236-7_37 (*Evaluating Green API Patterns Impact…*, 2026) | frontera | arquitectónica | no recuperado |
| BN043 | 10.1007/s10723-024-09788-w (scheduling energético en Kubernetes, 2024) | incluir | operacional | no recuperado |
| BN044 | 10.1007/s10723-024-09789-9 (autoescalado energético con model checking, 2024) | incluir | operacional | no recuperado |
| BN080 | 10.1109/globecom54140.2023.10437798 (aprovisionamiento energético, serverless edge) | incluir | operacional | URL abierta, descarga bloqueada |
| BN087 | 10.1109/percomworkshops59983.2024.10502788 (LEASE) | incluir | operacional | no recuperado |
| BN088 | 10.1109/sc41405.2020.00082 (ANT-Man) | incluir | operacional | no recuperado |
| BN090 | 10.1109/tsusc.2020.3014943 (brownout y energía renovable) | incluir | operacional | recuperado |
| BN091 | 10.1145/3412841.3441888 (SAC 2021, ahorro energético p2p) | frontera | operacional | URL abierta, servidor sin respuesta |
| BN095 | 10.14569/ijacsa.2021.0120767 (SIP-MBA) | frontera | arquitectónica | recuperado |
| BN100 | 10.3390/app162110988 (CODECO, 2026) | frontera | medición | URL abierta, descarga bloqueada |
| BN103 | 10.3390/su162411052 (obsolescencia, Industria 4.0) | frontera | arquitectónica | URL abierta, descarga bloqueada |
| BN105 | 10.4230/lipics.esem.2026.30 (Aneggi et al., antipatrones y potencia, ESEM 2026) | incluir | medición | recuperado |
| BN106 | 10.5220/0013560100003964 (PowerAPI en contenedores) | incluir | plataforma | URL abierta, página HTML |
| BN107 | 10.52783/jisem.v10i63s.13805 (migración a eventos y sostenibilidad) | frontera | arquitectónica | URL abierta, página HTML |
| BN117 | referencia sin DOI: extensión de OpenTelemetry con métricas verdes (Softwaretechnik-Trends 2024) | frontera | plataforma | no recuperado |
| BN118 | referencia sin DOI: Aneggi, PPTAMη 2025 | frontera | plataforma | no recuperado; posible versión previa de `DHXHSJRB` |
| BN130 | referencia sin DOI: FLEET, trazas de energía para microservicios (2023) | incluir | medición | no recuperado |
| BN140 | referencia sin DOI: Kubernetes consciente del carbono (FGCS 2023) | frontera | operacional | no recuperado |

«No recuperado» significa que las fuentes abiertas no informan versión abierta o que el registro no tiene identificador estable. «URL abierta» significa que existe una versión abierta legal pero la descarga automática fue rechazada (403, verificación anti-bot, página HTML o servidor sin respuesta); no se eludió y puede bajarse a mano desde la URL de `textoCompleto.md`. Ninguno se pide a los autores ni bloquea nada (protocolo §7.3). Metadatos para importar: `candidatosParaZotero.bib`.

Adjudicación del 2026-11-18: `BN126` (E3, microservicios en SmartNIC) sale de la lista por no-CI5, porque la misma obra (`BN127`) es de 2019; `BN087` sigue y se volvió a buscar su versión abierta el mismo día (OpenAlex y Semantic Scholar por DOI, arXiv por DOI y por título), sin resultado.

## 6. Límites

- Un solo nivel. Wohlin (2014) itera hasta saturación; aquí no se hace ni se afirma saturación.
- Las semillas son las 41 fichas actuales. Si la elegibilidad a texto completo cambia ese conjunto, lo nuevo necesitaría su propia bola de nieve.
- Las fuentes abiertas no son Scopus. «Cited by» y las referencias de Scopus podrían dar otros enlaces; no se consultaron.
- 101 de los 141 cribados no tienen resumen en fuentes abiertas y se decidieron con el título.
- El primer cribado lo hizo un solo revisor; el segundo cribado independiente, con el paquete ciego, da kappa 0,863 [0,721; 0,969], y sus 5 discrepancias las adjudicaron los autores el 2026-11-18 (`acuerdoCribado.md`).
- OpenAlex sin clave impone un presupuesto diario compartido y rechaza la paginación con cursor; ninguna semilla necesitó más de una página de citas.

## 7. Archivos

- `protocolo.md`: protocolo inscrito.
- `guiones/`: `comun.py` (cliente, normalización y prefiltro), `bn00_corpus.py`, `bn01_recolectar.py`, `bn02_candidatos.py`, `bn03_resolver.py`, `bn04_indicador_saturacion.py`, `cr01_paquete.py`, `cr02_tabla.py`, `ft01_texto_completo.py`.
- `datos/`: respuestas crudas (`crudo/`), `corpus273_referencia.json`, `enlaces.json`, `candidatos.json` (y su estado previo a la resolución, `candidatos_bn02.json`), `conteos.json`, `paquete_ids.json`, `decisiones.tsv`.
- `cribado.md` (primer cribado), `paqueteCandidatos.md`, `cribado2.md` (segundo cribado), `acuerdoCribado.md` (acuerdo, resolución de las discrepancias y muestra de acuerdos), `textoCompleto.md`, `elegibilidad-1.csv`, `fichas/`, `candidatosParaZotero.bib`.

Reejecución, en este orden, desde la raíz del repositorio:

```sh
G=documentacion/slr/bolaDeNieve/guiones; D=documentacion/slr/bolaDeNieve/datos
python3 $G/bn00_corpus.py <ruta>/scopus_slr_p2_congelado_20261018.ris documentacion/mejora/analisis/revision/corpus273.json documentacion/mejora/analisis/revision/inc41.json documentacion/slr/listaMaestra118.md $D/corpus273_referencia.json
python3 $G/bn01_recolectar.py documentacion/mejora/analisis/revision/inc41.json documentacion/slr/extraccion $D
python3 $G/bn02_candidatos.py $D documentacion/mejora/analisis/revision/inc41.json
python3 $G/bn03_resolver.py $D
python3 $G/cr01_paquete.py $D/candidatos.json BN "Bola de nieve, nivel 1: paquete de cribado de título y resumen" documentacion/slr/bolaDeNieve/paqueteCandidatos.md $D/paquete_ids.json
python3 $G/cr02_tabla.py $D/candidatos.json $D/paquete_ids.json $D/decisiones.tsv documentacion/slr/bolaDeNieve/cribado.md "Bola de nieve, nivel 1: cribado de título y resumen"
python3 $G/bn04_indicador_saturacion.py $D
```

`datos/decisiones.tsv` es el primer cribado y no se modifica: de él salen `cribado.md` y el acuerdo de `../segundoCribado/kappaCandidatos.py`. La adjudicación está en la tabla «Resolución de las discrepancias» de `acuerdoCribado.md`, que `../sintesis/contarOtrasFuentes.py` aplica encima. `kappaCandidatos.py` reescribe `acuerdoCribado.md` sin esa tabla, y `ft01_texto_completo.py` con `decisiones.tsv` no la conoce (volvería a poner `BN126` en `textoCompleto.md`): antes de reejecutarlos hay que conservar la resolución.

Los guiones reutilizan las respuestas guardadas; para consultar de nuevo las API hay que borrar `datos/crudo/`, y entonces las cifras pueden cambiar porque los índices cambian.
