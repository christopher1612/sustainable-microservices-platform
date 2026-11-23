# Contabilidad PRISMA 2020

Números de cada caja del diagrama de flujo PRISMA 2020 (ítem 16a) con la elegibilidad a texto completo
confirmada por los autores y la adjudicación del segundo cribado incorporada (2026-11-18). Las cifras de la elegibilidad salen de
`../elegibilidad/consolidar.py`, que las escribe en `../elegibilidad/recuentos.json` y falla si alguna
suma no cuadra (ver §5); las de identificación por otros métodos, de `contarOtrasFuentes.py` (§3). Las de identificación y cribado salen del protocolo (§5, §12) y de
`../registro/decisionesPrimerCribado.csv`, que el guion también comprueba.

**Las decisiones de elegibilidad están confirmadas** por los autores (E2.3, 2026-11-18;
`../elegibilidad/confirmaciones.csv`). El escenario (i) es el vigente. El (ii), que mantenía en la síntesis
los estudios incluidos hasta el 2026-11-14 cuya exclusión estaba propuesta, se conserva como sensibilidad
(las claves de `recuentos.json` conservan su nombre).

PRISMA 2020 cuenta registros en la identificación y el cribado, e informes desde la búsqueda del texto
completo. En esta revisión cada registro es un informe; el único caso de dos informes del mismo estudio
entre los evaluados es `2ELB7TYN` (PISCO), duplicado de `SGGNRE7P` (DRACeo).

## 1. Identificación por la búsqueda en Scopus

| Caja | n | Fuente |
|---|---:|---|
| Registros identificados (Scopus, cadena congelada) | 335 | Protocolo §4.1, §12 |
| Registros eliminados antes del cribado: duplicados | 0 | El par `ADS6R3UM`/`3H8C7T6Z` no se fusionó (protocolo §12); ambos se cribaron |
| Registros eliminados antes del cribado: filtro de tipo documental | 62 | 61 Conference review y 1 Letter (protocolo §5) |
| Registros cribados | 273 | 335 − 62 |

## 2. Cribado y elegibilidad

El primer cribado pasó 118 registros y excluyó 155 (desglose: código no registrado 114, CE3 20, no-CI4
10, CE6 4, CE2 3, no-CI3 3, CE5 1; primer cribado reconstruido, E1.2). La adjudicación de las 19
discrepancias con el segundo cribado (§4) devuelve 8 de los 118 a la exclusión en título y resumen y hace
pasar 1 más, que se excluye a texto completo. Las cajas del diagrama son las de después de la adjudicación.

| Caja | (i) Confirmadas | (ii) Sin exclusiones de los 46 previos |
|---|---:|---:|
| Registros cribados | 273 | 273 |
| Registros excluidos por título y resumen | 162 | 162 |
| Informes buscados para recuperar | 111 | 111 |
| Informes no recuperados | 33 | 33 |
| Informes evaluados para elegibilidad | 78 | 78 |
| Informes excluidos por criterio | 29 | 21 |
| Informes duplicados de otro incluido (CE7) | 1 | 0 |
| **Estudios incluidos** | **48** | **57** |
| Informes de estudios incluidos (incluidos + duplicados) | 49 | 57 |

Desglose de las 162 exclusiones de título y resumen: código no registrado 107, CE3 21, no-CI4 14, no-CI3
7, CE4 5, CE6 4, CE2 3, CE5 1. Los 107 sin código no se completan por deducción (E1.2); el diagrama debe
declararlo.

Desglose de las exclusiones a texto completo:

| Criterio | (i) | (ii) | Qué cambia en (ii) |
|---|---:|---:|---|
| no-CI3 (el objeto no es un sistema de microservicios) | 13 | 10 | Vuelven `J2CF6BGT`, `RPULKEBA`, `DUEP8RSF` |
| CE4 (colocación o scheduling entre niveles del continuo) | 10 | 8 | Vuelven `87P7XUS6`, `WAFLHJ86` |
| no-CI4 (sin métrica, táctica ni herramienta verde) | 3 | 1 | Vuelven `A6UDCVFI`, `IDP3X2UU` |
| CE1 (póster o resumen sin método) | 2 | 1 | Vuelve `AXWA9GHB` |
| CE5 (mecanismo de seguridad) | 1 | 1 | — |
| **Total** | **29** | **21** | |
| CE7 (duplicado, aparte) | 1 | 0 | Vuelve `2ELB7TYN` |

