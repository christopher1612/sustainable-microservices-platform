# Protocolo V1: validación de la detección con antipatrones inyectados

**Estado: inscrito el 2026-11-15, antes de capturar.** Decisiones al inscribir: la tabla de `07` §7.1 no se cambia; las desviaciones de la sección 9 se aceptan como están declaradas y se informan con los resultados; la referencia del control es la captura con árbol de la misma versión (sección 6); el tope de trazas del Jaeger compartido no se aplica, y un reinicio durante una celda se trata con la regla de la sección 5. La prueba de la sección 10 no es la campaña ni entra en sus resultados. Lo que se aparte del protocolo durante la captura se informa como desviación.

Especificación de referencia: `documentacion/mejora/especificacion/07-validacion-prevista.md`
§7.1 (tabla inscrita, métricas, líneas base y perturbaciones), §7.2 (rúbrica de adjudicación) y §7.4–§7.6; parámetros de
`02-catalogo.md` §2.9 sin ningún cambio. Planes: `plataforma/entorno/campana/v1.json` (Sock Shop, `ss-x`) y
`plataforma/entorno/campana/v1-ob.json` (Online Boutique, `ob-x`). Verdad de referencia: `plataforma/refactor/v1/verdad.json`.
Planes y verdad salen de una sola fuente, `plataforma/refactor/v1/celdas.py` (`escribir` y `comprobar`; la suite comprueba que
están al día).

## 1. Pregunta, unidad y métricas

- **Pregunta:** sobre antipatrones de comunicación inyectados a propósito, con su estado esperado calculado desde la
  especificación antes de capturar, ¿asigna el motor de diagnóstico a cada candidato inyectado el estado que la especificación
  define (incluidas abstenciones y bloqueos), y cómo se comparan con él la concentración `k/n` y la regla ingenua sobre la misma
  verdad?
- **Unidad de análisis:** el candidato (regla, alcance) inyectado, con su estado (`01` §1.5). Un candidato que la tabla espera
  ausente (la ruta de salud) tiene el estado `sin_candidato`.
- **Métricas (inscritas en §7.1):**
  - **acuerdo de estado** (medida principal, solo los predicados por operación): candidatos inyectados cuyo estado observado es el
    esperado, sobre todos los inyectados;
  - **cobertura** por regla y por regla y dosis: inyectados con estado esperado `emitida` que el método detecta;
  - **especificidad:** inyectados con estado esperado distinto de `emitida` que el método no detecta;
  - **disparos no inyectados:** emisiones (o aristas, para las líneas base) fuera de los alcances inyectados; no son falsos positivos
    automáticos: se adjudican con la rúbrica de §7.2 (sección 7).
- **Líneas base sobre la misma verdad** (§7.1, `01` §1.4.7): `k/n` detecta una inyección si la arista `u → v` de su alcance supera
  algún `k ∈ {2, 4, 8}` con llamadas en la ventana de meseta; la regla ingenua, si elige esa arista. Las dos se leen del bloque
  `linea_base` del informe del motor, el mismo cálculo que ya reproduce los registros publicados.
- **Calificadores** (secundarios, no entran en el acuerdo): variante, clase temporal, `f_rep`, distribución de `M_t`, β, `h_inter`,
  `W`, guarda y `n_s`, cuando la verdad los fija.

## 2. Tabla inscrita y realización de cada fila

La tabla es la de §7.1, por referencia; no se cambia. La realización de cada fila:

| Fila (§7.1) | Dosis | Realización | Candidato inyectado → estado esperado |
|---|---|---|---|
| 1. Bucle de lectura (lote, secuencial) | `j ∈ {2, 3, 6}` | Espécimen, en `ss-x` y `ob-x` (`op: bucle`) | `R2\|GET /v1/viaje\|v1-entrada->v1-prov` → `emitida`, lote, secuencial |
| 2. Igual, en paralelo | `j ∈ {2, 6}` × resolución {1 µs, 1 ms} | Espécimen (`paralelo`, `resolucion_ms`) | `emitida`; clase `paralela` con 1 µs; con 1 ms, `paralela` si los pares se solapan ≥ 1 ms, `indeterminada` si no (regla de `01` §1.3.2 sobre las duraciones medidas) |
| 3. Composición | `j ∈ {2, 3}` | Espécimen (`op: comp`, `GET /comp1..j/{id}`) | `emitida`, composición |
| 3 (sistema) | `j = 1` y `j = 3` | Sock Shop: `orders → user` con la bandera `agregacion` encendida (`j = 1`, condición limpia) y apagada (`j = 3`, la repetición natural; reutiliza la captura del control) | `R2\|POST /orders\|orders->user` → `no_emitida` (`j = 1`), `emitida` composición (`j = 3`) |
| 4. Repetición en una rama | `p ∈ {1/4, 1/2, 3/4}`, `j = 3` | Espécimen (`op: rama`; la transacción `i` repite si `i mod 4 < 4p`) | `no_emitida` con 1/4, `emitida` con 1/2 y 3/4; `f_rep` = `p` exacto (120 transacciones) |
| 5. Repetición entre activaciones | `j = 3` | Espécimen (`op: medio`: `v1-entrada` → `v1-medio` ×3, cada `v1-medio` → `v1-prov` ×1), con ventana medida | `R2 … v1-medio->v1-prov` → `no_emitida` (`M_t = 1` en 120 de 120); `R2 … v1-entrada->v1-medio` → `emitida`; `R1\|v1-medio->v1-prov` → `emitida` (fusión: `Cons(v1-prov) = {v1-medio}`) |
| 6. Proveedor exclusivo | `j = 2`; proveedor libre y estrangulado | Espécimen (`op: excl`; `v1-excl` con 100m de límite y `trabajo_ms` 0 o 15), con ventana medida | `R1\|v1-entrada->v1-excl` → `emitida` (fusión) / `bloqueada` (G1b) |
| 7. Sondeo ocioso en un punto de acceso propio | `T ∈ {1, 5, 20, 60, 120}` s | Online Boutique: espécimen (`v1-panel` → `v1-prov GET /estado`). Sock Shop: caso construido S4 (`seguimiento → envios GET /envios/estado`, bandera `periodo_ms`), overlay `v1-ss-x-s4` | `R3` → `emitida` con 1, 5 y 20 s; `no_emitida` (`n_s < 2`) con 60 y 120 s |
| 8. Sondeo de salud a 1 Hz en `/health` | — | Espécimen (`v1-sonda` → `v1-prov GET /health`, trazado en los dos lados) | `sin_candidato` (ningún candidato con esa ruta) |
| 9. Sondeo sobre una arista con trabajo útil | `T = 1` s, 2 viajes/s | Espécimen (`v1-entrada` sondea `GET /estado` de `v1-prov`, la misma arista que su `GET /items/{id}`) | `R3 … GET /estado` → `emitida`; `R3 … GET /items/{id}` → `no_emitida`; `q̂` por arista esperado 1/3 (informado) |
| 10. Relleno en un campo no usado | `{0, 1, 4, 16, 64}` KiB | Sock Shop: `orders → user`, bandera `relleno_kib` de `tesis-user-x`, que solo rellena el documento del cliente (`GET /customers/{id}`, 389 B), con 0, 4, 16 y 64 KiB, los únicos valores que admite la bandera. Los dos sistemas: espécimen (`GET /perfil/{id}`, 300 B exactos), con las cinco dosis | `R4` → `no_emitida` con 0 y 1 KiB (β = base + 13 + 1 024 < 1 448); `emitida` con 4 KiB o más |
| 11. Lecturas idénticas con caché ideal conocida | `K ∈ {10, 100, 1000}`, 5 lecturas/s, `τ` = 45 s | Espécimen (`op: cache`, clave `i mod K`) | según `h_inter` calculada de antemano (sección 4): 19/20 → `emitida`, 2/3 → `emitida`, 0 → `no_emitida` |
| 12. Igual, con escrituras | 1 escritura por minuto | Espécimen (`escritura_s` = 60: `PUT /datos/0`) | `R5` → `no_emitida` (`W ≥ 1`) |
| 13. Igual, con G5 `no_tolera` | — | La captura de `K = 10` recolectada con `especimen-no-tolera.json` (la declaración no forma parte de la captura) | `R5` → `bloqueada` (G5) |
| 14. Control: sistema sin inyección | — | `ss-x` y `ob-x` con el espécimen desplegado y apagado | los estados de la referencia de la misma versión (sección 6) |
| 15. Control metamórfico: par ajeno | 10 peticiones/s | Espécimen `v1-ajeno-a` → `v1-ajeno-b`, con tráfico propio durante el censo del sistema | estados de los candidatos originales iguales a los del control (P1); `k/n` y la regla ingenua se informan |

