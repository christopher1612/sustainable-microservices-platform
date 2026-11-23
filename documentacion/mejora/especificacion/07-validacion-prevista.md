# 7. Validación prevista de la detección

Especificación del catálogo, versión 1.0. Fecha: 2026-11-14. Marcas como en los documentos anteriores.

## 7.0 El problema que hay que resolver

Los predicados por operación se diseñaron conociendo los datos de Sock Shop y de Online Boutique: las 3
llamadas a `user` por pedido y las 6 `GetProduct` por página eran públicas antes de escribir una línea de
esta especificación ([V] `../01-diagnostico.md`, [I-08], [I-11]). Mostrar que los predicados disparan sobre
esos casos no valida nada: lo harían por construcción. La validación debe usar una verdad de referencia o
unos datos que no hayan intervenido en el diseño, y las predicciones deben quedar escritas antes de mirar
los resultados. Tres componentes, ya previstos en el plan (`../04-evaluacion-experimental.md` §4.5):

- **V1**: antipatrones inyectados con verdad de referencia conocida.
- **V2**: precisión por resultado, al estilo de Arcelli, Cortellessa y Trubiani 2013: de los disparos
  tratados, cuántos mejoran realmente la métrica [I-05] §4.2.
- **V3**: diagnóstico sobre trazas no usadas al diseñar.

## 7.1 V1. Antipatrones inyectados

**Unidad de análisis**: el candidato (`regla`, alcance), con su estado (`01` §1.5).

**Mecanismo**: inyecciones activables por bandera en servicios de los dos sistemas, de modo que la misma
imagen sirva para la condición limpia y para cada dosis, y capturas estructurales (trazado al 100 %, sin
energía) que reutilizan los censos de las campañas. El diseño reproduce el de Aneggi, Stoico y Janes 2026:
antipatrones implementados de forma aislada para tener verdad de referencia [I-05] §2.13, §4.3.

**Estado esperado de cada inyección, calculado desde la especificación antes de capturar.** La tabla queda
inscrita con este documento.

| Inyección | Dosis | Estado esperado del candidato inyectado | Qué comprueba |
|---|---|---|---|
| Bucle de lectura en una operación que hoy hace 1 llamada a `v` (lote, secuencial) | `j ∈ {2, 3, 6}` llamadas por activación | R2 `emitida` para todo `j ≥ 2` | `m_min`, variante lote, clase secuencial |
| Igual, en paralelo | `j ∈ {2, 6}` | R2 `emitida`; clase `paralela` si la resolución lo permite, `indeterminada` si no | Clase temporal con resolución |
| Composición: lecturas a `j` puntos de acceso distintos de `v` | `j ∈ {2, 3}` | R2 `emitida`, variante composición | Variante |
| Repetición en una rama | En una fracción `p ∈ {1/4, 1/2, 3/4}` de las transacciones, `j = 3` | `no_emitida` con `p = 1/4`; `emitida` con `p ∈ {1/2, 3/4}` | `φ_rep` y frontera exacta |
| Repetición entre activaciones: `w` llama `j` veces a `u` y cada activación de `u` llama una vez a `v` | `j = 3` | R2 `no_emitida` sobre `u → v` (`M_t = 1`); R2 `emitida` sobre `w → u`; R1 sobre `u → v` según exclusividad y declaración | Distinción R1/R2 (C1) |
| Proveedor exclusivo con repetición por transacción | `j = 2`, un solo consumidor | R1 `emitida` (fusión) si hay `cpu.stat`, evidencia operacional y no hay saturación; `bloqueada` (G1b) con el proveedor estrangulado | R1 y G1b |
| Sondeo ocioso en un punto de acceso propio | Periodo `T ∈ {1, 5, 20, 60, 120}` s | R3 satisfecho con `T ∈ {1, 5, 20}`; no satisfecho con `T ∈ {60, 120}` (`n_s < 2` en 60 s); estado final según G4 | `n_s,min`, `D_s,min`, `q̂` |
| Sondeo de salud a 1 Hz en `/health` | — | Sin candidato (ruta de salud) | Exclusión de sondas |
| Sondeo sobre una arista que también lleva trabajo útil | `T = 1 s`, 10 usuarios | R3 satisfecho por punto de acceso (por arista habría dado `q̂ ≈ 0,02` [I-10] §5.4) | Corrección C5 |
| Relleno en un campo declarado no usado | `{0, 1, 4, 16, 64}` KiB sobre una respuesta base de unos 300 B | R4 `no_emitida` con 0 y 1 KiB (`β < 1448 B`); `emitida` con 4 KiB o más | `β_min`, `u_min` |
| Lecturas idénticas con caché ideal conocida | Cardinalidad de claves `K ∈ {10, 100, 1000}`, tasa fija, `τ` declarada | Estado según `h_inter` calculada de antemano con la misma simulación sobre el calendario determinista del generador | `h_inter`, `h_min` |
| Igual, con escrituras al recurso | 1 escritura por minuto | R5 `no_emitida` (`W > 0`) | Refutación por escrituras |
| Igual, con G5 `no_tolera` | — | R5 `bloqueada` | G5 |
| Control: sistema sin inyección | — | Los estados de `06-relectura-exploratoria.md` para la misma versión | Estabilidad |
| Control metamórfico: añadir un par de servicios ajeno con tráfico propio | — | Estados de los candidatos originales sin cambio (P1); `k/n` puede cambiar y se informa | Localidad |