Motivos de los 33 no recuperados (iguales en los dos escenarios): 24 del lote 3 sin PDF en Zotero ni
versión abierta localizada (uno de ellos, `RLKRDDYE`, probable informe del mismo estudio que `LMZZLYG5`);
3 con versión abierta tras un control de acceso del editor o de SSRN que no se eludió (`Y5RZUE4D`,
`B9IF5KY2`, `JV2UC4TQ`); y 6 de los lotes 1 y 2 de pago sin versión abierta o con solo diapositivas
(decisión de los autores del 2026-10-18, protocolo §11).

Procedencia de los incluidos en el escenario (i): 35 de los 46 incluidos hasta el 2026-11-14 y 13
operacionales nuevos del lote 3. De los 11 previos que ya no están incluidos, 8 se excluyen a texto
completo, 1 es duplicado y 2 (`IZT7XDB9`, `JHZL6V2N`) no pasan la adjudicación del cribado. La lista está en
`../elegibilidad/README.md` §4.

## 3. Identificación por otros métodos

Bola de nieve de un nivel y búsqueda suplementaria acotada (enmienda E5). Sus números no se suman a los
273 de Scopus: van en la caja de «identificación por otros métodos» del diagrama. Las cifras salen de
`../bolaDeNieve/resumen.md` y `../busquedaSuplementaria/resumen.md`, de sus `datos/conteos.json` y
`datos/candidatos.json`, de sus decisiones de cribado (`datos/decisiones.tsv`, con la resolución de las discrepancias de `acuerdoCribado.md`), de sus `textoCompleto.md`
y de sus `elegibilidad-*.csv`. Las recalcula `contarOtrasFuentes.py` (biblioteca estándar), que falla si
alguna no coincide con lo que declaran esos archivos:

```sh
python3 documentacion/slr/sintesis/contarOtrasFuentes.py
```

La búsqueda suplementaria tiene dos rutas: PRINCIPAL (la cadena congelada traducida a fuentes abiertas) y
S-L (los registros que solo aparecen en OpenAlex al quitar la tercera faceta). Su protocolo deja a los
autores decidir si S-L entra en la caja PRISMA o queda como análisis de sensibilidad
(`../busquedaSuplementaria/protocolo.md` §2); **esa decisión no consta**, y por eso se dan las dos rutas
por separado.

| Caja | Bola de nieve | Suplementaria PRINCIPAL | Suplementaria S-L | Suplementaria total |
|---|---:|---:|---:|---:|
| Obras identificadas (únicas, sin las semillas) | 1930 | 536 | 179 | 715 |
| Duplicados del corpus de Scopus (en los 273) | 27 | 225 | 8 | 233 |
| Duplicados internos (bola) o de la bola de nieve (suplementaria) | 21 | 22 | 25 | 47 |
| Retirados por el prefiltro (P1 años, P2 tipo, P2-preprint, P3 idioma, P4 léxico) | 1741 | 76 | 40 | 116 |
| **Cribados en título y resumen** | **141** | **213** | **106** | **319** |
| — de ellos, sin resumen en ninguna fuente abierta (decididos con el título) | 101 | 4 | 13 | 17 |
| Excluidos en título y resumen | 121 | 194 | 77 | 271 |
| **Pasan (informes buscados a texto completo)** | **20** | **19** | **29** | **48** |
| Recuperados en versión abierta | 4 | 8 | 7 | 15 |
| No recuperados | 16 | 11 | 22 | 33 |
| — de ellos, con URL abierta cuya descarga automática se rechazó (no se eludió) | 6 | 8 | 12 | 20 |
| Evaluados a texto completo | 4 | 8 | 7 | 15 |
| Excluidos a texto completo | 2 | 4 | 5 | 9 |
| — por criterio | no-CI3 1, no-CI4 1 | no-CI3 2, no-CI2 1, CE1 1 | CE4 2, no-CI4 2, no-CI3 1 | no-CI3 3, CE4 2, no-CI4 2, CE1 1, no-CI2 1 |
| **Incluidos** | **2** | **4** | **2** | **6** |

