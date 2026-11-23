# Instrumento de evaluación de la calidad de los estudios incluidos

**Inscrito el 2026-11-14, antes de aplicarlo a ningún estudio.** Enmienda al protocolo de revisión
(`documentacion/protocoloRevisionSistematica.md`, enmienda E3). El piloto y el único ajuste de redacción
permitido se registran en `piloto.md`; la versión que se aplica a todos los incluidos es la que queda
después de ese ajuste, y el historial de git conserva la versión inscrita.

**Versión 2 (2026-11-14), ajuste único tras el piloto.** Precisa la redacción donde el piloto encontró
ambigüedades; no añade ni quita ítems salvo P5, que repite E3 para las propuestas validadas con un
experimento comparativo. Cada cambio y la ambigüedad que lo motivó están en `piloto.md` §4. No se
admiten más ajustes: lo que falte por precisar se resuelve en la conciliación y se anota.

## 1. Para qué sirve y para qué no

La evaluación mide cuánto se puede confiar en lo que cada estudio incluido aporta a P1–P3. Se usa en la
síntesis de tres maneras (sección 7): como columna de la tabla de características, como moderador en un
análisis de sensibilidad y como uno de los tres componentes de la confianza de cada hallazgo.

**No es un criterio de exclusión.** Un estudio que cumple los criterios de elegibilidad (CI1–CI5 y
ninguno de CE1–CE7) se queda en la síntesis aunque puntúe bajo. Excluir por calidad mezclaría dos
decisiones que la revisión mantiene separadas: si el estudio pertenece al alcance (elegibilidad) y cuánto
pesa su evidencia (calidad). El caso extremo, un registro sin método propio, ya lo resuelve la
elegibilidad con CE1 o no-CI4, no este instrumento.

Tampoco se usa la sede de publicación como sustituto de la calidad.

## 2. Fuentes

- Kitchenham y Charters (2007), *Guidelines for performing Systematic Literature Reviews in Software
  Engineering*, v2.3, §6.3: la evaluación de calidad como etapa propia, con listas de comprobación
  adaptadas al tipo de estudio.
- Dybå y Dingsøyr (2008), *Empirical studies of agile software development: A systematic review*, IST 50
  (doi:10.1016/j.infsof.2008.01.006): lista de comprobación de 11 preguntas para estudios empíricos
  (investigación frente a opinión, objetivos, contexto, diseño, recolección, análisis, hallazgos, valor).
  Los ítems G1–G5 adaptan esa estructura; la redacción es nuestra y no se cita literalmente.
- Para revisiones, los cuatro criterios de la base DARE del Centre for Reviews and Dissemination
  (criterios de inclusión, cobertura de la búsqueda, evaluación de la calidad de los primarios y
  descripción de los primarios), que la literatura de ingeniería de software basada en evidencia usa para
  estudios terciarios. Redacción nuestra; el texto original no se contrastó en esta etapa.
- Bloque metrológico (M): elaboración propia a partir de las debilidades que las fichas de extracción ya
  registran (`documentacion/slr/extraccion/matrizAtributoTactica.md`, «Contradicciones que no se
  alisan»): medición frente a estimación, unidades indefinidas, cifras del resumen que el cuerpo no
  reconcilia, una sola corrida, carga sin describir.

## 3. Escala y puntuación

Cada ítem se puntúa con una de cuatro respuestas:

| Respuesta | Valor | Cuándo |
|---|---:|---|
| Sí | 1 | El estudio cumple el ítem por completo, según la regla del ítem |
| Parcial | 0,5 | Lo cumple en parte, según la regla del ítem |
| No | 0 | No lo cumple, o no lo informa. **No informado cuenta como No** |
| NA | — | El ítem no aplica a este estudio, solo en los casos que la regla del ítem enumera |

Reglas generales:

1. Cada juicio lleva la página del PDF leído (`PDF p. N`) y una cita breve o una descripción precisa de
   lo que hay en esa página. Un juicio «No» por ausencia se justifica con las secciones revisadas (por
   ejemplo, «método §3 y amenazas §6, PDF pp. 4–9: no se informan repeticiones»).
2. Se juzga lo que el estudio informa en el texto leído, no lo que probablemente hizo. Un repositorio
   citado cuenta como disponible si el enlace está impreso en el PDF; no hace falta visitarlo.