**Qué se realiza dentro de los sistemas y qué en el espécimen, y por qué.** Dentro de los sistemas, todo lo que ya existe como
bandera: el relleno de `user` (fila 10 en Sock Shop), la agregación de `orders` (fila 3 con `j` = 1 y 3), el sondeo de periodo
variable del caso construido S4 (fila 7 en Sock Shop) y, como controles, los dos sistemas enteros (filas 14 y 15). El resto se
realiza en el **espécimen de inyección** (`plataforma/refactor/v1/especimen.py`, imagen `tesis-v1:1.0`): ocho servicios pequeños de
una misma imagen, desplegados por overlay en el espacio de nombres de la copia de cada sistema, que envían sus spans al mismo
colector que el sistema (el Zipkin del Jaeger compartido en `ss-x`; el Jaeger de la copia en `ob-x`) y que recorre un viaje
determinista propio (`plataforma/refactor/v1/viaje_v1.py`, `GET /v1/viaje?i=N`). Ninguno de los dos sistemas tiene un bucle de lectura,
una composición de `j` variable, una rama con fracción controlada, una repetición entre activaciones, un proveedor exclusivo con
límite de CPU, sondeos, lecturas con cardinalidad de claves controlada ni escrituras periódicas a un recurso leído, y añadirlos en sus
servicios exigiría reconstruir imágenes Java, Go, Node, C# y Python ajenas. **El espécimen es un caso construido y se declara así**:
sirve para verificar que la implementación hace lo que la especificación define, no para afirmar nada sobre los sistemas.

**Lo que el espécimen traza** (todo lo que el motor necesita): span SERVER raíz en `v1-entrada` (el servicio de entrada que declara
`especimen.json`) o raíz sin tipo en los servicios con actividad propia (`v1-entrada`, `v1-panel`, `v1-sonda`, `v1-ajeno-a`); un span
CLIENT por llamada con su SERVER hijo en el destino (B3); `k8s.pod.name`; `http.request.size` y `http.response.size` (carga útil sin
comprimir); `http.response.hash` (SHA-256 del cuerpo); la clave de lectura es la ruta (claves numéricas: `/datos/{id}`);
`trazado.resolucion_us`. La transacción `i` hace siempre las mismas llamadas (`especimen.llamadas_de`), de modo que el calendario
de cada celda lo fija el programa del generador.

**Apagado no altera nada.** Por omisión el espécimen no tiene ninguna inyección, ningún temporizador y ningún span, y no llama nunca a
un servicio del sistema; las imágenes con bandera de Sock Shop (`tesis-orders-x-obs`, `tesis-user-x`) en su valor por defecto
reproducen las de referencia (`protocoloS2.md` §10, `protocoloS3.md` §10). Comprobado: `test_especimen.DeExtremoAExtremo.
test_apagado_no_hay_spans_ni_llamadas` y, en el clúster, los contadores de `/admin/estado` del espécimen durante los censos de
control (sección 10) y las llamadas por pedido del control frente a la referencia.

## 3. Declaraciones que cada celda necesita

Se inscriben con este protocolo, antes de capturar:

| Archivo (`plataforma/refactor/v1/declaraciones/`) | Celdas | Qué declara además del sistema |
|---|---|---|
| `especimen.json` | todas las del espécimen | entrada `v1-entrada`; actividad propia de `v1-entrada`, `v1-panel`, `v1-sonda`, `v1-ajeno-a`; tamaños de carga útil sin comprimir de los ocho servicios; **G5** de `v1-prov GET /datos/{id}`: `τ` = 45 s, clave completa; **proyección** de `v1-entrada → v1-prov GET /perfil/{id}`: `bytes_usados` = 300 (la respuesta sin relleno); **operacional**: sin políticas operacionales |
| `especimen-no-tolera.json` | fila 13 | igual, con G5 `no_tolera` para `GET /datos/{id}` |
| `sock-shop.json` | celdas de sistema y S4 en `ss-x` | `plataforma/entorno/campana/declaraciones/sock-shop.json` con: `v1-ajeno-a` y `seguimiento` con actividad propia; tamaños del espécimen; **proyecciones de R4** de `orders → user` como `bytes_usados` medidos con la proyección (136, 159 y 133 B, `protocoloS3.md` §10) en lugar de la muestra de cuerpos tomada con relleno 0, que no representa los cuerpos con relleno; **operacional**: sin políticas operacionales |
| `online-boutique.json` | celdas de sistema en `ob-x` | `plataforma/entorno/campana/declaraciones/online-boutique.json` con `v1-ajeno-a` con actividad propia, tamaños del espécimen y **operacional**: sin políticas operacionales |

- **`sin_estado`:** no se declara en ninguna celda (R1-biblioteca no es objeto de V1; las filas de R1 son de fusión).
- **Operacional (G4):** se declara «sin políticas operacionales» como respaldo. Desde la enmienda E22 (`02` §2.8) ya no es
  imprescindible: con los volcados del censo y su serie de réplicas, sin autoescalado ni cambio de réplicas y sin declaración, G4 queda
  inactiva con origen `evidenciada`; la declaración sigue cubriendo las celdas en que falte la serie de alguna ventana de meseta. Los
  volcados del censo y de las ventanas se atan igualmente a cada celda, de modo que una evidencia de cambio prevalecería (conflicto,
  `02` §2.8).
- **`τ` = 45 s:** se elige para que ningún múltiplo del intervalo entre lecturas de una misma clave (2 s con `K` = 10 y 20 s con
  `K` = 100, a 5 lecturas/s) caiga a menos de 1 s de `τ`; con `τ` = 60 s la tercera lectura de cada clave de `K` = 100 caería en el
  instante exacto de caducidad y el acierto dependería de milisegundos de latencia.

## 4. Diseño y cálculos previos

- **Capturas:** censos estructurales del arnés con el trazado encendido y sin energía, una celda por inyección y dosis (paso `censo`
  con `"perfil": {"censo": "censo_v1"}`: `plataforma/entorno/censo_v1.py` → `plataforma/refactor/v1/censo.py`). Antes de cada censo el
  arnés fija las banderas completas del brazo de la celda (las del sistema en su valor por defecto salvo las de la celda y las ocho del
  espécimen: el cuerpo sustituye el estado). Cada censo guarda el volcado crudo de Jaeger, comprimido y con su huella, y vuelca los
  manifiestos de la copia al empezar y al terminar.
- **Espécimen:** 120 viajes a 4 viajes/s (R2 y R4; 120 es múltiplo de 4, así la frontera de la rama es exacta); 120 a 2 viajes/s con
  una ventana medida de 61 s al mismo ritmo (R1: `cpu.stat` con el límite de CPU en una ventana de meseta; con 15 ms de CPU por
  petición `v1-excl` queda al 60 % de su cuota y cada petición excede los 10 ms de cuota de un periodo de 100 ms); 240 viajes a 2/s,
  120 s de meseta, con ventana de silencio trazada de 61 s tras 30 s de reposo (R3); 600 lecturas a 5/s (R5).
- **Sistemas:** control y control metamórfico con la estructura de la referencia (Sock Shop: 150 viajes a 1,5/s con silencio trazado;
  Online Boutique: 40 viajes a 2/s, solo censo); celdas de relleno y de agregación, 60 viajes a 1,5/s. Un censo previo de calentamiento
  por sistema (no se analiza).
- **Silencio y fase del sondeo:** el temporizador del espécimen vuelve a empezar con las banderas, y el arnés las fija también al abrir
  la ventana de silencio; con 30 s de reposo, 2 s de arranque y 61 s medidos, la ventana va de 32 a 93 s tras las banderas, así que
  `n_s` = 61, 12, 3, 1 y 0 con `T` = 1, 5, 20, 60 y 120 s, de forma determinista. El sondeo de S4 no reinicia su fase: con `T` = 60 s,
  `n_s` = 2 con probabilidad 1/60 (61 s de silencio en lugar de los 60 que supone la tabla).