Desglose del prefiltro. Bola de nieve: P1 639, P2 45, P2-preprint 7, P3 10, P4 1040. Suplementaria
(PRINCIPAL + S-L): P2 34 + 15, P2-preprint 26 + 13, P3 2 + 3, P4 14 + 9; P1 se aplicó en la consulta. La
bola de nieve parte de 5536 enlaces de cita; la búsqueda suplementaria, de 1090 registros devueltos por
OpenAlex, Semantic Scholar y arXiv, que se reducen a 715 al unir fuentes (375 duplicados entre fuentes).

Exclusiones de título y resumen por criterio, después de la adjudicación de las discrepancias del
2026-11-18. Bola de nieve: no-CI3 53, CE6 32, no-CI4 10, CE3 9, CE4 7, CE1 6, CE7 3, no-CI5 1.
Suplementaria PRINCIPAL: no-CI3 58, CE3 49, CE6 45, no-CI4 24, CE1 8, CE4 7, CE5 1, CE2 1, CE7 1. S-L:
CE3 21, no-CI3 20, CE4 13, CE6 7, no-CI4 7, CE1 4, CE2 2, CE5 2, CE7 1.

**Adjudicación del cribado de los candidatos (2026-11-18).** Las 20 discrepancias entre los dos
cribados (`../bolaDeNieve/acuerdoCribado.md`: 5; `../busquedaSuplementaria/acuerdoCribado.md`: 15) las
resolvieron los autores. Bola de nieve: pasa `BN087`, que ya pasaba en el primer cribado, y deja de
pasar `BN126` (no-CI5: la misma obra es de 2019); no pasan los tres que solo pasaba el segundo. Búsqueda
suplementaria: pasan 7 de las 15, todos de la ruta S-L (`BS028`, `BS067`, `BS071`, `BS101`, `BS105`,
`BS120`, `BS152`); de ellos solo `BS120` tiene versión abierta legible, y se excluye a texto completo por
CE4; `BS028` tiene una URL abierta cuya descarga se rechazó y los otros cinco, ninguna. Una muestra del
10 % de los acuerdos (14 y 31, semilla 20261118) se revisó sin discrepancias. **Ningún incluido cambia
por la adjudicación.**

**Incluidos por otros métodos (8).** Bola de nieve: `BN006` (Vitali 2022, componentes opcionales y
versiones de bajo consumo, arquitectónica) y `BN090` (Xu y otros 2020, brownout y energía renovable,
operacional). Suplementaria PRINCIPAL: `BS211` (mixta), `BS212` (operacional), `BS213` (mixta) y `BS299`
(revisión). Suplementaria S-L: `BS088` (operacional) y `BS155` (mixta). Los autores confirmaron el
2026-11-18 las 18 decisiones de elegibilidad a texto completo de los evaluados por otros métodos y
cambiaron una: `BS213` pasa de excluido (CI4, energía no estudiada) a incluido, porque CI4 pide una
táctica y no una medición, y su modelo difiere lo no crítico a ventanas de bajo carbono con la intensidad
de carbono dentro de la decisión (PDF p. 3–4, 6); no mide energía. El nuevo evaluado (`BS120`) se
excluye por CE4. Columna `estado_confirmacion` de cada `elegibilidad-*.csv`. `BS213` no tiene todavía
evaluación de calidad ni asignación en la síntesis. Fichas de extracción en `../bolaDeNieve/fichas/`
y `../busquedaSuplementaria/fichas/`; calidad en `../calidad/evaluaciones/` y `../calidad/resumen.md` §7.