3. En la duda entre dos valores se elige el menor y se anota en «Observaciones» el ítem y el valor
   alternativo. La banda que daría el valor alternativo se informa en el análisis de sensibilidad.
4. Si el caso no coincide con el texto de ninguna columna, se puntúa Parcial cuando se cumple al menos
   una de las condiciones de Sí, y No en otro caso; se anota.
5. Un mismo defecto puede afectar a más de un ítem (p. ej., G3 y G4) solo cuando cada ítem lo juzga
   desde su pregunta; se anota. La denominación «medición» o «estimación» se juzga solo en M1.
6. Puntuación de un bloque = suma de valores / número de ítems aplicables del bloque. Se informa con dos
   decimales; la banda se asigna sobre el valor sin redondear.
7. **Puntuación global** = suma de valores de todos los ítems aplicables (G + bloque de tipo + M) /
   número total de ítems aplicables.
8. Banda de calidad según la puntuación global: **alta** ≥ 0,75; **media** ≥ 0,50 y < 0,75; **baja**
   < 0,50.
9. Se informan siempre la puntuación global, la de rigor general (G más bloque de tipo) y la
   metrológica (M) por separado: un estudio puede estar bien diseñado y medir mal, o al revés.

## 4. Tipo de estudio

A cada estudio se le asigna **un** tipo principal. Si encaja en varios, manda el primero de esta lista
que se cumpla:

| Orden | Tipo | Se asigna si |
|---:|---|---|
| 1 | **R. Revisión** | Es un estudio secundario: revisión sistemática, mapeo, *survey* o revisión narrativa de literatura |
| 2 | **S. Encuesta o entrevistas** | Los datos principales son respuestas de personas (cuestionario, entrevistas) |
| 3 | **P. Propuesta con validación** | El aporte principal es un artefacto propio: herramienta, plataforma, modelo, algoritmo, simulador, marco o visión. Incluye los artículos de visión o posición sin validación (puntúan 0 en P2–P4) |
| 4 | **E. Experimento** | El aporte principal es comparar tratamientos con control experimental (experimento, benchmark comparativo) sin proponer un artefacto propio |
| 5 | **C. Estudio de caso** | Estudia un sistema o una migración en su contexto (estudio de caso, informe de experiencia) sin control experimental |

Precisiones:

- **Control experimental** = se comparan al menos dos configuraciones o versiones del mismo sistema con la
  misma carga, el mismo entorno y repeticiones. Si lo hay, el estudio es E aunque sus autores lo llamen
  «informe de experiencia». La etiqueta de los autores no decide el tipo.
- **Artefacto propio** no incluye las variantes de un sistema construidas como tratamiento (p. ej.,
  versiones de distinta granularidad) ni la versión migrada de un sistema concreto, salvo que el aporte
  declarado sea el método o la herramienta que las produce.
- Un estudio P cuya validación es un experimento comparativo puntúa también P5 (control de factores de
  confusión, mismo texto que E3).

La clase de aporte de la extracción (arquitectónica, operacional, medición, plataforma, revisión, mixta) no
es el tipo de estudio. Un estudio de clase «medición» puede ser de tipo E o P.

## 5. Ítems

### 5.1. Bloque G: todos los estudios (6 ítems)

| Ítem | Pregunta | Sí (1) | Parcial (0,5) | No (0) |
|---|---|---|---|---|
| G1 | ¿Declara el objetivo o las preguntas de investigación? | Objetivo o preguntas explícitos y evaluables. En P, el objetivo dice qué propiedad comprobable debe demostrar la validación | Objetivo genérico («mejorar la eficiencia», «presentar una herramienta que permite X») sin pregunta ni hipótesis | No se declara |
| G2 | ¿Describe el contexto lo suficiente para situar los resultados? | Los tres elementos del contexto (ver abajo) | Falta uno | Faltan dos o más |
| G3 | ¿El diseño es adecuado al objetivo? | El método puede responder todos los objetivos o preguntas declarados y se describe de forma reproducible | Adecuado para parte de los objetivos o preguntas, o adecuado pero sin detalle suficiente para repetirlo | Inadecuado (p. ej., afirma un efecto causal sin comparación) o no descrito |
| G4 | ¿Los hallazgos se enuncian con claridad y se apoyan en datos del propio estudio? | Todos los hallazgos del resumen y de las conclusiones se apoyan en datos o análisis presentados en el cuerpo | Al menos uno se apoya solo en argumentación, interpolación o datos ajenos, o el cuerpo se contradice en una cifra que no cambia la conclusión | Los hallazgos son afirmaciones sin datos propios, o el cuerpo se contradice en un hallazgo |
| G5 | ¿Discute amenazas a la validez o limitaciones? | Sección o párrafo de amenazas que cubre al menos dos tipos (interna, externa, de constructo, de conclusión), rotulados o reconocibles por su contenido | Menciona limitaciones de pasada o de un solo tipo | No las discute. El trabajo futuro no cuenta como limitación |

