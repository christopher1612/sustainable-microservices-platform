# Resumen de la evaluación de calidad

**Fecha:** 2026-11-14; actualizado el 2026-11-18 con la adopción de las reglas de aplicación, la
conciliación de la muestra y la decisión sobre el grupo 6. **Datos:** `resultados.csv`, generado por
`consolidar.py`, que recalcula la aritmética de cada ficha (original, normalizada y conciliada) y falla si
no cuadra. **Instrumento:** `instrumento.md`, versión 2, con las reglas de aplicación de
`reglasDeAplicacion.md` (posteriores a la aplicación, adoptadas por los autores el 2026-11-18, §5). Cada
cifra de este resumen se da con el resultado definitivo (normalizado y, en los 10 estudios de la muestra,
conciliado; columnas `*_def` de `resultados.csv`); el anterior se da al lado cuando difiere.

**Alcance de las cifras.** Las secciones 1 a 6 cuentan solo los 48 incluidos del corpus de Scopus,
confirmados el 2026-11-18 (`../README.md`), y aparte las fichas de los estudios excluidos. La
confirmación sacó a `DUEP8RSF` (banda media, tipo C); la adjudicación del segundo cribado sacó en título y
resumen a `IZT7XDB9` y `JHZL6V2N`, que ya tenían la exclusión propuesta. Los 8 estudios incluidos por
otros métodos (bola de nieve y búsqueda suplementaria) están aparte, en la sección 7, y no entran en esas
cifras.

**Conciliación (2026-11-18).** Las 16 discrepancias de la muestra están conciliadas en
`conciliacion.md`, con el PDF y con las reglas ya adoptadas: el valor conciliado es el de la primera
evaluación en 6, el de la segunda en 9 y ninguno de los dos en 1 (por R5). Cambian 9 ítems en 7 fichas de
primera evaluación, que llevan una sección «Conciliación del 2026-11-18»; la puntuación que usa la síntesis
es la definitiva. Cambia una banda: `LPH2JHA6`, de alta (0,76) a media (0,74).

## 1. Qué se evaluó

- **59 fichas.** Las 46 de la primera evaluación (tres lotes) y 13 estudios operacionales incluidos tras
  la armonización de elegibilidad: `3E8M7XQT`, `44ZIKGIP`, `BDEJJIN8`, `ETCED4GD`, `F7QU7NSA`, `KEFHR37J`,
  `LMZZLYG5`, `NWDYEGS9`, `R3BKH983`, `SENWCA8L`, `SXLVYU7M`, `ZDJ9Z26V` y `ZI97FKET`. Los 13 se evaluaron
  ya con las reglas R1–R7, sobre el PDF completo de Zotero, y no necesitan normalización.
- **48 incluidos.** Son los estudios con destino `incluido` en `../elegibilidad/registro.csv`; todos tienen
  ficha. Las otras 11 fichas son de estudios excluidos al confirmar o registrados como duplicados, y se
  conservan como registro: `2ELB7TYN` (duplicado, CE7), `87P7XUS6`, `A6UDCVFI`, `AXWA9GHB`, `DUEP8RSF`,
  `IDP3X2UU`, `IZT7XDB9`, `J2CF6BGT`, `JHZL6V2N`, `RPULKEBA` y `WAFLHJ86`. La
  columna `destino_elegibilidad` de `resultados.csv` permite filtrarlos. `CENJINRU` salió de la lista
  (exclusión propuesta por CE4) y no tiene ficha.
- **Segunda evaluación.** 10 estudios (`muestraSegundaEvaluacion.md`), todos incluidos: el 20 % de los
  49 incluidos cuando se sorteó. Los 13 operacionales nuevos no tienen segunda evaluación: la muestra se sorteó antes, sobre los 46.
- **Acuerdo antes de conciliar** (`acuerdo.md`): tipo 10/10, bloque M 10/10, ítems 155/171 (91 %), banda
  10/10, kappa ponderado cuadrático 1,00 (poco informativo con 10 estudios: un solo cambio de banda lo
  dejaría en 0,93–0,94). Diferencia global media −0,025 (absoluta 0,030, máxima 0,083).
- **Después de conciliar** (`acuerdo.md` §7, `conciliacion.md`): en la muestra, alta 2 (`2PLYRDJJ`,
  `PADJYJWH`), media 3, baja 5. Bajan seis globales y sube una (`57AIHYEQ`, 0,19 → 0,22).

