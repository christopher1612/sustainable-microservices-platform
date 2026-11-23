# Reglas de aplicación del instrumento de calidad

**Fecha:** 2026-11-14. **Decisión de los autores:** adoptadas las siete el 2026-11-18, sin cambios (§5).
**Posterior a la aplicación.** Estas reglas se fijaron después de evaluar los 46
estudios (tres lotes de primera evaluación) y la muestra de 10 (segunda evaluación), y después de
calcular el acuerdo (`acuerdo.md`, calculado sobre las fichas tal como se escribieron). No cambian los
ítems, la escala ni las bandas de `instrumento.md` (versión 2): fijan una sola lectura donde el texto
admitía varias y los evaluadores eligieron lecturas distintas en casos equivalentes. El instrumento ya no
admite ajustes de redacción (versión 2); por eso la normalización va aparte y no lo modifica.

**Cómo se aplica.** Las fichas originales no se reescriben. Cada ficha afectada lleva al final una
sección «Normalización del 2026-11-14» con el ítem, el valor original, el normalizado, la regla y la
evidencia, y la puntuación normalizada: las de primera evaluación desde el 2026-11-14 y las dos de segunda
evaluación con cambios desde el 2026-11-18, al adoptarse las reglas (§5). La tabla de ítems de las fichas
de segunda evaluación sigue siendo la del acuerdo (`acuerdo.md`). `consolidar.py` comprueba que la tabla
de §3 coincide fila a fila con esas secciones. En `resultados.csv` y en `resumen.md` se presentan siempre
los dos resultados, original y normalizado.

**Cómo se eligió cada regla.** La más fiel al texto del instrumento; si el texto no decide, la más
conservadora (la que da el valor menor). Para cada regla se informa la alternativa y si cambiaría alguna
banda.

**Cómo se localizaron las divergencias.** Se leyeron las «Observaciones» y las celdas de evidencia de los
ítems afectados en las 46 fichas de primera evaluación y en las 10 de segunda, y se compararon los casos
equivalentes entre lotes. Donde la ficha no bastaba para decidir, se comprobó en el PDF de Zotero:
`2PLYRDJJ` (PDF p. 11), `KGNC2NVS` (PDF pp. 10–11), `T7P48XJA` (PDF pp. 1, 20, 24), `RPULKEBA` (PDF pp.
18–20), `ELY9YAAQ` (PDF p. 2), `WYX84M93` (PDF p. 1), `SMADXT43` (PDF pp. 4–6), `57AIHYEQ` (PDF pp. 3–4) y
los textos completos de `DUEP8RSF` y `EK2P5EXC`, que cambian de tipo y necesitan el bloque C. El resto
de los cambios se apoya en la evidencia que ya cita la ficha original.

## 1. Resumen

| Regla | Ambigüedad | Regla adoptada (resumen) | Fichas que cambian (1.ª / 2.ª) | Cambian de banda |
|---|---|---|---|---:|
| R1 | P5 en validaciones sin ejecución física | NA si la validación no ejecuta el sistema en hardware (simulación, modelo analítico, ILP, entrenamiento de modelos sobre un conjunto de datos); si hay ejecución comparativa, se puntúa aunque no haya repeticiones | 0 / 1 | 0 |
| R2 | Elemento «plataforma con su versión» de G2 | Completo si el hardware está identificado y al menos una capa de la plataforma de ejecución (sistema operativo, orquestador o entorno de ejecución; en un simulador, la herramienta) lleva versión; un elemento incompleto cuenta como ausente | 0 / 0 | 0 |
| R3 | M2, M3 y M4 en modelos que no declaran ser deterministas o no simular carga | Sin declaración, el modelo se trata como estocástico (M2) y como si simulara carga (M3, M4): no informado cuenta como No; las NA solo con la declaración | 0 / 0 | 0 |
| R4 | Alcance de M6 | M6 juzga solo las diferencias de energía, potencia o carbono (o razones entre ellas) que afirman el resumen y las conclusiones; si no afirman ninguna, NA | 6 / 1 | 0 |
| R5 | G6 ante afirmaciones de eficacia de una herramienta | La eficacia está en el cuerpo solo si el cuerpo presenta la prueba que el instrumento pide a ese tipo de propuesta (P2 en herramientas de evaluación); mostrar que se ejecuta no basta (No); si la muestra para parte de lo afirmado, Parcial | 6 / 1 | 0 |
| R6 | Tipo E frente a C sin repeticiones explícitas | Sin repeticiones informadas no hay control experimental: el estudio sin artefacto propio es C | 2 / 0 | 0 |
| R7 | Bloque M cuando se mide energía pero no se afirma un efecto | El bloque se aplica si el estudio informa una cifra propia o mide energía como dato de su método aunque no imprima la cifra; cada ítem se juzga por su texto (M5 = No si no hay cifra) | 0 / 0 | 0 |