- **`h_inter` calculada de antemano** (`verdad.json`, `calculo_previo`): la simulación de `01` §1.4.4 (una instancia, caducidad desde
  el fin de la lectura llenadora) sobre el calendario determinista del generador (`generador_abierto.programa`, uniforme, con la tasa,
  la duración y la semilla de cada celda), lecturas de 5 ms: `K` = 10 → 19/20; `K` = 100 → 2/3; `K` = 1000 → 0. Los tres valores son
  los mismos con lecturas de 1 ms a 0,95 s y con cualquier fase del programa (`estable: true`).
- **Duración estimada:** Sock Shop 38 celdas, captura 1,3 h, total 1,7 h; Online Boutique 33 celdas, captura 1,1 h, total 1,45 h
  (`duracion_estimada` de cada plan). Recolección, diagnóstico y perturbaciones: unos 10 min por sistema.

## 5. Reglas de validez y criterios de aborto

- Las celdas son censos: no se aplican las reglas de energía. El plan retira del perfil las reglas de pedidos y de reposo previo (la
  carga del espécimen no crea pedidos) y la de estrangulamiento (la celda de G1b lo provoca a propósito). Las ventanas de silencio y las
  medidas se recolectan aunque el arnés las marque inválidas por drenaje (`--incluir-invalidas`): su papel es aportar `n_s`, `cpu.stat` y
  manifiestos, no medir.
- **Celda no válida** (`validacion_v1.validez_censo`; el análisis la marca y la informa; se repite una sola vez, a mano y con un
  registro nuevo que solo contiene esa celda; si vuelve a fallar se informa como no capturada, nunca se sustituye): viajes no admitidos
  en el censo; consulta de Jaeger truncada; reinicio de Jaeger durante el censo (`jaeger_estable` falso); en las celdas con el espécimen,
  spans descartados, lotes fallidos o llamadas fallidas en sus contadores. Unas banderas que no quedan fijadas abortan el arnés.
- **Aborto** (los dos primeros los aplica el arnés; los demás, quien vigila la captura, deteniendo el arnés): precondiciones que fallan;
  banderas no fijadas; más de tres celdas no válidas seguidas; memoria disponible del anfitrión por debajo de 1 GiB; Jaeger compartido
  reiniciado dos veces.

## 6. Controles

- **Control (fila 14):** estados esperados = los de la referencia de la misma versión, guardados en `plataforma/refactor/v1/
  referencias.json`: para Sock Shop, el diagnóstico del censo de la captura completa (`documentacion/mejora/entorno/captura.md` §3.3,
  65 candidatos); para Online Boutique, el del censo `ref` de la prueba de extremo a extremo (`online-boutique.md` §2.2, 107 candidatos),
  rediagnosticado con el motor actual (también con el de la enmienda E22 de G4, sin ningún cambio de estado). Los estados de `06-relectura-exploratoria.md` no sirven tal cual: son de observaciones planas
  guardadas, sin padre; la referencia es la captura con árbol de la misma versión de las imágenes. Se informa cuántos candidatos
  comunes coinciden, los distintos y los que aparecen o faltan.
- **Control metamórfico (fila 15):** los candidatos del control deben conservar su estado con el par ajeno (P1); se informan los
  candidatos nuevos del par y las aristas de `k/n` y de la regla ingenua con y sin el par (con 10 peticiones/s durante el censo de Sock
  Shop, unas 1 000 llamadas en una arista nueva: la regla ingenua pasa a elegirla y la media de llamadas por arista sube).

## 7. Análisis (inscrito)

`python3 plataforma/entorno/validacion_v1.py analizar --registro R.json --sistema S --salida DIR` (pruebas sin clúster en
`plataforma/entorno/test_validacion_v1.py`):

1. Recolección de cada celda con `python3 -m plataforma recolectar arnes --registro R --censo C [--paso C-silencio] [--paso C-v]
   --incluir-invalidas --manifiestos C:<apertura> --manifiestos C:<cierre> --declaraciones D` y diagnóstico con `python3 -m plataforma
   diagnosticar --json`.