## 2. Distribución

### Por banda

| Conjunto | Alta | Media | Baja | Total |
|---|---:|---:|---:|---:|
| Incluidos | 9 | 21 | 18 | 48 |
| Todas las fichas | 10 | 25 | 24 | 59 |
| Los 13 operacionales nuevos | 0 | 6 | 7 | 13 |

La normalización no cambia la banda de ningún estudio (`reglasDeAplicacion.md` §4): la distribución
original y la normalizada son la misma (con los 48 incluidos: alta 10, media 20, baja 18). La conciliación cambia una:
`LPH2JHA6` pasa de alta a media.

### Por tipo (incluidos, definitivo)

| Tipo | Alta | Media | Baja | Total |
|---|---:|---:|---:|---:|
| P. Propuesta | 4 | 13 | 17 | 34 |
| E. Experimento | 4 | 6 | 0 | 10 |
| C. Estudio de caso | 0 | 0 | 1 | 1 |
| R. Revisión | 1 | 1 | 0 | 2 |
| S. Encuesta | 0 | 1 | 0 | 1 |

Con los tipos originales había 12 E y ningún C: `DUEP8RSF` (hoy excluido) y `EK2P5EXC` pasan a C por R6
sin cambiar de puntuación ni de banda. La banda baja es casi exclusiva de las propuestas: 17 de las 18 bajas incluidas
son P; ningún experimento queda en banda baja. Los 13 operacionales nuevos son todos P y todos validan con
simulación o con un modelo de potencia, salvo `ZI97FKET` (potencia leída del BMC) y `F7QU7NSA` (sistema en
hardware real con potencia modelada sobre la utilización de CPU).

### Por versión leída (incluidos)

| Versión | Alta | Media | Baja | Total |
|---|---:|---:|---:|---:|
| Publicada | 4 | 11 | 15 | 30 |
| Preprint | 5 | 9 | 1 | 15 |
| No determinable (se trata como preprint) | 0 | 2 | 2 | 4 |

La sensibilidad de §7.2 del instrumento quita a la vez la banda baja y los preprints: de los 9 incluidos
de banda alta, 5 se leyeron en preprint, así que el análisis sin preprints se queda con 4 estudios de banda
alta (`G8UK2MG7` es manuscrito aceptado y cuenta como preprint).

## 3. Estudios en el borde de banda

Se consideran en el borde los incluidos cuya banda cambia con **una sola** alternativa anotada en su ficha
(regla 3) o con una lectura estricta anotada, y los que están exactamente en un umbral. Global definitiva.

| Clave | Global | Banda | Qué la cambia |
|---|---:|---|---|
| `BDEJJIN8` | 0,47 (8,0/17) | baja | Cualquiera de G1 Sí, G6 Sí, P4 Parcial, M7 Parcial o M6 NA → 0,50, media |
| `F7QU7NSA` | 0,47 (8,5/18) | baja | Cualquiera de G1, G4, M1, M3 Sí o M2, M4 Parcial → 0,50, media |
| `KEFHR37J` | 0,47 (8,0/17) | baja | P3 Sí o M5 Parcial → 0,50, media |
| `ETCED4GD` | 0,50 (8,5/17) | media | En el umbral: medio punto menos → 0,47, baja (las alternativas anotadas solo suben) |
| `R3BKH983` | 0,50 (8,5/17) | media | En el umbral: G2 o G5 en Parcial (anotados para la sensibilidad) → 0,47, baja |
| `KDH5VCPR` | 0,50 (8,5/17) | media | En el umbral: la lectura estricta de M5 (No) → 0,47, baja |
| `PXXW2JPD` | 0,74 (12,5/17) | media | G4, G6 o M5 en el valor alto → 0,76, alta |
| `T7P48XJA` | 0,74 (12,5/17) | media | G6 Parcial, P2 Sí o G3 Sí → 0,76, alta (en el original, 13,0/18 → 13,5/18 = 0,75) |
| `LPH2JHA6` | 0,74 (12,5/17) | media | Conciliado (antes 0,76, alta). Medio punto más → 0,76, alta: lo darían el G3 Sí de la segunda evaluación o el M4 Sí de la primera, descartados en la conciliación |

