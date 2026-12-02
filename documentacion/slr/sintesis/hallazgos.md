# Hallazgos de la síntesis

**Fecha:** 2026-11-14; bandas y grupo 6 actualizados el 2026-11-18. **Método:** `metodo.md` (síntesis temática, sin combinación de efectos). Cada
hallazgo dice lo que el manuscrito puede afirmar hoy, con los estudios que lo sostienen (clave y página
del PDF según su ficha de extracción en `../extraccion/`, `../bolaDeNieve/fichas/` o
`../busquedaSuplementaria/fichas/`), su confianza y su sensibilidad. Ninguna cifra de un estudio es un
resultado de la tesis; las cifras se citan como las dicen sus autores y nunca se suman ni se promedian.

**Estado de lo que sostiene cada hallazgo.** Todas las decisiones de elegibilidad son propuestas
pendientes de la confirmación de los autores (E2.3). Las bandas de calidad son las definitivas: las de la
primera evaluación con las reglas de aplicación adoptadas y, en los 10 estudios de la muestra, conciliadas
(`../calidad/conciliacion.md`, 2026-11-18; la conciliación solo cambia la banda de `LPH2JHA6`, de alta a
media). Un cambio en la elegibilidad puede cambiar la confianza de un hallazgo; por eso cada uno da su
sensibilidad.

## 1. Reglas que se aplican

**Confianza** (`../calidad/instrumento.md` §7.3):

- **Alta:** al menos tres estudios independientes, al menos dos de banda alta, sin contradicciones.
- **Media:** al menos dos estudios independientes con al menos uno de banda media o alta, o
  contradicciones que los propios estudios explican (p. ej., por la carga).
- **Baja:** un solo estudio, solo estudios de banda baja, o contradicciones sin explicar.

**Estudios independientes.** Cuentan como uno los del mismo grupo y la misma línea
(`../calidad/resumen.md` §4 y §7): grupo 1 `44ALZ2L7`+`9E5UI9BK`; grupo 2 `6IH2RRGU`+`AJBUF7FZ`+`G8UK2MG7`;
grupo 3 `Q6K44ERE`+`UEGZCAUF`; grupo 4 `NWDYEGS9`+`R3BKH983`+`SENWCA8L`; grupo 5 `KEFHR37J`+`LDK3MY44`;
grupo 6 `LPH2JHA6`+`PADJYJWH` (decisión de los autores del 2026-11-18, `../calidad/resumen.md` §4;
contarlos por separado no cambia la confianza de ningún hallazgo); y `BS211`+`BS212`. Un grupo aporta la mejor banda de sus miembros que sostienen el
hallazgo. Las revisiones (`MP2NQLGA`, `YIT7ZVC9`, `BS299`) y la encuesta (`9NQPJE64`, prácticas
declaradas) dan contexto y no suman como estudio independiente.

**Otras fuentes.** Los 8 estudios incluidos por otros métodos (`BN006`, `BN090`, `BS088`, `BS155`,
`BS211`, `BS212`, `BS213`, `BS299`) se marcan **[OF]**. La confianza se da primero solo con el corpus de Scopus y,
si cambia, también con ellos.

**Sensibilidad** (`../calidad/instrumento.md` §7.2): cada hallazgo se vuelve a enunciar (a) sin los
estudios de banda baja y (b) sin los leídos en preprint o en versión no determinable. En el corpus son
preprint `2PLYRDJJ`, `44ALZ2L7`, `6IH2RRGU`, `DHXHSJRB`, `ELY9YAAQ`, `G8UK2MG7`, `LPH2JHA6`,
`MP2NQLGA`, `PADJYJWH`, `PXXW2JPD`, `R3BKH983`, `SMADXT43`, `WYX84M93` y `YIT7ZVC9`, y no determinable
`DC4ZMY4T`, `ETCED4GD`, `SGGNRE7P` y `VYPWIQ5W`; de las otras fuentes, `BN006`, `BN090` y `BS088`. Nueve
incluidos están en el borde de banda (`../calidad/resumen.md` §3); donde uno de ellos decide la confianza,
se dice.

Notación: banda y versión entre paréntesis (A/M/B = alta/media/baja; pub./prep./n. d.).

## 2. Atributos y métricas (P1)

### H1. La energía se obtiene casi siempre de la máquina o del paquete de CPU, y la cifra por servicio o contenedor es una atribución estimada sin patrón de referencia

**Afirmación.** En los estudios incluidos la energía se mide u obtiene a nivel de máquina o de CPU y
DRAM (RAPL por software o vatímetro); cuando se da por contenedor, servicio o petición, es una atribución
por software (Kepler, Scaphandre, eBPF sobre RAPL) cuya exactitud no se ha contrastado con una referencia
independiente.

**Estudios.**
- `LPH2JHA6` (M, prep.): energía de la máquina con PowerStat sobre RAPL, «not per service» (PDF p. 5, 10).
- `PXXW2JPD` (M, prep.): paquete de CPU y DRAM con EnergiBridge; red y almacenamiento excluidos y
  «abstracting per-service accounting» (PDF p. 3–4, 7).