2. Estado de cada candidato inyectado frente al esperado; calificadores; detección de `k/n` y de la regla ingenua.
3. Métricas de la sección 1 para los tres métodos (`DIR/v1.json`, `DIR/v1.md`).
4. Controles (sección 6).
5. **Disparos no inyectados** → `DIR/adjudicacion.csv`: un renglón por candidato emitido fuera de lo inyectado, con las celdas en que
   aparece, sus calificadores (`variante`, `incluye_escritura`), lo previsto por construcción si la verdad lo prevé (colaterales: p. ej.
   R2 sobre `v1-entrada → v1-excl` con dos llamadas por activación) y los campos de la rúbrica vacíos (`adjudicador_1`, `veredicto_1`,
   `justificacion_1`, `adjudicador_2`, `veredicto_2`, `justificacion_2`, `resolucion`). La rúbrica es la de §7.2 (correcto si en el código
   existe la estructura que la transformación sustituye y es realizable conservando el comportamiento; incorrecto si no existe;
   indeterminado si solo es realizable cambiando la semántica); dos adjudicaciones independientes, acuerdo informado, diferencias
   resueltas por los autores.
6. **Perturbaciones fuera de línea** sobre la captura del control y la de repetición entre activaciones (sin clúster):

| Perturbación | Cómo | Predicción comprobada |
|---|---|---|
| Spans descartados en el 1, 5 y 10 % de las trazas | en ⌊f · n_o⌋ trazas de cada operación se retira un span intermedio al azar (uno cuya retirada deja una llamada sin camino a la raíz), semilla fija | R2 `abstenida` (`calidad_de_trazas`) donde `inc_o` > 1/20; sin cambio donde `inc_o` ≤ 1/20 y el margen de `f_rep` es mayor que `inc_o` (el principio de `ε_cal`); el resto no se comprueba |
| Registros duplicados | uno de cada siete registros del volcado crudo repetido tal cual, recolectado de nuevo y comparado con el original recolectado igual | sin cambios (P6) |
| Orden permutado | la tabla de spans barajada | sin cambios (P5) |
| Muestreo de cola | se conservan las trazas cuya raíz dura al menos la mediana y se declara la política `otra` | R1 y R2 `abstenida` con `muestreo_no_admisible` |
| Propagación rota en un punto de llamada | cada llamada de la arista hoja de menos llamadas (cuyo llamador no tiene actividad propia) pasa con su subárbol a una traza nueva sin padre | `R2\|-\|u->v` `abstenida` con `propagacion_rota`; los demás candidatos sin cambio |

## 8. Criterios de lectura

- El acuerdo de estado se informa como recuento y fracción por sistema y en conjunto, con cada desacuerdo y su causa (inyección,
  captura, recolección o motor). No se fija un umbral de éxito: la tabla es una especificación, y cada desacuerdo es un hallazgo.
- Predicción inscrita (§7.1) que se contrasta: separan los tres métodos las repeticiones en aristas poco cargadas (filas 1–5 en el
  espécimen, donde la regla ingenua y `k/n` dependen de qué otras aristas hay), las ramas con `p ≥ 1/2` y el par ajeno.
- Las celdas de frontera (`p` = 1/2; `T` = 60 en S4) se leen con su nota: un desacuerdo ahí se explica antes de interpretarse.

## 9. Límites

- **Caso construido.** Trece de las quince filas se realizan, del todo o en parte, en el espécimen: verifican la implementación, no la
  capacidad del catálogo para encontrar antipatrones naturales (eso es V2 y V3). El espécimen es más nítido que un sistema real (§7.6,
  «inyecciones fáciles»); por eso incluye la rama, el paralelismo con resolución gruesa y la arista que mezcla sondeo y trabajo.
- **Desviaciones respecto de la tabla:** fila 2, la resolución gruesa se realiza truncando a milisegundos los instantes del espécimen y la
  clase esperada con 1 ms depende de las duraciones medidas; fila 7, en Sock Shop con el caso construido S4 (que sustituye a
  `queue-master` y solo se despliega para esas celdas) y con 61 s de silencio; fila 9, a 2 viajes/s en lugar de «10 usuarios» (`q̂` por
  arista 1/3, no 0,02: la conclusión es la misma, por arista no se satisface `q_min`); fila 10, en Sock Shop sin la dosis de 1 KiB (la bandera de `tesis-user-x` solo admite las dosis de S3), que se realiza en el espécimen de los dos sistemas; fila 13, reutiliza la captura de `K` = 10; fila 3,
  la repetición natural de Sock Shop reutiliza la captura del control.