**Total:** cambian 14 fichas de primera evaluación (un ítem en 12 fichas; en las otras 2, el tipo y con él el
bloque de tipo) y 2 fichas de segunda evaluación (3 ítems). Ninguna cambia de banda. Las fichas de primera evaluación que cambian son `2ELB7TYN`,
`2PLYRDJJ`, `6IH2RRGU`, `AJBUF7FZ`, `DUEP8RSF`, `EK2P5EXC`, `ELY9YAAQ`, `KGNC2NVS`, `Q6K44ERE`,
`RPULKEBA`, `SGGNRE7P`, `T7P48XJA`, `UEGZCAUF` y `WYX84M93`.

## 2. Reglas

### R1. P5 en validaciones sin ejecución física

**Ambigüedad.** P5 se aplica «solo si la validación es un experimento comparativo»; el instrumento no
dice si lo es una comparación entre soluciones de un modelo, un simulador o un solucionador.

**Divergencia encontrada.** Los tres lotes pusieron NA en las comparaciones computacionales (`2PLYRDJJ`,
`KGNC2NVS`, `LDK3MY44`, `Y2HZD6TC`, `ELY9YAAQ`, `44ALZ2L7`, `9E5UI9BK`); la segunda evaluación puso No en
`2PLYRDJJ` (40 escenarios aleatorios por condición resueltos con un ILP) y anotó NA como alternativa.

**Regla.** P5 es NA cuando el PDF establece que la validación no ejecuta el sistema en hardware real o
emulado: simulación, modelo analítico o numérico, solución de un ILP o de un algoritmo sobre un modelo,
entrenamiento y validación cruzada de modelos sobre un conjunto de datos. Si hay ejecución de dos o más
configuraciones con la misma carga, P5 se puntúa con el texto de E3, haya o no repeticiones. Si el PDF no
permite saber si hubo ejecución, P5 se puntúa.

**Por qué.** El texto decide en parte: P2 enumera «experimento, caso o simulación» como formas distintas
de validación, de modo que una simulación no es un experimento; los cinco controles de E3 (orden,
calentamiento, enfriamiento, aislamiento, máquina dedicada) solo tienen referente en una ejecución, y la
versión 2 dio lecturas para modelos a M1–M4 pero no a P5, que se añadió por un experimento físico
(`piloto.md` §4, fila 7). Donde el texto no decide (ejecución comparativa sin repeticiones, o PDF que no
aclara si hubo ejecución) se elige la lectura conservadora: P5 se puntúa. Por eso `57AIHYEQ` conserva su
No: dice «The experiments simulated workload deployments using container orchestration» y «The following
metrics were measured» (PDF p. 4), lo que no establece que no hubiera ejecución.

**Alternativa.** P5 = No en las siete comparaciones computacionales. Ninguna cambia de banda: la que
queda más cerca es `Y2HZD6TC`, que bajaría de 0,794 a 0,750, en el umbral de banda alta.

**Cambios.** Segunda evaluación de `2PLYRDJJ`: P5 No → NA.

### R2. Elemento «plataforma con su versión» de G2