- `PADJYJWH` (A, prep.): energía del sistema con Scaphandre sobre RAPL; ninguna métrica por servicio
  (PDF p. 4, 10).
- `BQVSGLUX` (M, pub.): Kepler «does not consistently produce satisfactory power usage metrics for
  container power attribution» (PDF p. 1); la suma de energía de los contenedores supera la del nodo
  (PDF p. 3).
- `T7P48XJA` (M, pub.): atribución por hilo desde RAPL; «a golden standard for power attribution in case
  of workloads co-location does not exist» (PDF p. 17).
- `G8UK2MG7` (A, prep.): Scaphandre «estimates per-process CPU power» y la atribución a spans es una
  estimación (PDF p. 4, 6).
- `SMADXT43` (A, prep.): Kepler, con imprecisiones de atribución que el propio estudio declara (PDF p. 4,
  8).
- `NS7ULEKG` (M, pub.): Kepler usa contadores y modelos «to estimate energy consumption» (PDF p. 2–3).
- Contexto: `YIT7ZVC9` (revisión, A, prep.) clasifica 20 primarios como estimación lógica y 4 como
  medición física (PDF p. 12).

**Líneas independientes:** 7 (`LPH2JHA6`/`PADJYJWH` cuentan como una). **Banda:** alta en 3 líneas.
**Coherencia:** coherentes en que la atribución por contenedor es estimación. `BQVSGLUX` se contradice en
qué nivel es exacto: «accurate results at cluster- but not individual-container levels» (PDF p. 5–6) frente
a «Kepler's strengths in providing fine-grained energy data for containers and pods, but also […]
limitations in accurately measuring host-level metrics» (PDF p. 6). La contradicción no afecta a que la
atribución sea una estimación, pero sí impide afirmar con este corpus en qué nivel Kepler es más exacto.

**Confianza: alta** para la afirmación tal como está; **baja** para cualquier afirmación sobre la
exactitud relativa de Kepler por nivel.

**Sensibilidad.** (a) Sin banda baja: no cambia (ninguno es de banda baja). (b) Sin preprint: quedan
`BQVSGLUX`, `T7P48XJA` y `NS7ULEKG`, los tres de banda media: el hallazgo se mantiene con confianza
**media** (no quedan dos de banda alta). `T7P48XJA` está en el borde de banda (0,74).

### H2. Los estudios llaman a la misma cifra medición y estimación

**Afirmación.** Dentro de un mismo estudio, la cifra de energía obtenida por software se llama
«medición» en el método y «estimación» en las amenazas o el trabajo relacionado. La denominación del
estudio no sirve para clasificar la fuente; hay que leer el instrumento.

**Estudios.** `LPH2JHA6` (M, prep.): «Measured with Powerstat» (PDF p. 4) y «software-based estimation
tools rather than precise measurements» (PDF p. 10). `PADJYJWH` (A, prep.): «measured in joules» (PDF
p. 4) y «approximate the energy consumption in this way» (PDF p. 10). `SMADXT43` (A, prep.): «collected
using Kepler» (PDF p. 4) y «practical energy estimation» (PDF p. 8). `NS7ULEKG` (M, pub.): «energy
measurements» (PDF p. 6) y estimación con modelos (PDF p. 2–3). `DHXHSJRB` (M, prep.): «systematic CPU and
DRAM power measurements» (PDF p. 1) y «use RAPL to estimate power» (PDF p. 4).

**Líneas:** 4. **Banda alta:** 2 (`LPH2JHA6`/`PADJYJWH`, `SMADXT43`). **Coherencia:** sin contradicción.
**Confianza: alta.**

**Sensibilidad.** (a) Sin banda baja: no cambia. (b) Sin preprint: solo queda `NS7ULEKG`: **baja**. La
matriz de extracción registra el mismo doble uso en otros estudios (`BQVSGLUX`, `UEGZCAUF`, `Q6K44ERE`,
`AJBUF7FZ`; `../extraccion/matrizAtributoTactica.md`), que no se recuentan aquí porque la
matriz no da la página de cada frase.

### H3. La elección de la unidad funcional condiciona la conclusión: energía total frente a energía por unidad de trabajo

**Afirmación.** Elegir la energía total o la energía por petición (o la marginal frente a la global)
lleva a conclusiones distintas sobre la misma táctica; una táctica puede bajar la energía por petición y no
la total.

**Estudios.** `SMADXT43` (A, prep.): el modo rápido baja la energía por petición entre un 4 % y un 15 %,
pero aumenta las compilaciones entre un 4 % y un 29 % en la misma ventana y la energía total «is not
consistently saved» (PDF p. 7). `2PLYRDJJ` (A, prep.): la métrica global y la marginal llevan a
estrategias de colocación distintas; la marginal favorece la consolidación (PDF p. 3–4). `PXXW2JPD`
(M, prep.): las métricas normalizadas «reveal clearer structural differences than raw kJ totals» (PDF
p. 6–7), aunque no imprime sus valores.