Ninguno de los ocho es informe de un estudio ya incluido: los duplicados del corpus y entre vías se
retiran antes del cribado (filas 2 y 3) y las fichas lo comprueban (`BN090`: «sin duplicado en
listaMaestra118 ni en extraccion/»). Sí hay relaciones de línea que la síntesis cuenta como una sola
cuando se cumplen (`../calidad/resumen.md` §4).

### 3.1. Total de estudios incluidos

| | (i) Confirmadas | (ii) Sin exclusiones de los 46 previos |
|---|---:|---:|
| Estudios incluidos por la búsqueda en Scopus | 48 | 57 |
| Incluidos por la bola de nieve | 2 | 2 |
| Incluidos por la búsqueda suplementaria, ruta PRINCIPAL | 4 | 4 |
| Incluidos por la búsqueda suplementaria, ruta S-L | 2 | 2 |
| **Total con las otras fuentes y la ruta S-L** | **56** | **65** |
| Total con las otras fuentes, sin la ruta S-L | 54 | 63 |
| Total sin las otras fuentes | 48 | 57 |

Las sumas usan la fila del corpus de esta tabla (§2), que coincide con `../elegibilidad/recuentos.json`;
`contarOtrasFuentes.py` imprime los mismos totales. Las otras fuentes suman 8 (6 sin la ruta S-L) en los
dos escenarios. La ruta S-L entra en la caja, separada (decisión de los autores del 2026-11-18).

Una de las revisiones incluidas por otros métodos (`BS299`) no suma como estudio independiente en la
síntesis (`../calidad/instrumento.md` §7.4), igual que `MP2NQLGA` y `YIT7ZVC9` en el corpus.

### 3.2. Límites de esta caja

1. **Un solo nivel.** La bola de nieve no itera ni afirma saturación (`../bolaDeNieve/protocolo.md`
   §2.3). Sus semillas son las 41 fichas admitidas el 2026-11-13; 18 de los 48 incluidos de hoy (los cinco
   incluidos el 2026-11-14 y los 13 operacionales del lote 3) no fueron semillas, y los ocho incluidos
   por otros métodos tampoco. Un segundo nivel habría tenido que filtrar del orden de 340 referencias
   (`../bolaDeNieve/resumen.md` §4).
2. **Resúmenes.** 101 de los 141 candidatos cribados de la bola de nieve no tienen resumen en ninguna
   fuente abierta y se decidieron con el título; en la búsqueda suplementaria son 17 de 319.
3. **Texto completo solo con versión abierta.** 49 de los 68 que pasan el cribado (16 + 33) no se
   leyeron: 26 tienen una URL abierta cuya descarga automática se rechazó (403, verificación anti-bot,
   página HTML o servidor sin respuesta), que no se eludió; 23 no tienen versión abierta localizada o
   carecen de identificador estable. Entre los no recuperados hay 7 de la bola de nieve y 23 de la
   suplementaria con decisión «incluir» (no «frontera») en el cribado. El texto leído de 3 de los 8
   incluidos es un preprint o un manuscrito de los autores (`BN006`, `BN090`, `BS088`).
4. **Fuentes abiertas.** OpenAlex, Semantic Scholar, Crossref, OpenCitations y arXiv; no Scopus, IEEE
   Xplore, ACM DL ni Web of Science. DBLP no fue consultable.
5. **Acuerdo entre cribados.** El segundo cribado de los candidatos da kappa 0,863 en la bola de nieve
   (5 discrepancias de 141) y 0,818 en la suplementaria (15 de 319, todas registros que el segundo
   cribado hace pasar y el primero no) (`../bolaDeNieve/acuerdoCribado.md`,
   `../busquedaSuplementaria/acuerdoCribado.md`). Los autores las adjudicaron el 2026-11-18 (§3) y
   revisaron una muestra del 10 % de los acuerdos (14 y 31) sin encontrar discrepancias. De los 7 que la
   adjudicación hace pasar en la suplementaria, 6 no se leyeron por falta de versión abierta legible.