**Ambigüedad.** El elemento (2) del contexto pide «hardware y plataforma con su versión». No dice si basta
una capa con versión ni qué pasa con un elemento a medias.

**Divergencia encontrada.** Ninguna en los valores. Los tres lotes y la segunda evaluación aplicaron la
misma lectura: Sí cuando el hardware está identificado y al menos una capa de plataforma lleva versión
(p. ej., Debian 11 con Docker Compose sin versión en `LPH2JHA6`; Ubuntu Server 24.04 con Minikube sin
versión en `PXXW2JPD`, que lo anota; Gurobi 11.0.3 en `2PLYRDJJ`; SimGrid v3.32 en `ELY9YAAQ`), y Parcial
cuando el hardware o la plataforma se nombran sin ninguna versión (`G8UK2MG7`, `PADJYJWH`, `AJBUF7FZ`,
`DHXHSJRB`, `EK2P5EXC`, `J2CF6BGT`, `KDH5VCPR`, `DC4ZMY4T`, `NS7ULEKG`) o el simulador va sin versión
(`44ALZ2L7`, `9E5UI9BK`, `SGGNRE7P`, `2ELB7TYN`, `KGNC2NVS`). La divergencia aparente está en las
Observaciones: seis fichas del lote B anotan Sí como alternativa (plataforma nombrada sin versión), y
eso es una alternativa de sensibilidad, no un valor distinto.

**Regla.** El elemento (2) está completo si el hardware está identificado (modelo de máquina o de CPU, o
tipo de instancia) y al menos una capa de la plataforma de ejecución lleva versión: sistema operativo,
orquestador o entorno de ejecución del contenedor o del lenguaje. En un simulador o solucionador, la
herramienta con su versión y la configuración simulada. La versión del sistema bajo prueba y la de la
herramienta de medición no cuentan aquí (E4 y M1). Un elemento incompleto cuenta como ausente.

**Por qué.** El texto dice «plataforma» en singular: exigir versión a todas las capas añade una
condición que el texto no pone. Que un elemento incompleto cuente como ausente es la lectura
conservadora y la que ya se aplicó.

**Alternativa.** Las seis alternativas Sí ya anotadas (`DHXHSJRB`, `EK2P5EXC`, `G8UK2MG7`, `J2CF6BGT`,
`KDH5VCPR`, `PADJYJWH`) se informan en el análisis de sensibilidad con la banda que dan sus fichas.

**Cambios.** Ninguno.

### R3. M2, M3 y M4 en modelos que no declaran ser deterministas o no simular carga

**Ambigüedad.** M2 es NA solo para un «modelo analítico declarado determinista»; M3 y M4, solo para un
estudio que «solo modela energía sin ejecutar ni simular carga, y lo declara». Muchos modelos no declaran
ninguna de las dos cosas.

**Divergencia encontrada.** Ninguna en los valores: ningún lote ni la segunda evaluación usó NA en M2–M4.
Los modelos sin declaración puntúan M2 = No con una sola ejecución y sin semillas (`2ELB7TYN`,
`44ALZ2L7`, `9E5UI9BK`, `ELY9YAAQ`, `SGGNRE7P`, `57AIHYEQ`), M2 = Sí cuando hay semillas o escenarios
aleatorios repetidos con dispersión (`2PLYRDJJ`, `KGNC2NVS`), y M3 = No cuando no simulan carga y no lo
declaran (`44ALZ2L7`, `9E5UI9BK`).

**Regla.** Sin declaración expresa de determinismo, el modelo se trata como estocástico y cuentan las
semillas o los escenarios aleatorios como repeticiones. Sin declaración expresa de que no hay carga, M3 y
M4 se puntúan: no informado cuenta como No. En M4, «reposo del modelo» es el término que no depende de la
carga (potencia estática o de base); una potencia constante por nodo que el texto no presenta como reposo
no lo es.

**Por qué.** Es el texto literal de las columnas NA y de la escala («No informado cuenta como No»).