**Líneas:** 3. **Banda alta:** 2. **Coherencia:** sin contradicción (cada uno muestra la dependencia en un
contexto distinto). **Confianza: alta.**

**Sensibilidad.** (a) Sin banda baja: no cambia. (b) Sin preprint: **no queda ningún estudio del corpus**;
el hallazgo no tiene sustento en versiones publicadas. [OF] `BS155` (A, pub.) usa J por 1.000 registros
ofrecidos y muestra que la potencia del clúster no depende de la colocación ni de las réplicas con un
modelo lineal y nodos encendidos (PDF p. 8, 11), pero no compara unidades funcionales: no repone el
hallazgo.

### H4. Observar el sistema cuesta energía, y el costo depende de la herramienta

**Afirmación.** Desplegar herramientas de monitorización o de trazas aumenta la energía del sistema
observado; la magnitud depende de la herramienta y de su configuración.

**Estudios.** `LUA9TF6L` (A, pub.): con un vatímetro Watts Up Pro, las cuatro herramientas tienen huella
energética, «Netdata being the most energy-efficient tool and Zipkin the least one» (PDF p. 8, 11).
`G8UK2MG7` (A, prep.): activar OpenTelemetry aumentó la energía del experimento un 59,1 % sobre la línea
base sin instrumentar, y el posproceso de Spanergy un 15,2 % (PDF p. 1, 7). `WYX84M93` (M, prep.): el
muestreo alto de trazas aumenta la energía total (PDF p. 13–14), con porcentajes que la ficha no
reconcilia.

**Líneas:** 3 (`LUA9TF6L` es de otra línea que el grupo 3). **Banda alta:** 2. **Coherencia:** coherentes en
la dirección; las magnitudes no son comparables (montajes distintos) y `WYX84M93` tiene cifras no
reconciliadas (`../extraccion/matrizAtributoTactica.md`, «Contradicciones»). **Confianza: alta** para la
dirección; ninguna magnitud es generalizable.

**Sensibilidad.** (a) Sin banda baja: no cambia. (b) Sin preprint: solo `LUA9TF6L`: **baja**.

## 3. Tácticas de diseño y de comunicación (P2, diseño)

### H5. Repartir la misma funcionalidad en más servicios tiende a gastar más energía sin réplicas, pero la dirección cambia con la descomposición y con el escalado

**Afirmación.** Sin escalado horizontal, más servicios para la misma funcionalidad suelen consumir más
energía o potencia; dos condiciones lo invierten según los propios estudios: una descomposición con
servicios sobrecargados y el escalado con réplicas.

**Estudios.**
- `LPH2JHA6` (M, prep.): «allocating the same functionality over more services will consume more
  energy», «But: bad decompositions with overloaded services can consume more energy than fine-grained
  ones» y, sin escalado horizontal, energía y tiempo de respuesta no están en conflicto (PDF p. 9). En Train
  Ticket, coarse 3,53 kJ, medium 4,48 kJ y fine 3,99 kJ (PDF p. 6): el nivel intermedio es el que más gasta.
- `VYPWIQ5W` (M, n. d.): sin réplicas la versión de microservicios consume más que el monolito; al escalar,
  es más eficiente que el monolito replicado (PDF p. 1, 9); «the migration is worthwhile only when the user
  requests saturate the monolith» (PDF p. 10).
- `KDH5VCPR` (M, pub.): en un Raspberry Pi 4, los microservicios tienen un 3,0 % más de potencia media que
  el monolito (menos en C++) y un 14,9 % más de potencia pico (PDF p. 4, 6–7); mide potencia, no energía.
- `CMBRXCGG` (B, pub.): el controlador SDN contenedorizado tiene un pico de 30,37 W frente a 27,85 W sin
  Docker (PDF p. 10).
- `EK2P5EXC` (B, pub.): «Despite the complexity of the split, microservices are more efficient» (PDF p. 9)
  frente a «they may not always be more efficient than monolithic architectures» (PDF p. 10).

**Líneas:** 5. **Banda alta:** ninguna; la mejor es media (`LPH2JHA6`, `VYPWIQ5W`, `KDH5VCPR`). **Coherencia:** la dirección general coincide en
`LPH2JHA6`, `KDH5VCPR`, `CMBRXCGG` y `VYPWIQ5W` sin réplicas; las excepciones las explican los propios
estudios (sobrecarga de servicios, escalado). `EK2P5EXC` se contradice a sí mismo y no lo explica.
**Confianza: media.**

**Sensibilidad.** (a) Sin banda baja: quedan `LPH2JHA6`, `VYPWIQ5W` y `KDH5VCPR`: sigue **media**.
`LPH2JHA6` está en el borde de banda (0,74, a medio punto de alta); con banda alta la confianza no cambia.
(b) Sin preprint ni no determinable: quedan `KDH5VCPR` (potencia, no energía) y los dos de banda baja:
**baja**. (a) y (b) juntos: solo `KDH5VCPR`: **baja**. `KDH5VCPR` está en el umbral de banda (0,50).