Fuera de los incluidos, `87P7XUS6` (baja, 0,45) y `WAFLHJ86` (media, en el umbral de 0,50) también están
en el borde. `WYX84M93` estaba en el borde con el resultado original (G1 o M5 → 0,75, alta) y deja de
estarlo con el normalizado (G6 = No por R5: 0,67). `DC4ZMY4T` estaba en el borde antes de conciliar (0,47:
P5 Parcial o M3 Sí → 0,50) y deja de estarlo con la conciliación (G6 Parcial: 0,44, necesita dos
alternativas). En la segunda evaluación, `NS7ULEKG` quedaba exactamente en 0,50; conciliado, 0,53. Con
la alternativa conservadora de R1 (P5 = No en las comparaciones computacionales), `Y2HZD6TC` bajaría de
0,79 a 0,75, en el umbral de banda alta, sin cambiarla.

Varias bandas, por tanto, dependen de un medio punto: 9 de los 48 incluidos. La sensibilidad de la
síntesis debería volver a enunciar cada hallazgo con estos estudios en la banda alternativa.

## 4. Estudios que cuentan como uno en la síntesis

Instrumento §7.3: los estudios del mismo grupo y la misma línea cuentan como uno al combinar el número de
estudios independientes. Entre los incluidos:

| Grupo | Estudios | Motivo |
|---|---|---|
| 1 | `44ALZ2L7`, `9E5UI9BK` | Fé, Silva, Nguyen, Min y otros: modelos de Petri sobre Kubernetes con Mercury (anotado en ambas fichas) |
| 2 | `6IH2RRGU`, `AJBUF7FZ`, `G8UK2MG7` | Perdigão Batista, Chabridon y Conan (Télécom SudParis): energía en microservicios con TeaStore y Scaphandre en Grid'5000; `G8UK2MG7` desarrolla la trazabilidad con energía que `6IH2RRGU` anuncia |
| 3 | `Q6K44ERE`, `UEGZCAUF` | Malavolta, Giamattei, Guerriero, Pietrantuono y otros: detección de anomalías de energía; `UEGZCAUF` es la versión preliminar que `Q6K44ERE` extiende |
| 4 | `NWDYEGS9`, `R3BKH983`, `SENWCA8L` | Mismo grupo (Hu, Peng y otros, Huazhong University of Science and Technology), mismo modelo de colas y mismas trazas de Alibaba; `NWDYEGS9` y `SENWCA8L` comparten primer autor |
| 5 | `KEFHR37J`, `LDK3MY44` | Saboor y otros (UTP); `LDK3MY44` remite a `KEFHR37J` como su evaluación de energía y carbono |
| 6 | `LPH2JHA6`, `PADJYJWH` | Mismo autor sénior (Bogner), mismo laboratorio e infraestructura de medición (servidores Intel Xeon Silver 4208 del Green Lab, energía de CPU y DRAM por RAPL, carga con Locust), misma plantilla de análisis y misma sede (ICSA 2025), en la misma línea: efecto de las decisiones de arquitectura de microservicios sobre la energía y el rendimiento. Sistemas, datos y factores distintos. Decisión del 2026-11-18, abajo |

Relaciones que no cambian el recuento: `SGGNRE7P` y `2ELB7TYN` (DRACeo y PISCO, el ejemplo del
instrumento) ya cuentan como uno porque `2ELB7TYN` está registrado como duplicado; `LMZZLYG5` es la
versión de revista de `RLKRDDYE` (duplicado); `JHZL6V2N` (excluido) comparte grupo con `VYPWIQ5W`;
`LUA9TF6L` es del mismo grupo que el grupo 3 pero de otra línea (sobrecoste de la monitorización); las
revisiones `MP2NQLGA` (grupo 1) y `YIT7ZVC9` (grupo 2) no suman como estudio independiente (§7.4); y
`3E8M7XQT` y `ZDJ9Z26V` comparten línea con candidatos de la búsqueda suplementaria que no se
recuperaron.