- **Un solo anfitrión**, censos cortos y un Jaeger en memoria: los censos de Sock Shop van al Jaeger compartido (512 MiB sin tope de
  trazas, reinicios previos por memoria); si se reinicia durante una celda, la celda se repite.
- R1 en la celda de repetición entre activaciones depende de que `cpu.stat` tenga límite (los servicios del espécimen lo tienen); en los
  servicios de Online Boutique sin límite, G1b sería «no aplicable».

## 10. Prueba en el clúster (2026-11-15; no es la campaña ni es confirmatoria)

Planes derivados de `v1.json` y `v1-ob.json` con un subconjunto de celdas (perfil de humo, turbo activo, sin confinamiento,
Sock Shop desplegado y en uso), ejecutados con el arnés (`campana.py capturar`) y analizados con `validacion_v1.py`. Registros,
volcados y análisis en `material-local/tmp/v1/` (no versionado): `prueba-ss/`, `prueba-ss2/`, `prueba-ob/`, `analisis-ss1/`,
`analisis-ss2/`, `analisis-ob/`. Todos los censos con todos los viajes admitidos, consultas sin truncar y Jaeger sin reinicios
(20 antes y después).

**Candidatos inyectados: 18 de 18 con el estado esperado.**

| Celda | Sistema | Candidato | Esperado = observado | Calificadores y cifras |
|---|---|---|---|---|
| `esp-bucle-j3` | ss-x | R2 `v1-entrada → v1-prov` | `emitida` | lote, secuencial |
| `esp-par-j2-ms` | ss-x | R2 `v1-entrada → v1-prov` | `emitida` | resolución 1 000 µs; 107 activaciones paralelas y 13 indeterminadas (`variable`), igual que la clase recalculada de las duraciones |
| `esp-rama-2` | ss-x | R2 `v1-entrada → v1-prov` | `emitida` | `f_rep` = 1/2 exacto (frontera) |
| `esp-medio-j3` | ss-x | R2 `v1-medio → v1-prov` / R2 `v1-entrada → v1-medio` / R1 `v1-medio → v1-prov` | `no_emitida` / `emitida` / `emitida` | `M_t` = 1 en 120 de 120; lote; fusión con θ = 0 en los tres servicios y G4 inactiva |
| `esp-excl-estrangulado` | ss-x | R1 `v1-entrada → v1-excl` | `bloqueada` (G1b) | θ(`v1-excl`) = 231/608 en la ventana medida |
| `esp-salud` | ss-x | R3 `v1-sonda → v1-prov GET /health` | `sin_candidato` | ningún candidato con `/health` |
| `esp-sondeo-util` | ss-x | R3 `GET /estado` / R3 `GET /items/{id}` | `emitida` / `no_emitida` | `n_s` = 61 y `q̂` ≈ 1,00 frente a `n_s` = 0 |
| `s4-sondeo-T5` | ss-x | R3 `seguimiento → envios GET /envios/estado` | `emitida` | `n_s` = 12, `q̂` ≈ 0,99 |
| `esp-sondeo-T60` | ob-x | R3 `v1-panel → v1-prov GET /estado` | `no_emitida` | `n_s` = 1, el previsto por la fase (`q̂` ≈ 1,07: falla solo `n_s`) |
| `ss-comp-j1` / `ss-comp-j3` | ss-x | R2 `POST /orders`, `orders → user` | `no_emitida` / `emitida` | composición con la agregación apagada |
| `ss-relleno-4` | ss-x | R4 `orders → user GET /customers/{id}` | `emitida` | β = 4 498 B (389 + 13 + 4 096) |
| `esp-perfil-1` / `esp-perfil-4` | ss-x / ob-x | R4 `v1-entrada → v1-prov GET /perfil/{id}` | `no_emitida` / `emitida` | β = 1 337 y 4 409 B |
| `esp-cache-K100` | ss-x | R5 `v1-entrada → v1-prov GET /datos/{id}` | `emitida` | `h_inter` = 2/3, la calculada de antemano |