### H6. El efecto energético de las tácticas de diseño depende de la carga

**Afirmación.** Las tácticas y decisiones de diseño evaluadas no tienen un efecto energético fijo: su
signo o su tamaño cambian con el nivel de carga, y en carga baja casi ninguna ahorra.

**Estudios.** `PADJYJWH` (A, prep.): «Request load moderated the effectiveness of reducing energy
consumption» (PDF p. 1); «most techniques do not seem to reduce energy consumption when the load is low,
but they all reduce energy consumption when the load is medium or high» (PDF p. 5). `LPH2JHA6` (M, prep.):
pasar de 40 a 400 peticiones/s sube la energía un 23 % (PDF p. 1, 8), más que el efecto de la granularidad
(13 %, PDF p. 1). `VYPWIQ5W` (M, n. d.): la migración compensa solo cuando las peticiones saturan el
monolito (PDF p. 10). `SMADXT43` (A, prep.): el ahorro por petición del modo rápido depende
«on the cluster and load» (PDF p. 7).

**Líneas:** 3 (`PADJYJWH` y `LPH2JHA6` cuentan como una; `DUEP8RSF`, que aportaba una cuarta, quedó
excluido al confirmar la elegibilidad). **Banda alta:** 2. **Coherencia:** sin
contradicción. **Confianza: alta.** [OF] `BS155` (A, pub.) añade la misma dependencia para la reducción de
mensajes (H8).

**Sensibilidad.** (a) Sin banda baja: no cambia. (b) Sin preprint ni no determinable: **no queda ningún
estudio del corpus**; con [OF] solo `BS155`: **baja**. El hallazgo depende enteramente de versiones no
publicadas del corpus.

### H7. Caché: ahorro observado en condiciones concretas, con resultados que dependen de la carga y del entorno

**Afirmación.** La caché de lecturas redujo la energía en los estudios que la evaluaron, pero solo en
algunas condiciones (carga media o alta; patrón de uso; entorno local frente a nube).

**Estudios.** `PADJYJWH` (A, prep.): P3 (caché de lecturas) reduce la energía al menos en un nivel de
carga, dentro del máximo del 5,6 % de todas las técnicas, y se recomienda si «requests often read similar
data» (PDF p. 1, 3, 5); su paquete de replicación solo implementa la caché en el *frontend*, no «per
service» como dice el artículo (corrección de la ficha). `NS7ULEKG` (M, pub.): caché Redis en cada agente
con TTL de 10 min; «the optimal caching parameters depend on the specific expected usage» (PDF p. 5) y la
caché es «less efficient in the FABRIC environment» que en local (PDF p. 7). `EK2P5EXC` (B, pub.): ensaya
una caché Redis «storing frequently requested outputs» (PDF p. 7) con CodeCarbon. [OF] `BS211` (B, pub.)
incluye la caché en una reducción conjunta del 18–22 % sin método (PDF p. 2).

**Líneas:** 3 en el corpus. **Banda alta:** 1. **Coherencia:** coherentes en que el efecto es
condicional. **Confianza: media.** Con [OF] no cambia (`BS211` no aporta evidencia utilizable).

**Sensibilidad.** (a) Sin banda baja: `PADJYJWH` y `NS7ULEKG`: sigue **media**. (b) Sin preprint:
`NS7ULEKG` y `EK2P5EXC`: **media** (dos líneas, una de banda media). (a) y (b): solo `NS7ULEKG`: **baja**.

### H8. Agregación de llamadas y tamaño de la carga útil: evidencia escasa y condicionada

**Afirmación.** Solo un estudio del corpus mide la agregación de peticiones (*request bundle*) y uno la
reducción de la carga útil por compresión; ninguno de los dos da un efecto incondicional. La reducción de
bytes no se traduce por sí sola en menos energía.

**Estudios.** `PADJYJWH` (A, prep.): P2 (*request bundle*) reduce la energía al menos en un nivel de carga
(PDF p. 1, 5); el artículo agrupa tres peticiones y el generador de carga del paquete agrupa dos
(corrección de la ficha). `NS7ULEKG` (M, pub.): la compresión gzip, aplicada solo con carga útil mayor de
100 bytes (PDF p. 6), sube la energía de 1174,316 J a 1348,404 J en el arquetipo DvTTP local, con
significancia negativa (PDF p. 7).

[OF] `BS155` (A, pub.): el filtro del gateway reduce los bytes un 57,4 % (PDF p. 13), pero con la política
HPA la potencia solo baja un 2,8 % a 50.000 registros/s y un 13,1 % a 10.000 (PDF p. 16): «Filtering alone
saves power when it lowers the HPA replica count […] but hardly at all once HPA is at its maximum» (PDF
p. 17). Mide en CPU un costo fijo por mensaje gRPC (67,1 de 95,2 µs, PDF p. 10) y por sondeo (6,13 ms
frente a 7,0 µs por registro, PDF p. 10–11), que es el mecanismo que justificaría agregar, pero no mide una
agregación de llamadas entre servicios y su potencia es de modelo. `BS211` (B, pub.) afirma, sin método, que
la agregación en la pasarela entra en el 18–22 % conjunto y que Avro o Protobuf reducen la energía de
transmisión (PDF p. 2, 6). `BS212` (B, pub.) mantiene constante la carga útil a propósito (PDF p. 8).
`BS213` (B, pub.) colapsa y agrupa las peticiones del cliente hacia la pasarela, no entre servicios, y da
solo rangos sin método de peticiones, latencia y CPU (PDF p. 5–6); no aporta evidencia energética.