**Contexto de G2 según el tipo.** E, C y P: (1) sistema o dominio, (2) entorno de ejecución (hardware y
plataforma con su versión; en un simulador, la herramienta con su versión y la configuración simulada),
(3) escala (número de servicios o tamaño de la carga). La versión del sistema bajo prueba se juzga en
E4, no aquí. R: (1) tema y preguntas, (2) fuentes consultadas, (3) fecha o ventana de búsqueda. S:
(1) población o dominio, (2) período, (3) canal de recogida.

**Lectura de G3 y G4 en revisiones y encuestas.** En R, G3 juzga solo si el tipo de revisión (sistemática,
mapeo, narrativa) es adecuado a la pregunta; la reproducibilidad se puntúa en R1–R5. En R, son datos
propios la clasificación, los recuentos y la síntesis. En S, el diseño es adecuado si la pregunta es de
percepciones o prácticas declaradas; presentar opiniones como causas, o afirmar un efecto energético sin
datos de energía, se puntúa en G4.

**G6. Consistencia entre resumen y cuerpo** (todos los estudios). Una afirmación del resumen está «en
el cuerpo» si está impresa o se obtiene por aritmética directa de cifras impresas (se anota la
operación); un redondeo correcto es el mismo valor. Una afirmación de eficacia («demuestra la
efectividad») cuenta como causal. Sí: toda afirmación cuantitativa o causal del resumen está en el
cuerpo con el mismo valor, o el resumen no hace ninguna. Parcial: hay una discrepancia menor (valor
recalculado que difiere más allá del redondeo, conteo) que no cambia la conclusión. No: el resumen
afirma un resultado que el cuerpo no muestra o contradice (p. ej., promete menos energía y el cuerpo
solo informa milisegundos). Las contradicciones internas del cuerpo se juzgan en G4.

El bloque G tiene, por tanto, 6 ítems.

### 5.2. Bloque E: experimento (4 ítems)

| Ítem | Pregunta | Sí (1) | Parcial (0,5) | No (0) |
|---|---|---|---|---|
| E1 | ¿Define variables independientes (factores, niveles) y dependientes? | Ambas, con niveles | Solo una de las dos, o sin niveles | No |
| E2 | ¿Hay condición de referencia o control? | Control sin tratamiento, o un nivel declarado como referencia (versión original, configuración por defecto, nivel base del modelo) frente al que se comparan los tratamientos | Comparación entre tratamientos sin referencia declarada | No hay comparación |
| E3 | ¿Controla factores de confusión? | Al menos dos de: orden aleatorio o alternado, calentamiento, enfriamiento entre corridas, aislamiento de procesos ajenos, máquina dedicada | Uno | Ninguno informado |
| E4 | ¿El sistema bajo prueba está identificado y justificado? | Benchmark o sistema nombrado con versión (número, etiqueta o commit; un enlace sin ellos no es versión) y justificación de su elección | Nombrado sin versión o sin justificación | No identificado o de juguete sin justificación |

### 5.3. Bloque C: estudio de caso (4 ítems)

| Ítem | Pregunta | Sí (1) | Parcial (0,5) | No (0) |
|---|---|---|---|---|
| C1 | ¿Justifica el caso elegido? | Explica por qué ese caso y qué representa | Lo describe sin justificar | No |
| C2 | ¿Describe la recolección de datos? | Fuentes, instrumentos y período | Parte de ello | No |
| C3 | ¿Hay cadena de evidencia desde los datos hasta las conclusiones? | Cada conclusión remite a datos presentados | Algunas conclusiones sin datos | Conclusiones sin datos |
| C4 | ¿Delimita hasta dónde generaliza? | Declara qué se puede y qué no se puede trasladar a otros sistemas | Lo menciona sin concretar | Generaliza sin delimitar |