**Pendiente de conciliación, no de esta regla.** En `9E5UI9BK`, M4 es Parcial en la primera evaluación
(«potencia media por nodo de 170 W declarada como base») y No en la segunda («no se declara como consumo
en reposo»). La regla fija qué cuenta como reposo, pero aplicarla exige decidir qué dice la Tabla II (PDF
p. 5); se deja a la conciliación (`conciliacion.md`, entrada 5).

**Cambios.** Ninguno.

### R4. Alcance de M6

**Ambigüedad.** M6 pregunta si se analizan estadísticamente «las diferencias que afirma» y se juzga
«sobre las diferencias del resumen y de las conclusiones». No dice si son las diferencias de energía o
todas.

**Divergencia encontrada.** Tres lecturas. Todas las diferencias, también las de exactitud de algoritmos
(`Q6K44ERE`, que lo justifica en Observaciones; `UEGZCAUF`) o de decisiones de colocación (`2PLYRDJJ`, en
las dos evaluaciones). Energía y rendimiento (`RPULKEBA`, que baja a Parcial por las diferencias de
rendimiento; `KGNC2NVS`, que da Sí por las pruebas sobre tiempo de respuesta y coste; `T7P48XJA`, que
juzga el sobrecoste en latencia). Solo energía y rendimiento, excluida la mantenibilidad (segunda
evaluación de `PADJYJWH`).

**Regla.** M6 juzga las diferencias entre condiciones en una magnitud de energía, potencia o carbono, o
en una razón entre ellas (porcentaje de ahorro, energía por petición, error de una estimación de energía
o de potencia), que afirman el resumen o las conclusiones. Las diferencias de rendimiento, coste,
exactitud o decisiones no se juzgan en M6 (las juzgan G3 y G4). Si el resumen y las conclusiones no
afirman ninguna diferencia de energía, potencia o carbono, M6 es NA («No afirma ninguna diferencia entre
condiciones»).

**Por qué.** El texto decide por el bloque: M es el bloque de «metrología de energía, potencia o carbono»
y la regla 9 de §3 lo separa del rigor general para que un estudio pueda «estar bien diseñado y medir
mal». Juzgar en M6 diferencias de latencia o de exactitud mezclaría las dos puntuaciones que el
instrumento quiere separadas. La regla puede subir o bajar el valor: en `RPULKEBA` sube (sus diferencias
de energía tienen prueba y tamaño de efecto) y en `KGNC2NVS` quita un Sí.

**Alternativa.** La lectura literal (todas las diferencias) deja los valores originales, que se informan
siempre al lado. Con ella, ninguna banda cambia respecto de la normalizada.

**Cambios.** Primera evaluación: `2PLYRDJJ` No → NA, `KGNC2NVS` Sí → NA, `T7P48XJA` Parcial → NA,
`Q6K44ERE` No → NA, `UEGZCAUF` No → NA, `RPULKEBA` Parcial → Sí. Segunda evaluación: `2PLYRDJJ` No → NA.
`Y2HZD6TC` conserva Parcial: el error de su estimación de potencia es una magnitud del bloque.

### R5. G6 ante afirmaciones de eficacia de una herramienta

**Ambigüedad.** G6 dice que «una afirmación de eficacia ("demuestra la efectividad") cuenta como causal»,
pero no qué tiene que mostrar el cuerpo para que esa afirmación esté en él cuando la propuesta es una
herramienta.

**Divergencia encontrada.** La misma afirmación («to demonstrate the effectiveness of» un simulador
propio) recibió Sí en `SGGNRE7P` (primera evaluación: el cuerpo define la eficacia como poder ejecutar
enfoques), Parcial en `SGGNRE7P` (segunda evaluación, por la regla 4) y Parcial en `2ELB7TYN`. Afirmaciones
de validación de herramientas de evaluación sin contraste con una referencia recibieron Sí (`WYX84M93`,
`ELY9YAAQ`), Parcial (`AJBUF7FZ`, `6IH2RRGU`) o No (`CMBRXCGG`, `44ALZ2L7`).