**Decisión sobre el grupo 6 (2026-11-18).** `LPH2JHA6` y `PADJYJWH` cuentan como un solo estudio
independiente en la confianza de la síntesis, y se siguen describiendo y evaluando por separado. No son
dos informes del mismo estudio: no comparten sistema (Train Ticket y Pet Clinic sobre Docker Compose
frente a Online Boutique sobre Kubernetes), ni datos, ni factores (granularidad frente a tres tácticas y
tres patrones), ni primeros autores (`../extraccion/LPH2JHA6.md`, `../extraccion/PADJYJWH.md`). Por eso no
se fusionan en la tabla de características ni en la evaluación de calidad, como sí se haría con informes
del mismo estudio. Pero el instrumento, inscrito antes de aplicarlo, cuenta como uno a los estudios «del
mismo grupo y la misma línea» (§7.3), que es una regla más amplia que la de informes duplicados, pensada
para los sesgos que comparten los estudios de un mismo equipo; y estos dos la cumplen: mismo autor sénior
y laboratorio, misma pregunta de fondo (cómo una decisión de arquitectura de microservicios cambia la
energía y el rendimiento), la misma cadena de medición (energía de la máquina por RAPL, que los dos
reclasifican como aproximación en sus amenazas, PDF p. 10 de cada uno), el mismo generador de carga y la
misma plantilla de análisis (pruebas con corrección de Holm-Bonferroni y tamaño de efecto). Un error
sistemático de esa cadena, como el alcance de RAPL o la deriva entre corridas que `LPH2JHA6` describe,
afectaría a los dos a la vez: no son dos confirmaciones independientes de una misma afirmación. Es además
la lectura conservadora, la que ya usaba `../sintesis/hallazgos.md`. El grupo aporta la mejor banda de
los miembros que sostienen cada hallazgo; tras la conciliación, `PADJYJWH` es alta (0,79) y `LPH2JHA6`
media (0,74). Contarlos por separado no cambiaría la confianza de ningún hallazgo (H1, H2 y H6 tendrían
una línea más y la misma confianza; H5, H7, H8 y H9 solo los cita uno de los dos), y se da como
sensibilidad.

Con estos grupos, los 46 primarios incluidos (48 menos las dos revisiones) son 39 líneas independientes,
o 40 si se cuentan por separado los dos estudios del grupo 6 (solo como sensibilidad).

## 5. Límites del instrumento que la aplicación puso de manifiesto

1. **Metrología alta sin haber medido nada.** Las lecturas para modelos de M1–M4 premian que un modelo
   declare sus parámetros, sus semillas, su carga simulada y su reposo. `2PLYRDJJ`, cuya energía sale
   entera de un modelo resuelto con un ILP, obtiene metrología 0,86 en el original y 1,00 en el
   normalizado (6/6), la más alta de la revisión, por encima de todos los estudios que miden con RAPL o
   con vatímetro; `KGNC2NVS` (0,67) y `ELY9YAAQ` (0,64) tampoco miden. M1 es el único ítem que distingue
   medición de estimación, y solo exige declararla. Para la síntesis: junto a la banda debe ir la fuente
   de la energía (medida, estimada por software o modelada), que está en las fichas de extracción.
2. **Las NA suben la puntuación.** Un ítem NA sale del denominador; un No cuenta como 0. Las reglas que
   fijan una NA (R1 en P5, R4 en M6) suben a los estudios computacionales: la normalización lleva a
   `2PLYRDJJ` de 0,85 a 0,91. Un experimento físico que no informa el calentamiento pierde puntos en P5 o
   E3; una simulación no puede perderlos.
3. **Bandas que dependen de medio punto.** Con 16 a 18 ítems aplicables, medio punto mueve la global unas
   0,03. Nueve incluidos están en el borde (§3) y cuatro fichas quedan exactamente en 0,50.
4. **El bloque P agrupa aportes muy distintos.** 34 de los 48 incluidos son P: herramientas de medición
   validadas en hardware y algoritmos de colocación validados solo en simulación se juzgan con los mismos
   cinco ítems. La banda baja se concentra en P (17 de 18) y, dentro de P, en las propuestas validadas por
   simulación sin artefactos ni repeticiones.
5. **Lo que el instrumento no mira.** No juzga si el modelo de energía es correcto (p. ej., `ETCED4GD`
   toma la potencia de `vmstat`, que mide utilización; `F7QU7NSA` da una potencia nominal en Wh), ni si el
   contraste de un modelo es circular (`3E8M7XQT` compara la potencia del modelo con el mismo mapeo
   aplicado a la CPU medida). Esos defectos solo entran por M1, M5 o G4, y se anotan en las fichas.