**Líneas:** 1 por táctica en el corpus. **Confianza: baja** para la agregación y para la carga útil. Con
[OF], el condicionamiento a las réplicas tiene un estudio de banda alta (`BS155`) más `NS7ULEKG` en la misma
dirección (efecto condicional): **media** para «reducir bytes o mensajes no reduce por sí solo la
energía; depende de que cambie el trabajo o las réplicas».

**Sensibilidad.** (a) Sin banda baja: no cambia. (b) Sin preprint: desaparece la agregación del corpus
(`PADJYJWH` es preprint); la carga útil queda en `NS7ULEKG` (baja) y, con [OF], `BS155`.

### H9. Granularidad y fusión de servicios: factor medido, no refactorización con condición

**Afirmación.** La granularidad se ha estudiado como factor experimental (fusionar o dividir servicios
para construir variantes) y como acción de búsqueda sobre un modelo, no como una refactorización con
condición de activación medida en un sistema.

**Estudios.** `LPH2JHA6` (M, prep.): tres niveles «by merging or splitting services» (PDF p. 1); sin
umbral de activación (ficha, «Condición»). `KGNC2NVS` (A, pub.): sobre modelos UML/LQN con potencia
estimada, la acción más frecuente es retirar nodos y sugiere fusionar CAPTCHA y login (PDF p. 9).
`9NQPJE64` (encuesta, M, pub.): el 22,4 % de los entrevistados declara consolidar servicios y el 16,4 % de
los encuestados reducir la comunicación entre servicios (PDF p. 7); son prácticas declaradas, no medidas.
`QTP7YREF` (B, pub.) propone consolidar servicios «chatty» sin datos (PDF p. 3–4).

**Líneas:** 2 primarios con evidencia (`LPH2JHA6`, de banda media, y `KGNC2NVS`, de banda alta). **Coherencia:**
coherentes en lo que afirman (que el tema existe como factor y como acción), no en un efecto. **Confianza:
media** para la afirmación descriptiva.

**Sensibilidad.** (a) Sin banda baja: no cambia. (b) Sin preprint: solo `KGNC2NVS` (modelo, no medición):
**baja**.

### H10. Degradación funcional y componentes opcionales

**Afirmación.** Desactivar o simplificar funcionalidad en ejecución (modo degradado, componentes
opcionales) reduce la energía por petición, con pérdida de calidad y con efecto rebote.

**Estudios.** `SMADXT43` (A, prep.): 4–15 % menos energía por petición, pérdida de calidad del documento
y rebote del 4–29 % en el número de compilaciones (PDF p. 5, 7). [OF] `BN090` (M, prep.): el *brownout*
desactiva de media entre el 10 % y el 11 % de los microservicios (PDF p. 12), pero los autores atribuyen el
ahorro sobre todo a pasar hosts ociosos a bajo consumo (PDF p. 11), de modo que no aísla el efecto de la
desactivación. [OF] `BN006` (B, prep.) propone componentes opcionales y versiones de bajo consumo sin
medir (PDF p. 8–9, 13).

**Confianza: baja** (un solo estudio con medición en el corpus; las [OF] no aíslan el efecto).
**Sensibilidad:** sin preprint no queda ninguno.

## 4. Tácticas operacionales (P2, operación)

### H11. Las mayores reducciones de energía proceden de decisiones de despliegue, no del diseño de los servicios

**Afirmación.** En los estudios operacionales, el ahorro procede de consolidar carga en menos
servidores, apagar nodos, ajustar réplicas o cuotas de CPU y elegir plataforma; son decisiones que
cambian la energía sin tocar el diseño, y el tamaño de su efecto iguala o supera el de las tácticas de
diseño medidas.

**Estudios.**
- `2PLYRDJJ` (A, prep.): la métrica marginal favorece la consolidación, que permite «switch off the other
  ones» (PDF p. 4).
- `F7QU7NSA` (B, pub.): consolidar servicios en menos servidores y apagar el resto reduce la potencia (PDF
  p. 2, 11–13).
- `BDEJJIN8` (B, pub.): escalado horizontal y vertical y activación de servidores cambian el coste
  energético en el modelo (PDF p. 4–5).
- Grupo 4: `R3BKH983` (M, prep.) atribuye el ahorro a que «resource consolidation strategies inherently
  boost utilization and reduce energy waste» (PDF p. 14); `NWDYEGS9` (B, pub.): la energía total sube con
  los nodos por el consumo en reposo (PDF p. 11).
- `VYPWIQ5W` (M, n. d.): «the service replication strategy has a significant impact on performance,
  availability, and energy usage» (PDF p. 10).