**Regla.** Una afirmación de eficacia o de validez del resumen («demuestra la eficacia», «validamos»,
«valida el modelo», «aporta evidencia de la validez») está en el cuerpo solo si el cuerpo presenta la
prueba que el instrumento pide a ese tipo de propuesta: en una herramienta de evaluación (simulador,
modelo, instrumento de medición), el contraste de sus salidas con una referencia independiente (la
condición de Sí de P2); en otra propuesta, resultados de una validación que la compara con una línea base
o una alternativa. Si el cuerpo solo muestra que la herramienta se ejecuta o produce salidas, la
afirmación no está en el cuerpo: No. Si muestra la prueba para parte de lo que se afirma, Parcial (regla
4). Una descripción de capacidades («presentamos una herramienta que permite X») no es una afirmación de
eficacia.

**Por qué.** El texto obliga a tratar la eficacia como una afirmación causal y pone en No el caso en que
«el resumen afirma un resultado que el cuerpo no muestra»; la columna Parcial está reservada a
discrepancias menores de valor o de conteo. Qué cuenta como mostrar la eficacia de una herramienta no lo
dice G6; se toma la definición que el propio instrumento da en P2, que además es la lectura conservadora.
Coincide con un defecto que P2 ya penaliza, pero cada ítem lo juzga desde su pregunta (regla 5): P2 la
validación, G6 la coherencia entre el resumen y el cuerpo.

**Alternativa.** Aceptar como eficacia lo que el propio estudio define como tal deja los valores
originales. Ninguna banda cambia con ella.

**Cambios.** Primera evaluación: `2ELB7TYN` Parcial → No, `SGGNRE7P` Sí → No, `ELY9YAAQ` Sí → Parcial,
`WYX84M93` Sí → No, `AJBUF7FZ` Parcial → No, `6IH2RRGU` Parcial → No. Segunda evaluación: `SGGNRE7P`
Parcial → No. `KGNC2NVS` conserva Sí («demonstrate the potential of our approach» con una línea base
explícita, P3 = Sí); `DHXHSJRB`, `IZT7XDB9` y `J2CF6BGT` conservan Sí porque su resumen describe
capacidades.

### R6. Tipo E frente a C sin repeticiones explícitas

**Ambigüedad.** El tipo E exige «control experimental», definido como dos o más configuraciones «con la
misma carga, el mismo entorno y repeticiones». Un *benchmark* comparativo con una sola corrida por
condición encaja en el ejemplo del tipo E pero no en la definición.

**Divergencia encontrada.** El lote B asignó E a dos comparaciones sin repeticiones informadas
(`DUEP8RSF`, `EK2P5EXC`) por el ejemplo «benchmark comparativo» y lo anotó; los lotes A y C reservaron E a
estudios con repeticiones y anotaron C como alternativa cuando el número no estaba claro (`SMADXT43`).

**Regla.** Hay repeticiones si el PDF dice que cada condición se ejecutó más de una vez, con un número o
con una expresión inequívoca. Sin repeticiones informadas no hay control experimental y el estudio que no
aporta un artefacto propio es C. La falta de repeticiones se sigue juzgando además en M2.

**Por qué.** El texto decide: la definición operativa de §4 incluye las repeticiones, la escala dice que
no informado cuenta como No, y el «benchmark comparativo» es un ejemplo de E con control experimental,
no una excepción a la definición.

**Aplicación.** `DUEP8RSF` («All the experiments ran in discrete and separate 30-minutes slots», PDF p. 4)
y `EK2P5EXC` (un valor por tratamiento en cada tabla, PDF pp. 3–9) pasan a C, con el bloque C evaluado en
su PDF (evidencia en la sección de normalización de cada ficha). `SMADXT43` sigue siendo E: el segundo
experimento dice «each run consisted of» siguiendo el procedimiento del primero, que tenía 10 corridas
(PDF pp. 4, 6), y hay distribuciones por condición; la alternativa C ya está anotada en su ficha.

**Alternativa.** Mantener E: ninguna banda cambia (las puntuaciones de rigor de los dos estudios son las
mismas con E y con C).