6. **Fronteras de G6.** R5 trata como afirmación de eficacia «demuestra la eficacia» o «validamos»; queda
   dudoso si «análisis preciso» de un modelo propio lo es. En `NWDYEGS9`, `R3BKH983` y `SENWCA8L` se puntuó
   Parcial con Sí como alternativa (anotado); en la normalización de los 46, `WYX84M93` («We validate our
   approach») bajó a No. La frontera entre descripción de capacidades y afirmación de eficacia sigue
   dependiendo del evaluador.
7. **El kappa sobre bandas no mide la estabilidad que importa.** El acuerdo de banda fue perfecto, pero
   de los 10 estudios de la muestra solo `DC4ZMY4T`, `LPH2JHA6` y `NS7ULEKG` (este, en 0,50 en la segunda
   evaluación) estaban cerca de un umbral. La mitad de las 16 discrepancias de ítem estaban en ítems para
   los que luego se fijó una regla de aplicación (P5, M6, G6) o en la aplicación de M1 y M4. La
   conciliación lo confirma: `LPH2JHA6` cambia de banda aunque las dos evaluaciones coincidían en ella
   (0,765 cada una), porque cada una dio el valor alto en uno de los dos ítems discrepantes (G3 la segunda,
   M4 la primera). Ocho de las nueve discrepancias resueltas con el valor de la segunda evaluación bajaron
   un valor de la primera (M1 y M4 dos veces cada uno; G3, G4, G6 y P3 una vez).
8. **Versión leída.** 18 de los 48 incluidos se leyeron en preprint o en una versión no determinable,
   entre ellos 5 de los 9 de banda alta. La puntuación vale para la versión leída; la publicada puede
   corregir cifras (p. ej., `MP2NQLGA`, cuyo preprint tiene menos autores y recuentos que no cuadran).

## 6. Incidencias de proceso

- Durante la primera evaluación, dos búsquedas de texto sobre la carpeta compartida mostraron la línea de
  puntuación global de algunas fichas de otros lotes de la primera evaluación (no de la segunda). La
  segunda evaluación no consultó la primera (`acuerdo.md` §1).
- La normalización es posterior a la aplicación y al cálculo del acuerdo; se presentan siempre los dos
  resultados (`reglasDeAplicacion.md`).
- Los 13 operacionales nuevos se evaluaron después de fijar R1–R7 y no forman parte de la muestra de la
  segunda evaluación.
- Las reglas R1–R7 se adoptaron el 2026-11-18, antes de conciliar (`reglasDeAplicacion.md` §5). La
  conciliación volvió al PDF de cada estudio en las 16 discrepancias y no dio por buena ninguna de las dos
  evaluaciones; su efecto se lleva a las fichas de primera evaluación como una sección aparte, sin
  reescribir su tabla, y `acuerdo.md` sigue calculado sobre las fichas tal como se escribieron.

## 7. Estudios incluidos por otros métodos (8)

**Fecha:** 2026-11-14. Evaluados una vez, sobre el texto completo de la versión abierta
(`material-local/slr-candidatos/<ID>/`, no versionado), con el instrumento versión 2 y las reglas R1–R7
ya fijadas. Ficha por estudio en `evaluaciones/<ID>.md`; `consolidar.py` las lee, recalcula su aritmética
y añade a `resultados.csv` la vía de identificación (columna `via`) y el destino de elegibilidad que dan
los `elegibilidad-*.csv` de `../bolaDeNieve/` y `../busquedaSuplementaria/`. No tienen segunda
evaluación (la muestra del 20 % se sorteó sobre los 46) ni normalización (se evaluaron con las reglas ya
fijadas).