### 5.4. Bloque P: propuesta con validación (4 o 5 ítems)

| Ítem | Pregunta | Sí (1) | Parcial (0,5) | No (0) |
|---|---|---|---|---|
| P1 | ¿Describe la propuesta de forma que pueda reconstruirse? | Arquitectura o algoritmo, entradas, salidas y supuestos | Descripción de alto nivel sin entradas, salidas o supuestos | Solo nombre o diagrama sin explicación |
| P2 | ¿Hay validación empírica de la propuesta? | Experimento, caso o simulación que pone a prueba la propuesta con resultados. Si la propuesta es una herramienta de evaluación (simulador, modelo, instrumento), Sí exige contrastar sus salidas con una referencia independiente | Demostración o ejemplo ilustrativo sin resultados medibles, o herramienta de evaluación ejecutada sin contrastar sus salidas | No hay validación (visión, posición, marco conceptual) |
| P3 | ¿Compara con una línea base o una alternativa? | Comparación con al menos una alternativa publicada, o con una línea base explícita y justificada (incluida la condición sin la propuesta). En una herramienta de evaluación, la comparación es con otra herramienta | Comparación con la condición sin la propuesta, sin justificarla | No compara (o no hay validación) |
| P4 | ¿La validación usa un sistema realista? | Sistema real o benchmark desplegado en hardware real | Simulación o emulación que informa los valores de sus parámetros y su fuente (citada o calibrada con mediciones) | Simulación que no informa valores o fuente de los parámetros (citar solo la ecuación no basta), sistema de juguete, o no hay validación |
| P5 | ¿Controla factores de confusión? (solo si la validación es un experimento comparativo; si no, NA) | Mismo texto que E3 | Mismo texto que E3 | Mismo texto que E3 |

### 5.5. Bloque R: revisión (5 ítems)

| Ítem | Pregunta | Sí (1) | Parcial (0,5) | No (0) |
|---|---|---|---|---|
| R1 | ¿Describe criterios de inclusión y exclusión adecuados? | Ambos tipos explícitos y coherentes con la pregunta | Explícitos pero vagos, o solo uno de los dos tipos | No |
| R2 | ¿Es probable que la búsqueda cubra los estudios pertinentes? | Cadena reportada, fecha o ventana de búsqueda, y al menos dos bases distintas (no dos interfaces del mismo editor), o una base más bola de nieve descrita o cuantificada | Cadena reportada en una sola base, varias bases sin cadena, o falta la fecha | No se describe la búsqueda |
| R3 | ¿Evalúa la calidad de los estudios primarios? | Con un instrumento explícito | La menciona sin instrumento o sin resultados | No |
| R4 | ¿Describe los estudios primarios? | Lista que identifica a todos los primarios (tabla, anexo o paquete) con datos básicos (año, tipo, aporte) | Lista sin datos, o datos agregados sin lista | No |
| R5 | ¿Declara el método de síntesis? | Método nombrado y pasos descritos. En un mapeo, una clasificación con esquema declarado y pasos descritos cuenta como método nombrado | Se infiere del texto sin declararse | No |

Para R no se aplica el bloque M. Una revisión no aporta evidencia primaria independiente de sus
primarios: su uso en la síntesis se regula en la sección 7.

### 5.6. Bloque S: encuesta o entrevistas (4 ítems)

| Ítem | Pregunta | Sí (1) | Parcial (0,5) | No (0) |
|---|---|---|---|---|
| S1 | ¿Describe la población y el muestreo? | Población objetivo, método de muestreo y criterios | Parte de ello | No |
| S2 | ¿El instrumento está disponible o descrito? | Todos los instrumentos (cuestionario y guion) publicados, en anexo o enlazados en el PDF | Descrito sin publicarlo | No |
| S3 | ¿Informa tamaño de muestra y tasa de respuesta? | Tamaño y tasa de respuesta; con muestreo abierto, tamaño más número de contactados o canal y alcance de la difusión | Solo el tamaño | Ninguno |
| S4 | ¿Describe el análisis de los datos? | Un método nombrado (estadístico o de codificación) por cada tipo de dato que sostiene hallazgos | Solo descriptivo sin método | No |