**Cambios.** `DUEP8RSF`: tipo E → C; E1–E4 dejan de aplicar; C1 Sí, C2 Sí, C3 Parcial, C4 Parcial.
`EK2P5EXC`: tipo E → C; C1–C4 Parcial.

### R7. Bloque M cuando se mide energía pero no se afirma un efecto

**Ambigüedad.** El bloque se aplica a quien «informe una cifra propia de energía, potencia o carbono, o
que afirme un efecto sobre ellas», y es NA si el estudio «no afirma ni informa nada» sobre ellas. Queda
sin regla el estudio que mide energía y la usa como dato, pero no imprime la cifra ni afirma un efecto.

**Divergencia encontrada.** Un solo caso, `UEGZCAUF`, que el lote C resolvió aplicando el bloque y
puntuando cada ítem por lo que el PDF describe de la medición; anotó como alternativas M1–M6 = 0 (0,47,
baja) y bloque NA (0,70, media). Los estudios que miden e imprimen la cifra sin afirmar un efecto
(`BQVSGLUX`, `Q6K44ERE`, `6IH2RRGU`, las herramientas de medición) aplican el bloque en todos los lotes,
como dice el texto.

**Regla.** El bloque se aplica si el estudio informa una cifra propia o si mide energía, potencia o
carbono como dato de su método aunque no imprima la cifra (no es un estudio que «no informa nada»). Cada
ítem se juzga por su texto: M5 es No si no hay cifra, y M6 sigue la regla R4. La regla «M1–M6 = 0» queda
para quien afirma un efecto sin cifra, como dice el instrumento.

**Por qué.** La NA del bloque exige que el estudio no informe nada sobre energía: no se cumple. Aplicar
el bloque es además la lectura conservadora frente a la NA. Poner M1–M6 = 0 extendería una regla que el
texto reserva a otro caso.

**Cambios.** Ninguno en la aplicabilidad. `UEGZCAUF` cambia M6 por R4.

## 3. Lista de cambios

Tabla que lee `consolidar.py`. «primera» remite a la ficha de `evaluaciones/`, que lleva la misma fila en
su sección de normalización; «segunda» remite a la ficha de `segundaEvaluacion/`, que no se modifica.

| Evaluación | Clave | Ítem | Original | Normalizado | Regla |
|---|---|---|---|---|---|
| primera | 2ELB7TYN | G6 | Parcial | No | R5 |
| primera | 2PLYRDJJ | M6 | No | NA | R4 |
| primera | 6IH2RRGU | G6 | Parcial | No | R5 |
| primera | AJBUF7FZ | G6 | Parcial | No | R5 |
| primera | DUEP8RSF | TIPO | E | C | R6 |
| primera | DUEP8RSF | E1 | Sí | NA | R6 |
| primera | DUEP8RSF | E2 | Sí | NA | R6 |
| primera | DUEP8RSF | E3 | Parcial | NA | R6 |
| primera | DUEP8RSF | E4 | Parcial | NA | R6 |
| primera | DUEP8RSF | C1 | — | Sí | R6 |
| primera | DUEP8RSF | C2 | — | Sí | R6 |
| primera | DUEP8RSF | C3 | — | Parcial | R6 |
| primera | DUEP8RSF | C4 | — | Parcial | R6 |
| primera | EK2P5EXC | TIPO | E | C | R6 |
| primera | EK2P5EXC | E1 | Sí | NA | R6 |
| primera | EK2P5EXC | E2 | Sí | NA | R6 |
| primera | EK2P5EXC | E3 | No | NA | R6 |
| primera | EK2P5EXC | E4 | No | NA | R6 |
| primera | EK2P5EXC | C1 | — | Parcial | R6 |
| primera | EK2P5EXC | C2 | — | Parcial | R6 |
| primera | EK2P5EXC | C3 | — | Parcial | R6 |
| primera | EK2P5EXC | C4 | — | Parcial | R6 |
| primera | ELY9YAAQ | G6 | Sí | Parcial | R5 |
| primera | KGNC2NVS | M6 | Sí | NA | R4 |
| primera | Q6K44ERE | M6 | No | NA | R4 |
| primera | RPULKEBA | M6 | Parcial | Sí | R4 |
| primera | SGGNRE7P | G6 | Sí | No | R5 |
| primera | T7P48XJA | M6 | Parcial | NA | R4 |
| primera | UEGZCAUF | M6 | No | NA | R4 |
| primera | WYX84M93 | G6 | Sí | No | R5 |
| segunda | 2PLYRDJJ | P5 | No | NA | R1 |
| segunda | 2PLYRDJJ | M6 | No | NA | R4 |
| segunda | SGGNRE7P | G6 | Parcial | No | R5 |