- Grupo 1: `44ALZ2L7` (B, prep.): más redundancia sube la potencia (matriz de extracción; cifras del
  resumen y del cuerpo no reconciliadas, PDF p. 1, 19).
- [OF] `BS155` (A, pub.): «most of the energy saving comes from choosing replica counts […] and from
  powering down an unused node» (PDF p. 20); `BN090` (M, prep.): ahorro conjunto al combinar *brownout*,
  aplazamiento de cargas por lotes y consolidación, sin separar la contribución de cada mecanismo (PDF
  p. 11–12); `BS212` (B, pub.): con plataforma fija la energía normalizada pasa de 0,50 a
  0,68, el mayor efecto de la ablación (PDF p. 10).

**Líneas en el corpus:** 6. **Banda:** alta 1 (`2PLYRDJJ`), media 2 (grupo 4 por `R3BKH983`,
`VYPWIQ5W`). **Coherencia:** sin contradicción en la dirección. Casi toda la evidencia es de modelo o
simulación (`../calidad/resumen.md` §2). **Confianza: media.** Con [OF], `BS155` añade una segunda línea
de banda alta y `BN090` una de banda media: **alta** con las otras fuentes.

**Sensibilidad.** (a) Sin banda baja: `2PLYRDJJ`, `R3BKH983`, `VYPWIQ5W`: sigue **media**. (b) Sin
preprint ni no determinable: quedan `F7QU7NSA`, `BDEJJIN8` y `NWDYEGS9`, todos de banda baja: **baja**.
(a) y (b): ninguno del corpus; con [OF] solo `BS155`: **baja**. `BDEJJIN8` y `F7QU7NSA` están en el borde de
banda (0,47).

### H12. Las reducciones de carbono dependen sobre todo de dónde y cuándo se ejecuta

**Afirmación.** Las reducciones de carbono que informan los estudios operacionales proceden de cambiar la
intensidad de carbono de la electricidad (región, hora, renovable disponible), no del software.

**Estudios.** `KEFHR37J` (B, pub.): la mediana de carbono baja de 36,46 a 12,01 kg al asignar a centros
con mayor cuota renovable, mientras la energía baja de 91,05 a 84,5 kWh (PDF p. 11–12). `ZI97FKET`
(M, pub.): desplazar réplicas a hardware local según la producción fotovoltaica; ahorros extrapolados «under
two assumptions that are nonetheless unrealistic» (PDF p. 6–7). `SXLVYU7M` (B, pub.): afirma reducciones
«significant» sin cifra (PDF p. 1, 6). [OF] `BS299` (revisión, M, pub.): reúne reducciones de terceros
obtenidas cambiando cuándo y dónde se ejecuta (PDF p. 3, 6–8), ninguna medida en microservicios; `BN090`
(M, prep.): la energía no renovable depende de la hora y de la estación (PDF p. 11–12).

**Líneas:** 3 en el corpus (grupo 5 por `KEFHR37J`). **Banda:** media 1. **Coherencia:** sin contradicción.
**Confianza: media.**

**Sensibilidad.** (a) Sin banda baja: solo `ZI97FKET`, que extrapola: **baja**. (b) Sin preprint: no
cambia en el corpus (los tres son publicados).

## 5. Herramientas y plataformas (P3)

### H13. Hay herramientas para medir en integración continua, atribuir a trazas, detectar anomalías y adaptar en ejecución, pero ninguna lleva la observación a una decisión de diseño de forma automática, mediante reglas sobre magnitudes observables, ni verifica su efecto en lazo cerrado

**Afirmación.** La literatura incluida ofrece herramientas que observan la energía en ejecución y la
llevan a un artefacto de desarrollo u operación; la más cercana a informar el diseño (`NS7ULEKG`)
recorre el camino de forma manual y por argumentación sin reglas, y la que busca refactorizaciones lo hace
sobre modelos, no sobre observaciones.

**Estudios.** `DHXHSJRB` (M, prep.): PPTAMη mide CPU y DRAM en cada *commit* en GitLab CI (PDF p. 1–3).
`WYX84M93` (M, prep.): GOXN compara alternativas de diseño de observabilidad con un modelo por servicio
(PDF p. 2–3, 8–9). `G8UK2MG7` (A, prep.) atribuye energía a spans y propone comparar alternativas de
interacción «under joule budgets» (PDF p. 8). `Q6K44ERE` (A, pub.) evalúa detección de anomalías y causa
raíz de energía y recomienda iForest y RCD (PDF p. 1, 15, 17, 21). `AJBUF7FZ` (M, pub.) adapta en ejecución
el algoritmo de un servicio (PDF p. 17–18). `NS7ULEKG` (M, pub.): de la observación a las causas raíz y de
ahí, por argumento y sin regla, a dos optimizaciones medidas luego en un recorrido manual (PDF p. 4–6).
`KGNC2NVS` (A, pub.) busca refactorizaciones con potencia estimada desde modelos UML/LQN, no desde
observaciones (PDF p. 2–3, 7). `T7P48XJA` (M, pub.) monitoriza potencia por contenedor con eBPF (PDF p. 1, 11).