La fila 13 (G5 `no_tolera`) se comprobó a mano sobre la captura de `K` = 100 (la de `K` = 10 no estaba en el subconjunto): `bloqueada`,
guarda G5 declarada.

**Controles.** Sock Shop: 65 de 65 candidatos con el estado de la referencia; con el par ajeno (996 trazas propias en el censo), los 65
sin cambio (P1), cinco candidatos nuevos en la arista ajena, `k/n` pasa a disparar en `v1-ajeno-a → v1-ajeno-b` (k = 2) y la regla
ingenua pasa de `front-end → user` a la arista ajena. Online Boutique: 107 de 107 con la referencia y los 107 sin cambio con el par
ajeno; con 10 peticiones/s en un censo de 20 s el par no cambia `k/n` ni la regla ingenua. El espécimen desplegado y apagado no
emitió ningún span ni hizo ninguna llamada durante los censos de control.

**Líneas base sobre los 18** (11 esperados `emitida`, 7 no): motor 11/11 de cobertura y 7/7 de especificidad; `k/n`, 0/11 y 7/7 (con
una sola arista en el espécimen ningún `k ≥ 2` es satisfacible, P2); regla ingenua, 9/11 y 3/7 (elige la única arista del espécimen
haya o no antipatrón). Disparos no inyectados: las R2 naturales de los dos sistemas (las de la referencia) y los colaterales previstos
(R1 `v1-entrada → v1-medio`, R2 `v1-entrada → v1-excl`).

**Perturbaciones** sobre los controles de los dos sistemas y la celda de repetición entre activaciones: las siete comprobaciones
coinciden con la predicción en las tres capturas (descartes del 1, 5 y 10 %: 12 de 12 R2 de Sock Shop comprobadas en cada fracción).

**Lo que no coincidió a la primera y dónde estaba el fallo** (todo corregido antes de inscribir; ninguno en el motor):

1. *Inyección/plan:* `tesis-user-x` rechaza `relleno_kib` = 1 (solo admite 0, 4, 16 y 64); el arnés abortó al fijar las banderas. La dosis
   de 1 KiB pasó al espécimen en los dos sistemas.
2. *Verdad:* se esperaba R4 en las tres lecturas de `orders → user`, pero la bandera solo rellena el documento del cliente; dirección y
   tarjeta siguieron con 259 y 226 B, `no_emitida`. La verdad se corrigió (y quedan como colaterales `no_emitida`).
3. *Análisis:* el descarte de spans retiraba un solo registro de un identificador compartido por cliente y servidor (B3), y contaba como
   rotura la de un span cuyo hijo servidor queda como raíz hoja (que 01 §1.2.3 tolera); el análisis predecía `abstenida` donde la traza
   seguía completa. Ahora retira el identificador entero y solo si la traza queda incompleta por la definición.
4. *Análisis:* `f_rep` se comparaba como texto (`2/4` frente a `1/2`).

**Observación sobre la implementación (no cambiada):** sin la declaración `operacional`, G4 queda `no_evaluada` aunque los
volcados de manifiestos no muestren autoescalado ni cambio de réplicas, porque la condición (iii) de 02 §2.8 queda desconocida; 02 §2.8
dice que sin volcado ni declaración se abstiene y que la declaración «basta como respaldo», lo que sugiere que el volcado solo también
debería bastar. V1 la declara (sección 3). Corregido después con la enmienda aclaratoria E22: con volcado y serie de réplicas
completos, sin autoescalado ni variación y sin declaración, G4 queda inactiva con origen `evidenciada`. Rediagnosticadas con el motor
corregido, las dos referencias de control (65 candidatos de Sock Shop y 107 de Online Boutique) conservan todos sus estados:
`referencias.json` y `verdad.json` no cambian.

Estado al terminar: `ss-x` con `tesis-orders-ref` y `tesis-user-ref`, el trazado apagado (`kubectl diff -k campana/ss-x` sin
diferencias), sin espécimen ni S4; `ob-x` con sus 11 despliegues a cero y sin Jaeger, colector ni espécimen.