**Perturbaciones fuera de línea** sobre las mismas capturas (sin clúster): descartar spans al azar en el 1, 5
y 10 % de las trazas (abstención `calidad_de_trazas` por encima de `ε_cal`), duplicar registros (sin
cambios, P6), permutar el orden (sin cambios, P5), simular muestreo de cola (abstención
`muestreo_no_admisible`), romper la propagación en un punto de llamada (abstención local
`propagacion_rota` solo en esa arista).

**Métricas**:

- **Acuerdo de estado**: fracción de candidatos inyectados cuyo estado coincide con el esperado (incluye
  abstenciones y bloqueos). Es la medida principal: verifica que la implementación hace lo que la
  especificación define.
- **Cobertura** por regla y dosis: inyecciones con estado esperado `emitida` que se emiten.
- **Especificidad**: inyecciones con estado esperado distinto de `emitida` que no se emiten.
- **Disparos no inyectados**: emisiones sobre alcances sin inyección. No se cuentan automáticamente como
  falsos positivos: se adjudican con la rúbrica de §7.2 (¿existe en el código un patrón que la regla
  describe?), redactada antes de capturar.

**Líneas base sobre la misma verdad**: `k/n` detecta una inyección si la arista del alcance tiene algún
`k ∈ {2, 4, 8}` superado; la regla ingenua, si elige esa arista. Se informan cobertura, especificidad y
disparos no inyectados de las tres. Predicción inscrita: las inyecciones de repetición en aristas poco
cargadas, las de rama con `p ≥ 1/2` y las de un par ajeno separan los tres métodos; en las demás pueden
coincidir.

## 7.2 V2. Precisión por resultado

De los candidatos `emitida` que recibieron tratamiento en las campañas, qué fracción mejora la métrica
principal (tiempo de CPU por unidad funcional del espacio de nombres) por encima del margen de equivalencia
que inscribe el protocolo de cada campaña, sin empeorar la latencia de cola más allá de su margen.

| Campaña | Regla | Alcance previsto | Estado previo esperado | Observación |
|---|---|---|---|---|
| S2 | R2 | `POST /orders`, `orders → user` | `emitida` | Además separa agregación de lectura descartada |
| S3 | R4 | `orders → user` con relleno | `emitida` con relleno ≥ 4 KiB; `no_emitida` en la dosis 0 | La dosis 0 es la carga útil real |
| S4 | R3 | Caso construido «estado del envío» | Predicado satisfecho | Caso construido, declarado como tal |
| S5 | R5 | `front-end → catalogue` | Depende de S1 (trazado del *front-end*), de la clave y de G5 | Si no se emite, es un tratamiento fuera del motor |
| B2 | R2 | `frontend → productcatalogservice` (página de producto y carrito) | `emitida` | |
| B3 | R1 | `frontend → currencyservice` y `checkoutservice → currencyservice` | `abstenida` sin la declaración `sin_estado`; con ella, R1-biblioteca candidata | La propagación rota de `checkout` debe corregirse o declararse |
| B4 | R5 | Lecturas del catálogo y de divisas en el *frontend* | Depende de la instrumentación de claves y huellas (B1) | |
| B5 | R4 | `recommendationservice → productcatalogservice`, `ListProducts` | Desconocido: el tamaño estimado (1 365 B [I-11] §3.0) queda bajo `β_min`; se decidirá con el tamaño medido en B1 | Si `β < 1448 B`, es un tratamiento fuera del motor |

Cada fila del resultado lleva: estado del predicado antes y después (lazo cerrado), postcondición cumplida o
no, efecto con su intervalo y veredicto de balance. Con unos ocho casos tratados, se informa el recuento y
cada caso, no una tasa con pretensión de generalidad. Los tratamientos que se aplicaron sin emisión del
motor (si S5 o B5 lo son) se informan aparte: no cuentan para la precisión, pero sí indican si el catálogo
se pierde efectos reales.