## 4. Efecto sobre las puntuaciones

| Clave | Evaluación | Global original | Global normalizado | Banda |
|---|---|---:|---:|---|
| `2ELB7TYN` | primera | 0,32 | 0,29 | baja (sin cambio) |
| `2PLYRDJJ` | primera | 0,85 | 0,91 | alta (sin cambio) |
| `2PLYRDJJ` | segunda | 0,81 | 0,91 | alta (sin cambio) |
| `6IH2RRGU` | primera | 0,67 | 0,64 | media (sin cambio) |
| `AJBUF7FZ` | primera | 0,69 | 0,67 | media (sin cambio) |
| `DUEP8RSF` | primera | 0,65 | 0,65 | media (sin cambio) |
| `EK2P5EXC` | primera | 0,38 | 0,38 | baja (sin cambio) |
| `ELY9YAAQ` | primera | 0,65 | 0,62 | media (sin cambio) |
| `KGNC2NVS` | primera | 0,82 | 0,81 | alta (sin cambio) |
| `Q6K44ERE` | primera | 0,76 | 0,81 | alta (sin cambio) |
| `RPULKEBA` | primera | 0,79 | 0,82 | alta (sin cambio) |
| `SGGNRE7P` | primera | 0,35 | 0,29 | baja (sin cambio) |
| `SGGNRE7P` | segunda | 0,32 | 0,29 | baja (sin cambio) |
| `T7P48XJA` | primera | 0,72 | 0,74 | media (sin cambio) |
| `UEGZCAUF` | primera | 0,62 | 0,66 | media (sin cambio) |
| `WYX84M93` | primera | 0,72 | 0,67 | media (sin cambio) |

`consolidar.py` recalcula estas cifras desde las fichas y falla si no cuadran. Tras la normalización,
`2PLYRDJJ` y `SGGNRE7P` tienen la misma puntuación global en las dos evaluaciones: la diferencia entre
evaluaciones de esos dos estudios venía entera de las ambigüedades que resuelven R1, R4 y R5. La
normalización no sustituye a la conciliación: las 16 discrepancias se concilian en `conciliacion.md`
(2026-11-18), con las reglas ya adoptadas.

## 5. Decisión de los autores (2026-11-18)

**Decisión.** Se adoptan las siete reglas tal como están en §2, sin cambios, y se adoptan antes de
conciliar, porque fijan cómo se puntúan los ítems que la conciliación tiene que resolver (entradas 1, 5,
14 y 16 de `conciliacion.md`). La normalización de §3 forma parte del registro definitivo; los resultados
originales se siguen informando al lado.

**Con qué criterios se decidió.** Para cada regla: (1) si es coherente con la redacción inscrita de la
versión 2 del instrumento: que no añada ítems, no cambie la escala ni las bandas y no contradiga el texto
de ninguna columna; (2) qué efecto tiene sobre las bandas, con su alternativa; (3) si se puede defender
sabiendo que es posterior a la aplicación. Para lo tercero pesan cuatro hechos. La versión 2 deja
expresamente para la conciliación «lo que falte por precisar», y eso es lo que hacen estas reglas, sin
tocar el instrumento. Ninguna regla cambia una banda, ni aplicada ni con su alternativa (§4). Los valores
originales se publican siempre al lado. Y las 20 fichas evaluadas después del 2026-11-14 (los 13
operacionales del lote 3 y los 7 estudios de otras fuentes) ya se puntuaron con estas reglas: no adoptar
una obligaría a reevaluar esas fichas o a dejar en la revisión dos lecturas del mismo ítem.