| Clave | Vía | Versión leída | Tipo | Rigor | Metrología | Global | Banda |
|---|---|---|---|---:|---:|---:|---|
| `BN006` | Bola de nieve | Preprint (arXiv 2201.11631v1) | P | 0,30 (3,0/10) | 0,00 (0,0/7) | 0,18 (3,0/17) | baja |
| `BN090` | Bola de nieve | Preprint (manuscrito de los autores, arXiv 2008.13312v1) | P | 0,68 (7,5/11) | 0,29 (2,0/7) | 0,53 (9,5/18) | media |
| `BS088` | Suplementaria, ruta S-L | Preprint (manuscrito aceptado, arXiv 2504.08741v1) | P | 0,55 (6,0/11) | 0,29 (2,0/7) | 0,44 (8,0/18) | baja |
| `BS155` | Suplementaria, ruta S-L | Publicada | P | 0,90 (9,0/10) | 0,79 (5,5/7) | 0,85 (14,5/17) | alta |
| `BS211` | Suplementaria, PRINCIPAL | Publicada (sin DOI impreso) | P | 0,36 (4,0/11) | 0,29 (2,0/7) | 0,33 (6,0/18) | baja |
| `BS212` | Suplementaria, PRINCIPAL | Publicada (sin DOI impreso) | P | 0,64 (7,0/11) | 0,14 (1,0/7) | 0,44 (8,0/18) | baja |
| `BS213` | Suplementaria, PRINCIPAL | Publicada (sin DOI impreso) | P | 0,25 (2,5/10) | 0,07 (0,5/7) | 0,18 (3,0/17) | baja |
| `BS299` | Suplementaria, PRINCIPAL | Publicada | R | 0,50 (5,5/11) | NA | 0,50 (5,5/11) | media |

**Distribución.** Alta 1, media 2, baja 5. Sin la ruta S-L (sensibilidad,
`../sintesis/contabilidadPrisma.md` §3): alta 0, media 2, baja 4. Leídos en preprint: 3 de 8. `BS213` se
evaluó el 2026-11-18, al incluirse en la confirmación de la elegibilidad de los evaluados por otros
métodos; ninguna lectura alternativa lo saca de la banda baja (ficha).

**Bordes de banda** (alternativas anotadas en cada ficha, regla 3):

- `BS299` está exactamente en 0,50: medio punto menos lo baja a banda baja. Las lecturas anotadas que lo
  harían son G2 = No y G6 = No (si una frase del resumen se lee como afirmación de eficacia según R5).
- `BS088` (0,44) pasa a 0,50, media, con dos cualesquiera de sus seis alternativas; `BS212` (0,44), con
  dos de sus tres.
- `BN006` (0,18) solo llega a 0,50 con todas sus alternativas a la vez y el bloque M como NA.
- `BN090` (0,53) bajaría a 0,50, aún media, si P4 se leyera como emulación porque la energía renovable es
  supuesta.
- `BS155` y `BS211` quedan en su banda con cualquier alternativa anotada.
- Las lecturas alternativas de R4 y R5 (reglas adoptadas el 2026-11-18) no cambian la banda de ninguno
  de los ocho (anotado en cada ficha).

**Lo que la evaluación encontró y conviene tener a la vista en la síntesis:**

- `BS211` no tiene método para sus cifras de diseño: no hay tablas ni figuras de resultados, remite a una
  sección de resultados que trata de otra cosa, informa la dispersión después de descartar con el mismo
  umbral los valores que se apartan, y su energía es una estimación por TDP (PDF pp. 2–4). `BS212`, del
  mismo autor, solo da razones normalizadas sin valores absolutos ni dispersión, y varias cifras del texto
  no cuadran con sus tablas (G4).
- `BS299` es una revisión narrativa sin protocolo ni evaluación de los primarios; ninguna de sus cifras
  procede de microservicios.
- `BS088` informa diferencias de energía (0,2 % y 0,34 %) menores que la variación de una sola etapa en su
  propia tabla de perfiles (PDF p. 4).
- `BN006` es una propuesta exploratoria sin validación ni cifra propia, aunque afirma un efecto sobre la
  energía (bloque M aplicado con M1–M6 = 0).
- `BN090` mide la potencia de los hosts con ePDU, pero la renovable es supuesta y hay una sola corrida
  por configuración; su texto da −28 % para 13,9 → 10,8 kWh, que es −22 % (G4).
- `BS155` es el único de banda alta: su energía es de modelo (curva SPECpower aplicada a la utilización
  simulada), con costes de CPU por mensaje medidos e intervalos de confianza por configuración.

**Estudios que cuentan como uno.** `BS211` y `BS212` (mismo autor, misma línea) cuentan como uno en la
confianza por hallazgo (`instrumento.md` §7.3). `BS299` es una revisión y no suma como estudio
independiente (§7.4). `BS213`, de otra autora, cuenta aparte aunque cite a `BS211` y `BS212`. Con eso,
los 8 aportan 6 líneas primarias independientes (4 sin la ruta S-L).