**Líneas:** 7 (grupo 2 por `G8UK2MG7` y `AJBUF7FZ`). **Banda alta:** 3. **Coherencia:** sin contradicción.
**Confianza: alta** para la existencia de las herramientas y para la ausencia, en este corpus, de una que
lleve la observación a una decisión de diseño de forma automática, mediante reglas observables, con
verificación en lazo cerrado.

**Sensibilidad.** (a) Sin banda baja: no cambia. (b) Sin preprint: `Q6K44ERE`, `KGNC2NVS`, `AJBUF7FZ`,
`NS7ULEKG`, `T7P48XJA`: sigue **alta** (dos de banda alta).

### H14. La suma de perfiles de carga medidos por separado no predice su ejecución simultánea

**Estudios.** `6IH2RRGU` (M, prep.): la suma de dos perfiles de usuario ejecutados por separado tiende a ser menor que la ejecución
simultánea (PDF p. 6), y concluye que hace falta medir en ejecución (PDF p. 6). **Confianza: baja** (un
estudio). **Sensibilidad:** sin preprint no queda ninguno.

## 6. Lo que la literatura incluida no ofrece

### N1. Evidencia medida del costo energético de la comunicación entre servicios

Ningún estudio incluido mide la energía de las llamadas o de los bytes entre servicios. Lo que hay:

- **Mediciones que la excluyen.** `PXXW2JPD`: red y almacenamiento excluidos, «which may understate costs
  for dense Mesh topologies» (PDF p. 7). `WYX84M93`: Kepler y Scaphandre solo dan CPU y memoria; la red se
  estima con un factor de intensidad de 0,001875 kWh/GB (PDF p. 4, 10).
- **Costo en CPU, no en energía.** [OF] `BS155` mide la CPU por mensaje gRPC y por sondeo (PDF p. 10–11);
  la potencia es de modelo y la energía de red no se mide (PDF p. 19–20).
- **Modelos que la tratan de formas incompatibles.** `LMZZLYG5`: potencia de radio por latencia, solo entre
  nodos distintos (PDF p. 6). `NWDYEGS9`: término constante por enlace, independiente de llamadas y bytes
  (PDF p. 6). `ZDJ9Z26V`: parte dinámica proporcional al tráfico, sin la estática; en su tabla pesa entre el
  0,2 % y el 5,5 % del incremento total (PDF p. 6, 12; cálculo de la ficha). `SXLVYU7M`: solo entre regiones
  (PDF p. 3). `SENWCA8L`: no considera la comunicación dentro de un servidor (PDF p. 4). `BDEJJIN8`: solo
  el tiempo de proceso (PDF p. 4). [OF] `BS088` ignora el RTT (PDF p. 2).
- **Una correlación sin fuente.** `3E8M7XQT`: r ≈ 0,00 entre E/S de red y potencia en un perfilado cuya
  fuente de potencia no se informa (PDF p. 3).
- **Cifras sin método.** [OF] `BS211`: «chatty service boundaries increase network overhead and CPU load by
  up to 15 %» (PDF p. 2), sin sistema ni comparación.

Los modelos no se contradicen en un dato medido, pero dan a la red papeles incompatibles (nulo, constante,
proporcional, solo entre regiones), y ninguno está anclado en una medición.

### N2. Sondeo frente a notificación

Ningún estudio lo compara con medición. `QTP7YREF` (B) lo propone como antipatrón en una visión sin datos
(PDF p. 3–4); `9NQPJE64` recoge que el 71 % de los encuestados percibe el disparo excesivo de eventos como
causa (PDF p. 5–7); [OF] `BS155` modela el costo de los consumidores que sondean pero no lo compara con una
alternativa por notificación (PDF p. 7, 17); [OF] `BS211` lo incluye en la cifra conjunta sin método (PDF
p. 2); [OF] `BS213` propone ajustar el sondeo del cliente a la volatilidad de los datos y da una reducción
del 40–60 % del sondeo innecesario sin método ni energía (PDF p. 4–5).

### N3. Condiciones de aplicabilidad observables

Las condiciones que los estudios declaran son de carga o de contexto (`PADJYJWH`, PDF p. 4–5; `VYPWIQ5W`,
PDF p. 10), de parámetro de una táctica (`NS7ULEKG`: carga útil > 100 bytes, PDF
p. 6) o de la política de escalado ([OF] `BS155`, PDF p. 17). Ninguna es un umbral observable en el código o
en la arquitectura que active una refactorización: la matriz de extracción registra la condición como
vaga o ausente en la mayoría de las fichas (`../extraccion/matrizAtributoTactica.md`, columna
«Condición»). El único umbral de código, la cohesión mayor de 0,8 de [OF] `BS211`, no define su métrica
(PDF p. 2).

### N4. Combinación de tácticas y comparación con el mismo sistema