| Regla | Decisión | Motivo |
|---|---|---|
| R1 | Adoptar | El texto decide lo esencial: P5 se aplica «solo si la validación es un experimento comparativo», P2 enumera experimento y simulación como formas distintas de validación, y los controles de E3 solo tienen referente en una ejecución. Es la lectura que ya aplicaron los tres lotes de la primera evaluación; solo cambia la segunda evaluación de `2PLYRDJJ`. Donde el texto no decide (ejecución sin repeticiones, o PDF que no aclara si hubo ejecución), la regla elige puntuar, que es lo conservador. Como una NA sube la puntuación de los estudios computacionales (`resumen.md` §5.2), la alternativa (P5 = No) se mantiene en la sensibilidad: deja `Y2HZD6TC` en 0,750, aún alta |
| R2 | Adoptar | Pone por escrito la lectura que ya aplicaron todas las fichas: «plataforma» en singular y elemento incompleto como ausente, que es lo conservador. No cambia ningún valor; las seis alternativas Sí ya anotadas siguen en la sensibilidad |
| R3 | Adoptar | Es el texto literal de las columnas NA y de la escala («No informado cuenta como No»). No cambia ningún valor. Su precisión sobre qué es el reposo de un modelo decide la conciliación de `9E5UI9BK` M4 (`conciliacion.md`, entrada 5) |
| R4 | Adoptar | M es el bloque de «metrología de energía, potencia o carbono» y la regla 9 de §3 del instrumento separa el rigor de la metrología; juzgar en M6 diferencias de exactitud, coste o latencia mezclaría las dos puntuaciones y repetiría lo que ya juzgan G3 y G4 (regla 5). No es la lectura conservadora: cinco de los seis cambios de la primera evaluación suben la puntuación (cuatro por pasar a NA y `RPULKEBA` por pasar a Sí). Por eso la lectura literal (todas las diferencias) se mantiene como alternativa de sensibilidad; con ella ninguna banda cambia |
| R5 | Adoptar | G6 obliga a tratar una afirmación de eficacia como causal y pone en No el resumen que afirma lo que el cuerpo no muestra. Para saber qué es mostrar la eficacia de una herramienta, la regla toma la definición que el propio instrumento da en P2, no la que cada estudio se da a sí mismo, y es la lectura conservadora: los siete cambios bajan la puntuación. La frontera entre describir capacidades y afirmar eficacia sigue dependiendo de la frase (`resumen.md` §5.6); los casos dudosos llevan su alternativa en la ficha |
| R6 | Adoptar | La definición operativa de control experimental del instrumento (§4) incluye las repeticiones, y el «benchmark comparativo» es un ejemplo de tipo E, no una excepción a esa definición. Cambia el tipo de `DUEP8RSF` y `EK2P5EXC`, no su puntuación ni su banda |
| R7 | Adoptar | La NA del bloque M exige que el estudio no informe nada sobre energía; quien la mide como dato de su método no la cumple, y aplicar el bloque es además lo conservador. No cambia ningún valor (`UEGZCAUF` solo cambia por R4) |

**Aplicación.** Las 14 fichas de primera evaluación de §3 ya llevaban su sección de normalización; las 2
fichas de segunda evaluación con cambios (`2PLYRDJJ`, `SGGNRE7P`) la llevan desde esta fecha, con las
mismas filas que §3. `consolidar.py` comprueba que coinciden.

**Efecto.** El de §4: ninguna banda cambia, ni en los 49 incluidos del corpus (alta 10, media 21, baja
18) ni en los 7 de otras fuentes (alta 1, media 2, baja 4). El único cambio de banda posterior viene de la
conciliación (`LPH2JHA6`, alta → media; `conciliacion.md` y `resumen.md`).