6. **Ruta S-L pendiente de decisión.** `BS088` y `BS155` salen de la ruta S-L; si los autores la dejan
   como análisis de sensibilidad, el total baja en dos (fila «sin la ruta S-L»). Los 7 candidatos que
   pasan por la adjudicación también son de S-L; ninguno está incluido.
7. **Elegibilidad de los evaluados por otros métodos.** Los autores confirmaron el 2026-11-18 las 18
   decisiones a texto completo y cambiaron una (`BS213`, de excluido a incluido); el nuevo evaluado
   (`BS120`) lo decidieron el mismo día (columna `estado_confirmacion` de cada `elegibilidad-*.csv`).

## 4. Efecto de la adjudicación del segundo cribado

El segundo cribado (E1; `../segundoCribado/resultados.md`) discrepa del primero en 19 registros. Los
autores los adjudicaron el 2026-11-18 (`../segundoCribado/discrepancias.md`): pasa 1 de los 11 que solo
pasaba el segundo cribado y no pasa ninguno de los 8 que solo pasaba el primero (*k* = 1, *j* = 8).
`../elegibilidad/consolidar.py` lee esa adjudicación y la de `../segundoCribado/elegibilidadAdjudicados.csv`
y la incorpora a §2 y a `recuentos.json`. Las tablas de esta sección muestran el efecto de la adjudicación
sola, antes de la confirmación de la elegibilidad, que además excluyó `DUEP8RSF` (no-CI3): con ella, (i)
queda en 29 excluidos y 48 incluidos (§2).

**Los 11 que pasa el segundo cribado y no el primero.** Pasa `9H6NNB76` (frontera entre CI1–CI5 y CE3
o no-CI3 en el resumen); se leyó a texto completo y se excluye por no-CI3
(`../segundoCribado/elegibilidadAdjudicados.csv`): el objeto es un middleware IoT de interoperabilidad,
y la energía se optimiza y se mide por dispositivo y por nodo, no por servicio. Los otros 10 no pasan:
no-CI4 6 (`2ANRJGBX`, `IMJWUHIT`, `CMF2FUCF`, `DFIU7C5L`, `DZRLESWE`, `UVZA43LM`), no-CI3 3
(`AHBMCXXX`, `EBL2KTZF`, `ULDMQ8WY`) y CE4 1 (`TIE5YLIJ`).

| *k* que pasan | 1 (`9H6NNB76`) |
|---|---|
| De ellos, no recuperados | 0 |
| De ellos, excluidos a texto completo (criterio) | 1 (no-CI3) |
| De ellos, incluidos | 0 |

**Los 8 que pasa el primer cribado y no el segundo.** No pasa ninguno (*j* = 8): CE4 4 (`9EPN65BA`,
`66LCBKFT`, `HAEV9RZI`, `HF85XRK8`), no-CI3 2 (`IZT7XDB9`, `JHZL6V2N`), no-CI4 1 (`WI3GQKNF`) y CE3 1
(`8MQCJC8V`). Salen de la caja de buscados: siete de la de excluidos a texto completo, con el mismo
criterio que tenían allí (`WI3GQKNF` figuraba como CI4, que cuenta como no-CI4), y `HF85XRK8` de la de
no recuperados.

| Caja | Antes | (i) Tras la adjudicación | (ii) Sin exclusiones de los 46 previos |
|---|---:|---:|---:|
| Registros cribados | 273 | 273 | 273 |
| Registros excluidos por título y resumen | 155 | 162 | 162 |
| Informes buscados para recuperar | 118 | 111 | 111 |
| Informes no recuperados | 34 | 33 | 33 |
| Informes evaluados para elegibilidad | 84 | 78 | 78 |
| Informes excluidos por criterio | 34 (ii: 25) | 28 | 21 |
| Informes duplicados de otro incluido (CE7) | 1 (ii: 0) | 1 | 0 |
| **Estudios incluidos** | **49 (ii: 59)** | **49** | **57** |