`PADJYJWH` aplica cada técnica por separado y deja la combinación como trabajo futuro (PDF p. 10).
[OF] `BS155` hace una ablación de filtro y planificador, sobre un modelo (PDF p. 16, 23).

### N5. Medición física por servicio y validación de la atribución

Las mediciones físicas son de máquina o de dispositivo (`VYPWIQ5W`, PDF p. 5; `LUA9TF6L`, PDF p. 6–7; `SMADXT43`,
PDF p. 6; `KDH5VCPR`, PDF p. 3); ninguna atribución por servicio se valida contra una referencia
(`T7P48XJA`, PDF p. 17; H1).

### N6. Evidencia operacional medida en sistemas reales

De los 13 operacionales del lote 3, 12 calculan la energía con un modelo de potencia y uno toma la potencia
del BMC y extrapola (`metodo.md` §5.1); la mayoría valida en simulación (`../calidad/resumen.md` §2).

## 7. Contradicciones registradas

Se presentan como tales; ninguna se alisa:

- `BQVSGLUX`: exactitud de Kepler por nivel (PDF p. 5–6 frente a p. 6) (H1).
- `PXXW2JPD`: el resumen dice que las topologías densas Mesh y Chain gastan más (PDF p. 1), pero a 5
  servicios Mesh tiene la energía mediana mínima, 18,38 kJ (PDF p. 4–5).
- `EK2P5EXC`: microservicios más eficientes (PDF p. 9) frente a «may not always be more efficient» (PDF
  p. 10) (H5).
- `LPH2JHA6` (no es una contradicción, pero matiza su resumen): el resumen compara fine con coarse (13 %
  más, PDF p. 1), y en el cuerpo el nivel intermedio es el que más energía gasta en Train Ticket (PDF
  p. 6); el estudio lo explica por servicios sobrecargados (PDF p. 9, 11).
- `KDH5VCPR` y `VYPWIQ5W` frente a `LPH2JHA6`: no se contradicen; difieren en hardware, en magnitud (potencia
  frente a energía) y en réplicas, y así lo explican (H5).
- `AJBUF7FZ`: el texto dice que ADAPT tiende a gastar más que NOADAPT y la Tabla 8 solo lo muestra en 2 de 5
  clústeres (PDF p. 17–18).
- `44ALZ2L7`, `LDK3MY44`, `WYX84M93`, `9E5UI9BK`: cifras del resumen y del cuerpo no reconciliadas
  (`../extraccion/matrizAtributoTactica.md`).
- [OF] `BN090`: −28 % para 13,9 → 10,8 kWh, que es −22 % (`../calidad/evaluaciones/BN090.md`, G4);
  `BS212`: cifras del texto que no cuadran con sus tablas; `BS299`: «over 70 percent» en la conclusión
  frente a «up to 70 %» de un tercero en el cuerpo (`../calidad/evaluaciones/BS212.md`, `BS299.md`).

## 8. Resumen

| Id | Hallazgo | Confianza (corpus) | Con otras fuentes | Sin banda baja | Sin preprint |
|---|---|---|---|---|---|
| H1 | Energía de máquina; atribución por servicio estimada y sin referencia | Alta | Igual | Alta | Media |
| H2 | Misma cifra llamada medición y estimación | Alta | Igual | Alta | Baja |
| H3 | La elección de la unidad funcional condiciona la conclusión | Alta | Igual | Alta | Sin sustento |
| H4 | Observar cuesta energía, según la herramienta | Alta | Igual | Alta | Baja |
| H5 | Más servicios, más energía sin réplicas, con excepciones explicadas | Media | Igual | Media | Baja |
| H6 | El efecto de las tácticas de diseño depende de la carga | Alta | Igual | Alta | Sin sustento en el corpus; baja con [OF] |
| H7 | Caché: ahorro condicional | Media | Igual | Media | Media |
| H8 | Agregación y carga útil: evidencia escasa y condicionada | Baja | Media (efecto condicionado a réplicas) | Igual | Baja |
| H9 | Granularidad como factor, no como refactorización con condición | Media | Igual | Media | Baja |
| H10 | Degradación funcional con rebote | Baja | Baja | Baja | Sin sustento |
| H11 | El ahorro operacional viene del despliegue | Media | Alta | Media | Baja |
| H12 | El carbono depende de dónde y cuándo | Media | Igual | Baja | Media |
| H13 | Herramientas sin paso automático y verificado de la observación al diseño | Alta | Igual | Alta | Alta |
| H14 | Perfiles de carga medidos por separado no predicen su ejecución simultánea | Baja | Igual | Baja | Sin sustento |

Lectura de conjunto: los hallazgos de confianza alta sobre medición (H1–H4) y sobre la dependencia de la
carga (H6) descansan casi enteros en preprints; sin ellos bajan a media o baja, o se quedan sin
sustento. Las afirmaciones del manuscrito que se apoyen en ellos deben citar la versión leída. Sobre la
comunicación entre servicios (agregación, caché, carga útil, sondeo, fusión) la literatura incluida no
permite afirmar más que efectos condicionales con confianza media o baja, y no ofrece una medición de su
costo energético (N1).