### 5.7. Bloque M: metrología de energía, potencia o carbono (7 ítems)

**Cuándo se aplica.** A todo estudio de tipo E, C, P o S que informe una cifra propia de energía,
potencia o carbono, o que afirme un efecto sobre ellas. Si lo afirma pero no informa ninguna cifra
propia, el bloque se aplica y M1–M6 puntúan 0. Si el estudio no afirma ni informa nada sobre energía,
potencia o carbono (p. ej., un artículo de posición sobre circularidad), el bloque entero es NA. Nunca
se aplica a tipo R. A tipo S solo se le aplica si mide algo, lo que es raro: si sus datos sobre energía
son opiniones, el bloque es NA y se anota. Un simulador o un modelo que calcula energía o potencia (p. ej., con una
fórmula de potencia) sí aplica el bloque, con las lecturas para modelos que dan M1–M4.

| Ítem | Pregunta | Sí (1) | Parcial (0,5) | No (0) | NA |
|---|---|---|---|---|---|
| M1 | ¿Declara la fuente de la cifra y su alcance? | Nombra el instrumento físico (modelo) o el software (RAPL, Kepler, Scaphandre, PowerJoular, CodeCarbon…) o el modelo o simulador con los valores y la fuente de sus parámetros, **y** dice qué cubre (paquete de CPU, DRAM, máquina, contenedor, servicio) **y** si lo trata como medición o como estimación (basta con que alguna sección lo declare) | Fuente nombrada solo por su clase («medidor físico»), o falta el alcance, o el alcance es incompatible entre secciones, o la llama medición y estimación sin aclararlo, o un modelo sin valores de parámetros | No declara la fuente | — |
| M2 | ¿Repite las corridas e informa la dispersión? | Repeticiones (≥ 3) y dispersión (desviación típica, IC, cuartiles o diagrama de caja) por condición (cada combinación de niveles que se informa o se compara) | Repeticiones sin dispersión, dispersión solo agregada, o dispersión sin decir cuántas corridas | Una sola corrida o no informado | Modelo analítico declarado determinista: NA. Si no se declara determinista, se trata como estocástico y cuentan las semillas como repeticiones |
| M3 | ¿Controla y describe la carga? | Generador o traza, perfil (tasa, usuarios o concurrencia) y duración; con carga cerrada, el número de peticiones sustituye a la duración, pero hace falta la tasa o la concurrencia. En un simulador, la carga simulada con los mismos datos. Solo cuenta lo impreso en el PDF | Parte de ello | No | Estudio que solo modela energía sin ejecutar ni simular carga, y lo declara: NA |
| M4 | ¿Controla la línea base de energía? | (a) Reposo medido con cifra o descontado, o (b) aislamiento con al menos dos medidas concretas (máquina dedicada, procesos ajenos detenidos, sin conexiones remotas). En un modelo o simulador: declara y justifica el consumo en reposo del modelo | Una sola medida de aislamiento, o reposo observado sin cifra, o reposo del modelo declarado sin justificar | No | Mismo caso que M3 |
| M5 | ¿Usa unidades correctas y una unidad funcional declarada? | Energía en J o Wh y potencia en W, usadas correctamente, **y** una unidad de trabajo escrita junto a las cifras o declarada como tal (por petición, por tarea, por ventana fija) | Unidades correctas con la unidad funcional solo inferible del método | Unidades indefinidas o mal usadas (p. ej., «W» por energía, «w/h»), sin unidad funcional, o no hay cifra | — |
| M6 | ¿Analiza estadísticamente las diferencias que afirma? (se juzga sobre las diferencias del resumen y de las conclusiones) | Prueba de hipótesis o IC sobre cada una de esas diferencias, con tamaño de efecto | Prueba sin tamaño de efecto, solo IC, o alguna diferencia apoyada solo en medias | Solo medias o porcentajes | No afirma ninguna diferencia entre condiciones: NA |
| M7 | ¿Están disponibles los artefactos? | Enlace impreso a código, datos o paquete de replicación | Ofrece los datos o el código «a petición» o enlaza solo una parte | No | — |

## 6. Procedimiento