**Rúbrica de adjudicación** de disparos no inyectados (V1) y de casos dudosos (por ejemplo, las
composiciones lectura + escritura de `checkout`, hallazgo H3): un disparo es **correcto** si en el código
existe la estructura que la transformación sustituye (un bucle de llamadas, varias llamadas al mismo
proveedor en un mismo manejador, un temporizador, campos que el receptor no lee) y la transformación es
realizable conservando el comportamiento; **incorrecto** si la estructura no existe (artefacto de la carga
o de la instrumentación); **indeterminado** si es realizable solo cambiando la semántica (p. ej., agregar
una lectura y una escritura con efectos distintos ante fallos). Se adjudica dos veces de forma independiente con
esta rúbrica y se informa el acuerdo; las diferencias las resuelven los autores.

**Prioridad (exploratorio)**: correlación de rangos entre el peso `W` y el efecto medido en los casos
tratados. Con unos ocho casos, es descriptiva.

## 7.3 V3. Trazas no usadas al diseñar

- **TeaStore de factibilidad**: usado por primera vez por traza después de la inscripción (§6.6). Con la
  especificación literal no produce candidatos (etiquetado erróneo); con la relectura declarada emite R2
  sobre `webui → persistence` (12 por página en una operación) y `webui → image`. Se conserva como piloto;
  su valor confirmatorio es limitado porque necesita una reinterpretación declarada.
- **Capturas nuevas S1 y B1**: son datos que no existían al diseñar. Predicciones que quedan inscritas con
  este documento, para Sock Shop con el *front-end* trazado (S1):
  1. R2 sigue `emitida` sobre (`POST /orders`, `orders → user`) con `m̃ = 3`.
  2. R2 `emitida` también sobre (`POST /orders`, `front-end → user`), composición de `/customers/{id}`,
     `…/addresses` y `…/cards` [I-10] §3.2.
  3. `k/n` deja de disparar sobre `orders → user` (con 8 aristas, `p = 0,1875 < 2/8`) [I-10] §7.2, mientras
     el predicado por operación no cambia: la predicción de P1 contrastada con datos reales.
  4. `cob(user)` queda verificada y `ex(orders, user) < 1`: R1 `no_emitida` sobre `orders → user`.
  5. Ninguna arista de aplicación llama en el silencio.

  Para Online Boutique con tamaños y claves (B1): R2 como en §6.4 y §6.5; `cob` verificada para los servicios
  con trazado propio; `checkoutservice → currencyservice` en `propagacion_rota` mientras no se corrija
  `context.TODO()`.
- **Conjuntos públicos de trazas**: el plan los menciona «si se confirma su disponibilidad»; no se verificó
  ninguno con referencia al padre y operación de entrada **[NV]**. Si se encuentra uno, se inscribe su uso
  antes de leerlo.

## 7.4 Grados de libertad: qué se decidió viendo qué datos