Sumas: 273 − 162 = 111; 111 − 33 = 78; (i) 78 = 28 + 1 + 49; (ii) 78 = 21 + 0 + 57.

Desglose de las exclusiones a texto completo:

| Criterio | (i) antes | (i) después | (ii) antes | (ii) después | Qué cambia |
|---|---:|---:|---:|---:|---|
| no-CI3 | 13 | 12 | 9 | 10 | Salen `IZT7XDB9` y `JHZL6V2N` (solo en i); entra `9H6NNB76` |
| CE4 | 13 | 10 | 11 | 8 | Salen `9EPN65BA`, `66LCBKFT`, `HAEV9RZI` |
| no-CI4 | 4 | 3 | 2 | 1 | Sale `WI3GQKNF` |
| CE1 | 2 | 2 | 1 | 1 | — |
| CE3 | 1 | 0 | 1 | 0 | Sale `8MQCJC8V` |
| CE5 | 1 | 1 | 1 | 1 | — |
| **Total** | **34** | **28** | **25** | **21** | |

Desglose de las 162 exclusiones de título y resumen: código no registrado 107, CE3 21, no-CI4 14,
no-CI3 7, CE4 5, CE6 4, CE2 3, CE5 1. Respecto de los 155, sale `9H6NNB76` (no registrado), entran los 8
con el código de la adjudicación, y 6 de los 10 que se quedan, que no tenían código registrado, toman el
de la adjudicación (`2ANRJGBX`, `DZRLESWE` y `UVZA43LM`, no-CI4; `AHBMCXXX` y `EBL2KTZF`, no-CI3;
`TIE5YLIJ`, CE4).

**Incluidos.** En el escenario (i) no cambia ninguno: 49 del corpus y 56 con las otras fuentes y la ruta
S-L. En el escenario (ii), `IZT7XDB9` y `JHZL6V2N` dejan de poder volver a la síntesis porque no pasan el
título y el resumen: el corpus baja de 59 a 57, el total con las otras fuentes y la ruta S-L de 66 a 64,
y sin la ruta S-L de 64 a 62.

**Muestra de acuerdos** (`../segundoCribado/muestraAcuerdos.md`). Los autores confirman 24 de 26 y
discrepan en `QWHKM7JW` (CE4) y `RPULKEBA` (no-CI3), que pasaron en los dos cribados y debieron excluirse
en título y resumen. La revisión de la muestra no reabre decisiones y los dos siguen en la caja de
excluidos a texto completo, con el mismo criterio; si se movieran, pasarían a 164 excluidos por título y
resumen, 109 buscados y 76 evaluados; en (i), 26 excluidos a texto completo y 49 incluidos; en (ii),
donde `RPULKEBA` vuelve a la síntesis, 20 excluidos y 56 incluidos.

## 5. Comprobación

`python3 ../elegibilidad/consolidar.py --comprobar` termina sin error y confirma que `registro.csv` y
`recuentos.json` coinciden con los archivos por lote, las confirmaciones y la adjudicación. Sumas que el
guion comprueba en los dos escenarios:

- 335 − 62 = 273.
- 273 − 155 = 118 en el primer cribado: los 118 que pasan en `decisionesPrimerCribado.csv` son exactamente
  las 118 claves de la elegibilidad, y los códigos de exclusión de título y resumen suman 155.
- Adjudicación: 118 − 8 + 1 = 111 buscados; 273 − 111 = 162 excluidos en título y resumen.
- 111 − 33 = 78 evaluados.
- (i) 78 = 29 + 1 + 48; (ii) 78 = 21 + 0 + 57.
- El desglose por criterio suma el total de excluidos: (i) 13 + 10 + 3 + 2 + 1 = 29;
  (ii) 10 + 8 + 1 + 1 + 1 = 21.
- Cada clave tiene un destino y solo uno, y cada confirmación coincide con la decisión final.