1. **Quién.** Cada estudio incluido se evalúa una vez, sobre el PDF registrado en Zotero (biblioteca de
   grupo `Tesis-Timbi-Chuqui`). La ficha de extracción sirve para orientarse, pero cada juicio se
   comprueba en el PDF. Una muestra aleatoria del 20 % (`muestraSegundaEvaluacion.md`, inscrita antes de
   aplicar el instrumento) se evalúa por segunda vez de forma independiente, sin consultar la primera
   evaluación ni el piloto. (Procedimiento precisado el 2026-11-14, antes de la aplicación; los ítems y
   las reglas de puntuación no cambian.)
2. **Registro.** Una ficha por estudio con la plantilla de la sección 8, en
   `documentacion/slr/calidad/evaluaciones/<CLAVE>.md`; las segundas evaluaciones, en
   `documentacion/slr/calidad/segundaEvaluacion/<CLAVE>.md`.
3. **Acuerdo.** Sobre la muestra evaluada dos veces, antes de conciliar, se calcula el porcentaje de
   acuerdo por ítem (sobre las respuestas Sí, Parcial, No, NA), la diferencia media de la puntuación
   global y el kappa ponderado cuadrático sobre las tres bandas. Se informan en `calidad/acuerdo.md`.
4. **Conciliación.** Cada diferencia la resuelven los autores por consenso con el PDF delante; el valor
   conciliado y su motivo quedan en `calidad/conciliacion.md`. La puntuación que se usa en la síntesis es
   la conciliada donde la hay y la de la evaluación única en el resto.
5. **Versión leída.** Se anota: «publicada» si el PDF lleva aviso editorial o el DOI de la sede;
   «preprint (cuál)» si lleva cabecera de repositorio (arXiv, HAL, Research Square, manuscrito
   aceptado); «no determinable» si no lleva ninguna, y se trata como preprint en la sensibilidad. No
   cambia la puntuación.
6. **Qué estudios.** Todos los incluidos tras la elegibilidad a texto completo
   (`documentacion/slr/elegibilidad/registro.csv`, destino `incluido`), con texto disponible.

## 7. Uso en la síntesis

1. **Tabla de características.** Columna con tipo, banda y las tres puntuaciones (global, rigor,
   metrología).
2. **Sensibilidad.** Cada hallazgo de la síntesis se vuelve a enunciar sin los estudios de banda baja y
   sin los leídos en preprint. Si el hallazgo cambia, se dice.
3. **Confianza por hallazgo.** Se combina el número de estudios independientes que lo sostienen, su
   calidad y su coherencia:
   - **Alta:** al menos tres estudios independientes, al menos dos de banda alta, sin contradicciones.
   - **Media:** al menos dos estudios independientes con al menos uno de banda media o alta, o
     contradicciones que los propios estudios explican (p. ej., por la carga).
   - **Baja:** un solo estudio, solo estudios de banda baja, o contradicciones sin explicar.
   Estudios del mismo grupo y la misma línea (p. ej., DRACeo y PISCO) cuentan como uno.
4. **Revisiones.** Las revisiones incluidas (tipo R) aportan contexto, términos y candidatos para la
   bola de nieve. No suman como estudio independiente a un hallazgo que también sostienen sus propios
   primarios. Su banda se informa igual.

## 8. Plantilla de evaluación

```markdown
# Calidad · `<CLAVE>` · <evaluador>

**Estudio:** <autores, año, título>
**PDF leído:** <adjunto de Zotero>, <páginas>, versión <publicada | preprint (cuál)>
**Tipo:** <R | S | P | E | C>, porque <regla de la sección 4 que se aplicó>
**Bloque M:** <aplica | NA, porque …>

| Ítem | Respuesta | Valor | Evidencia (PDF p. N) |
|---|---|---:|---|
| G1 | | | |
| G2 | | | |
| G3 | | | |
| G4 | | | |
| G5 | | | |
| G6 | | | |
| <bloque de tipo> | | | |
| M1 … M7 | | | |

**Rigor (G + tipo):** x,xx (suma / n)
**Metrología (M):** x,xx (suma / n) o NA
**Global:** x,xx → banda <alta | media | baja>

**Observaciones:** dudas de aplicación; para cada ítem donde se eligió el valor menor (regla 3), el
valor alternativo y la banda global que daría.
```