| Decisión | Alternativas | Datos conocidos al decidir | ¿Podía ajustarse a esos datos? | Salvaguarda |
|---|---|---|---|---|
| Operación como dominio en lugar del grafo | Grafo con `k/n`; percentiles del grafo; media más dispersión | 3 por pedido (Sock Shop), 6 por página (Online Boutique) | Sí en dirección: se eligió una unidad donde esos casos son nítidos | Decisión cerrada D2; V1 con inyecciones y controles; `k/n` se informa siempre |
| Multiplicidad por activación (R2) y por transacción (R1) | Solo por transacción | Sin padre en los datos guardados; las activaciones de Online Boutique se calcularon después | No: en los datos disponibles `M_t = R_t` en todos los casos | V1 «repetición entre activaciones» |
| `m_min = 2` | 3, 4 | 3 y 6 | Débil: 2 y 3 dan el mismo resultado en Sock Shop | Rejilla {2, 3, 4} |
| `φ_rep = 1/2` | 1/4, 3/4, 9/10 | 450/450 y casi todo al 100 % en Online Boutique | No para esos casos (cualquier valor dispara); el único caso cercano (17/33) apareció después | Rejilla y marca `frontera_incierta` |
| `N_min = 30` | 10, 100 | Tamaños de las operaciones de factibilidad (82, 31, 22, 12, 3) [I-08] §6.2 | Sí: 30 deja dentro el carrito (31) y fuera la portada (22). Se eligió por el argumento de Wilson, sabiendo ese efecto | Rejilla {10, 30, 100} en todo informe |
| Retirar `w(o) ≥ ω` | Mantener `ω` | Ninguno específico | No | Propiedad P1 |
| Fusión solo con `Cons(v) = {u}` (sin `τ_ex`) | `τ_ex = 0,9` | `ex(orders, user) = 0,6` (censo); `frontend → currencyservice` ≈ 0,98 (conteos de factibilidad) | Sí: con 0,9, divisas habría sido candidata a fusión; con 1, depende de declararla sin estado. La variante biblioteca coincide con lo que plantea B3; se señala la coincidencia | La declaración `sin_estado` se redacta en el protocolo de B3 antes de capturar |
| `β_min = 1448 B` | 512, 4096 | 291 B por respuesta en Sock Shop; 1 365 B estimados en Online Boutique | **Sí, el mayor grado de libertad del catálogo**: excluye R4 natural en Sock Shop (coherente con su efecto indetectable) y probablemente en `recommendationservice`. Su principio es el más débil y se declara | Rejilla {512, 1448, 4096, 16 384}; S3 y V1 con dosis |
| `u_min`, `h_min`, `q_min` = 1/2 | Valores distintos por regla | `h ≈ 0,93` en Sock Shop (artefacto) | No: un solo principio para cuatro umbrales; R5 en Sock Shop se abstiene por G5 de todos modos | Rejillas |
| G1 solo para R1; G2 retirada; alcance de G4 por regla | Mantener las guardas globales | Ninguno específico | No | Pruebas de guardas en V1 |
| Huérfanas tratadas de forma local (commit `097a2d3`) | Contarlas en `inc_W` | 277 de 2 612 trazas huérfanas en Online Boutique [I-11] §1.3 | Sí: con la regla anterior Online Boutique se habría abstenido entera. Se corrigió antes de ejecutar la relectura, por coherencia con P1 | Declarado aquí y en `01` §1.2.5 |
| Plantilla `/product/{id}` declarada | Regla por defecto | Identificadores alfanuméricos de Online Boutique | No cambia predicados, sí operaciones; la especificación ya preveía la declaración | Las plantillas se declaran en la observación |
| E1 (resolución) y E2 (evaluación trivalente) | — | Después de calcular | Sin efecto en emisiones | Registro de enmiendas |
| H3 (composición con escrituras) | Restringir R2 a lecturas | Después de calcular | Resuelto con el calificador `incluye_escritura` (enmienda E3): no cambia emisiones | Los disparos con el calificador se adjudican en V1 con la rúbrica |
| Peso de prioridad por exposición | Peso del par; ahorro predicho | Distribución del CPU por servicio de la campaña 3 | No cambia emisiones | P7 y ventanas disjuntas |
| *Hotspots* por la mitad acumulada | Umbral absoluto; cuantil | 40 % del *front-end* y 12 % de `carts` | Débil | Se informan todas las cuotas |

## 7.5 Qué queda inscrito

Con los commits de esta carpeta, y antes de cualquier captura de E0–B6 y V1–V3:

1. La especificación 1.0 (`01` a `05`) con los parámetros de `02-catalogo.md` §2.9 (commit `a291dd7`) y las
   enmiendas E1 a E3 (`02` §2.11).
2. La tabla de estados esperados de V1 (§7.1), la rúbrica de adjudicación y las métricas de V1 y V2.
3. Las predicciones para S1 y B1 (§7.3).
4. Pendiente de inscribir en el protocolo de cada campaña, antes de capturar: las declaraciones (`sin_estado`, G5, proyecciones de R4, plantillas de ruta) y el margen de
   equivalencia de V2.

Cualquier cambio posterior es una enmienda numerada en `02` §2.11; si cambia el conjunto de emisiones, se
informan los resultados con y sin ella.

## 7.6 Amenazas a la validez de la detección

- **Constructo.** Un predicado satisfecho no prueba que la transformación convenga: lo dice V2. La
  composición de lecturas y escrituras (H3) es el caso más claro de distancia entre el patrón observado y el
  diseño recomendable.
- **Inyecciones fáciles.** Un antipatrón inyectado puede ser más nítido que uno natural; por eso V1 incluye
  ramas parciales, paralelismo con resolución gruesa y una arista que mezcla sondeo y trabajo.
- **Mismos autores.** Diseñan, inyectan y adjudican; la tabla de estados esperados y la rúbrica escritas de
  antemano limitan ese riesgo, y la adjudicación es doble.
- **Representatividad de la carga.** Los generadores usan pocas cuentas y mezclas fijas; afecta sobre todo a
  R5 (§6.3) y a las frecuencias de operación (`N_o`).
- **Un anfitrión y dos sistemas** (más TeaStore como piloto). La validez externa de los umbrales no se
  afirma; se informan las rejillas.
