# Plataforma: cierre de F2–F3 (motor de predicados por operación)

Cerrada el 2026-11-14. La suite pasa (694 pruebas; 541 al empezar) y `bash plataforma/verificar.sh` confirma que los
recálculos siguen idénticos byte a byte y que las instantáneas nuevas coinciden. El motor heredado, sus
instantáneas y los recálculos no cambiaron; el subcomando `informe` tampoco.

## 1. Qué quedó

| Pieza | Dónde | Evidencia |
|---|---|---|
| Admisión y estructura de las trazas: deduplicación, árbol por `padre` o `CHILD_OF` (con el modelo B3 de Zipkin), raíz funcional, trazas funcionales, de actividad propia, ambiguas y huérfanas; salud y telemetría descartadas con motivo; completitud con raíces extra de hoja toleradas; transacción nominal; activaciones y pseudoactivaciones; operación con plantillas de ruta declaradas o por defecto; clave de lectura y huella de respuesta | `plataforma/operaciones/trazas.py` | `test_trazas.py` |
| Observaciones planas: `operacion_por_firma` (semántica en §3, decisión 5) y `activacion_unica`, resultados `por_declaracion` | `trazas.py` | `test_trazas.ActivacionesTests`, `test_reglas.R2Tests.test_plana_*` |
| Magnitudes de 01 §1.2.5–§1.4: `N_o`, `inc_o`, `inc_W`, `orf` por arista, `M_t`, `R_t`, `f_rep`, `f_tx`, `m̃` con Wilson y `frontera_incierta`, variante, clase temporal con resolución declarada o inferida (E1), `w`, `ν`, exclusividad y cobertura de llamadores, `Alm(v)`, caché por instancia (`h`, `h_inter`, `δ`, aciertos intra), escrituras `W`, sondeo (`q̂` con `+∞`, `φ_nc`, regularidad), `β`, `B`, `u_frac` (medida o desde una muestra de cuerpos), líneas base `k/n` (llamadas y bytes) e ingenua. Aritmética racional en todo lo que decide | `magnitudes.py`, `aritmetica.py` | `test_trazas.py`, `test_reglas.py`, `test_v1.py` |
| Intérprete de los predicados del catálogo con lógica de Kleene; requisitos con término que gobiernan sus magnitudes; solo se piden los requisitos de los términos desconocidos que deciden | `predicados.py` | `test_reglas.py` |
| Evaluación de R1–R5: estados, «por qué no» con margen para `≥`, `≤` y `=` (E6), requisitos (E5), guardas G1b, G4 (manifiestos, réplicas, declaración, conflicto) y G5 evaluadas con su condición del catálogo, exclusión R3–R5, alternativas R1–R2 (`calificadores.alternativas`, en el orden de la preferencia declarada en la observación o, si no hay, la del catálogo), calificadores, postcondiciones, ficha | `evaluacion.py`, `diagnostico.py` | `test_reglas.py`, `test_v1.py`, `test_prioridad.py` |
| Prioridad (03): peso por exposición `W_j(ρ)`, mediana e intervalo, grupos de empate por solape y desempate lexicográfico con su criterio, energía y carbono como columnas modeladas, instrucciones, *hotspots*, abstenciones de la capa y ventanas de diagnóstico devueltas | `prioridad.py` | `test_prioridad.py` |
| Informe 1.0.0 validado por `plataforma.modelo`, con líneas base, guardas resumidas y advertencias (sin candidatos se declara con sus conteos) | `diagnostico.py` | todas las pruebas pasan por `desde_json(Informe, …)` |
| `plataforma diagnosticar OBSERVACION [--salida INFORME] [--json] [--parametro ID=VALOR]` y texto legible | `plataforma/cli.py`, `operaciones/texto.py` | `operaciones/test_cli.py` |
| Propiedades P1–P9 con observaciones generadas; tabla de V1 (07 §7.1) y perturbaciones fuera de línea | `test_propiedades.py`, `test_v1.py` | 17 + 17 pruebas |
| Reproducción de la relectura | `operaciones/relectura.py`, `test_relectura.py` | §4 |
| Instantáneas del informe y del texto en las 15 celdas, con su guion; paso nuevo en `verificar.sh` | `operaciones/instantaneas.py`, `plataforma/instantaneas/diagnostico/` | `instantaneas.py --check`; una celda de cada sistema también en la suite |
| Enmiendas E4–E6 registradas | `02-catalogo.md` §2.11, `catalogo.json` | §5 |

Rendimiento: 68 000 spans sintéticos se diagnostican en 1,4 s; una celda de Online Boutique (unos
5 000 spans) en menos de 0,1 s.

## 2. Interfaz para `recolectar` y `comparar`

**Motor.** `plataforma.operaciones.diagnosticar(leida, catalogo=None, sustituciones=None, commit="actual",
base=None)` → `modelo.informe.Informe`. `leida` es la `ObservacionLeida` de `modelo.leer_observacion`;
`sustituciones` son parámetros de sensibilidad (quedan `desviado`); `commit=None` deja la procedencia sin
registrar (instantáneas); `base` es el directorio de la observación, para leer las muestras de cuerpos de
R4. `operaciones.texto.informe_legible(informe)` da el texto. Para el detalle, `trazas.admitir(leida)` →
`Admision` (trazas, llamadas, descartes, servidores, asíncronas, accesos, resolución) y
`magnitudes.Medidas(documento, admision, presentacion(catalogo), metricas)` exponen cada magnitud.

**Lo que `recolectar` debe escribir para que nada se abstenga por falta de datos** (todo cabe en el
modelo 1.0.0 sin cambios):

- `trazado.estructura: arbol`, spans `server` de todos los servicios y `padre` en todos; `trazado.muestreo`
  declarado (`completo` o `cabecera_uniforme`); `resolucion_us` si se conoce.
- En spans cliente, `destino` cuando no haya hijo servidor; `http.metodo`, `http.url` y `http.ruta` (la clave
  HTTP se deriva de la URL); en gRPC, `rpc.servicio` y `rpc.metodo`, `clave_lectura` con la huella de la
  petición serializada.
- `tamanos` con `unidad: carga_util` y `comprimido: false`; `huella_respuesta` de tipo `hash` (la de tamaño
  no detecta cambios de contenido, 06 §6.7); `instancia` (nombre del pod).
- `clasificacion_servicios`: `servicio_entrada`, clases de almacenes, intermediarios y telemetría (el
  colector), `almacenes_de` si un proveedor no emite spans de acceso; `servicios_con_actividad_propia`.
- `puntos_de_acceso`: `plantillas_ruta` del sistema (06 §6.5), `rutas_salud`, `metodos_lectura` de gRPC.
- Ventanas: `meseta`, `drenaje` y `silencio` (el silencio se empareja con la meseta anterior saltando el
  drenaje); para la prioridad, al menos tres mesetas con el trazado apagado, `metricas.jsonl` con `cpu.stat`
  en los bordes (y `perf` si se capturan contadores) y `unidad_funcional.conteo_externo` por ventana.
- `manifiestos` con los objetos de autoescalado y las réplicas por ventana (G4); declaraciones del
  protocolo (`sin_estado`, `tolerancia_obsolescencia`, `proyecciones`, `operacional`, `alpha`,
  `factor_emision`).

`relectura.boutique_factibilidad()` es un ejemplo mínimo de conversión de un volcado Jaeger a una
observación con árbol (sin métricas ni manifiestos); sirve de prototipo para el lector de `recolectar`.

**Lo que `comparar` puede tomar del informe.** Identificadores de resultado estables
(`R2|POST /orders|orders->user`); `postcondicion {magnitud, comparador, valor, en_toda_transaccion}` de
cada emitida o bloqueada; `entradas.parametros` y la huella del catálogo, para exigir los mismos;
`prioridad.ventanas_diagnostico`, para rechazar como «antes» una ventana usada para priorizar (03 §3.6). La
observación «después» se admite con `trazas.admitir` y sus magnitudes (`M_t`, `R_t`, `β`, `n_s`,
`h_inter`) se calculan con las mismas `Medidas`. El contrato de salida es el de E4: unas observaciones no
comparables son una entrada rechazada (código 2) con su categoría.

## 3. Decisiones de interpretación

Donde la especificación no fija el caso se tomó la lectura más conservadora; las marcadas con (P) se
proponen como enmienda en §6.

1. (P) **R1, `existe_operacion`.** Una operación con pocas trazas o mala calidad da un término desconocido, y
   la existencia sobre {falso, desconocido} es desconocida: R1 se abstiene en lugar de afirmar
   `no_emitida`. Es coherente con E5, pero hace que una operación rara que usa la arista abstenga R1.
2. (P) **G5 `no_tolera`.** Sin tolerancia no hay τ ni `h_inter`; la guarda bloquea igual, como piden 02 §2.8
   y la tabla de V1, salvo que otro término ya falsee el predicado (entonces `no_emitida`). El término de
   `h_inter` queda desconocido. Contradice «bloqueada significa siempre habría disparado» (01 §1.5).
3. (P) **Aristas sin candidato por operación.** Si una arista solo aparece en trazas huérfanas o ambiguas, o
   la observación es plana sin firma, se informa un candidato R1 y otro R2 sin operación, `abstenida` con
   el motivo (`propagacion_rota`, `referencia_al_padre`, `calidad_de_trazas`). 01 §1.5 no los define como
   candidatos; sin ellos la abstención sería silenciosa (P9).
4. **Observación plana.** La completitud no es observable: con firma se toma por declarada (resultado
   `por_declaracion`); una traza sin firma que coincida es huérfana; sin ninguna firma declarada, la traza
   queda `sin_operacion` (no cuenta como propagación rota).
5. **Semántica de `operacion_por_firma`** (f1-cierre, decisión 6): las firmas se prueban en orden y gana la
   primera cuyos elementos aparecen como subsecuencia de las llamadas ordenadas por `(inicio, id)`; un
   elemento es un punto de acceso o `consumidor: punto de acceso`.
6. **Cotas que deciden.** Un segundo consumidor observado hace `ex < 1` aunque falte cobertura; una
   escritura observada hace `W > 0` aunque `cob(v)` no esté verificada; un almacén observado refuta
   `Alm(v) = ∅`. En los tres casos el término es falso y decide (E2); el valor sin cobertura nunca hace
   verdadero un término.
7. **`Alm(v)` no observable** si `v` no emite spans de aplicación y no hay `almacenes_de`: requisito
   `cobertura_de_llamadores`.
8. **Salud y telemetría.** Una traza cuya raíz es una sonda de salud se descarta entera (`trazas_salud`);
   los spans de telemetría (clase del servicio o del destino) se descartan y una traza que queda vacía se
   cuenta como `trazas_vacias`.
9. **R3.** Candidato todo `(u, v, ep)` con llamadas en la meseta o en el silencio (01 §1.5); la meseta se
   empareja con el primer silencio posterior, saltando el drenaje; con varios pares se suman llamadas y
   duraciones. Sin silencio: `sin_silencio`.
10. **R5.** Solo son candidatos los puntos de acceso de lectura conocida: en gRPC hace falta
    `metodos_lectura` (sin ella, una advertencia lo dice). El recurso de `W` es el primer segmento estático
    en HTTP y el servicio en gRPC, salvo `recursos_relacionados`. Con instancia desconocida, la caché exige
    saber por los manifiestos que el consumidor tiene una réplica. La huella de tamaño se deriva de
    `tamanos.respuesta` si no hay huella registrada. Por lo mismo, `incluye_escritura` (E3) vale `null` si alguna llamada
    agregable es gRPC y la observación no declara sus métodos de lectura.
11. **Clave HTTP** derivada de la URL (01 §1.1) si el span no trae `clave_lectura`.
12. **Variante** modal; un empate se resuelve por orden alfabético (composición, lote, mixta).
13. **G4.** El origen nombra las fuentes que activan la guarda (`ambas` si las dos la activan); conflicto es
    «no» declarado frente a «sí» evidenciado. Servicios del alcance: `u` y `v` en R1 y R3, `u` en R5
    (cachés por réplica). Un servicio ausente del volcado deja la evidencia desconocida salvo declaración.
    `operacional[].alcance` se compara con el servicio, `u->v` o `u->v|ep`.
14. **G1b** por registro de contenedor: saturado si algún `θ ≥ θ_sat` en una meseta; sin límite en todos los
    registros, `no_aplicable`; con contadores reiniciados o sin periodos, desconocido.
15. **Prioridad.** Ventanas de diagnóstico: las mesetas con métricas, las de trazado apagado si las hay (si
    no, `medido_con_trazado`). En R1-biblioteca el término del consumidor suma todos los de `Cons(v)` con
    `γ_v = 1`. La preferencia (R2 y R5 antes que R1) se aplica como primer criterio dentro de cada grupo de
    empate. La mediana de `W_j` es la ordinaria (descriptiva).
16. **Muestra de cuerpos de R4**: JSON Lines con su huella. Una fila trae sus tamaños medidos
    (`{bytes, bytes_proyectado}`, la forma de la muestra de la campaña S3 en
    `plataforma/entorno/campana/s3/`) o el cuerpo (un objeto, o su texto en `cuerpo`); para un cuerpo, el
    tamaño es el de su codificación JSON compacta y el proyectado el del objeto reducido a los campos
    declarados. Si la muestra mezcla puntos de acceso, se toman las filas con el `punto_de_acceso` del
    alcance. Con la muestra de S3, `u_frac` de `GET /customers/{id}` sale 253/389 (0,6504), el valor que
    registra su declaración.
17. **Wilson** con el cuantil normal exacto del nivel inscrito (95 %); la relectura usaba 1,96. Las
    diferencias son menores que 0,001.
18. **Línea base `k/n`** sobre todas las llamadas de la meseta, también las de trazas huérfanas, como la
    relectura.
19. **Requisitos con término** (E5) en `estadisticos.requisitos`, no en `terminos`.
20. **C3** (marca de truncado del cliente de trazado) no se evalúa: la especificación no dice qué atributo la
    lleva.

## 4. Reproducción de la relectura y diferencias

Sobre las observaciones que produce el adaptador heredado desde `documentacion/solucion/` (nueve celdas de
Sock Shop, seis de Online Boutique) y sobre las 985 trazas con árbol de factibilidad, con las declaraciones
de la relectura (`operaciones/relectura.py`), el motor da las mismas magnitudes y los mismos estados que
`resultados/relectura.json` en 204 pares operación–arista de la relectura plana y en las seis operaciones
de factibilidad (`test_relectura.py`, 18 pruebas):

- Sock Shop: 3 llamadas `orders → user` por pedido en 450 de 450 trazas originales y 1 en 450 de 450 tras
  R2; R2 `emitida` con márgenes 1 y 1/2, composición, clase `variable`; tras R2, `no_emitida` (−1/2); R4
  `no_emitida` por el tamaño (389 B frente a 1448, margen −1059) sin necesitar la proyección; R5
  `abstenida`; `h`, `h_inter`, `δ` y aciertos de la caché idénticos para τ ∈ {1, 10, 60, 300} s; `k/n` con
  `k = 2` y regla ingenua iguales.
- Online Boutique: las 2, 5 y 9 emisiones por celda de 06 §6.4; `checkoutservice → productcatalogservice`
  en 10/1 con `f_rep = 17/33`, margen 1/66 y `frontera_incierta`; `incluye_escritura` en las composiciones de
  `checkout`; `checkoutservice → currencyservice` `abstenida` por `propagacion_rota` solo en esa arista.
- Factibilidad: 164 transacciones y 8 huérfanas, N_o de las seis operaciones, `M_t` y `R_t`, cobertura
  (850/851, 116/115) y exclusividad iguales.

| Diferencia | Quién tiene razón respecto de la especificación |
|---|---|
| R3: la relectura decía «sin candidatos» (solo miraba alcances con llamadas en el silencio); el motor da `no_emitida` por `n_s = 0` (margen −2) en cada punto de acceso con llamadas en la meseta | El motor: 01 §1.5 define el candidato de R3 con llamadas «en meseta o silencio» |
| Abstenciones con más requisitos: la celda 1/1 de Online Boutique nombra `pocas_trazas` y `calidad_de_trazas` (`inc_o = 1/2`); Sock Shop R5 nombra además `instancia_del_consumidor` | El motor: la relectura no miraba la calidad en la campaña y usaba una declaración de una réplica de `orders` que no está en la observación |
| R5 en Online Boutique: `GetCart` y `GetQuote` quedan `no_emitida` por `W > 0` (escrituras observadas al mismo servicio: `EmptyCart`, `AddItem`, `ShipOrder`), no `abstenida` | El motor (E2: el término falso decide); la relectura no calculó `W` |
| Factibilidad, R1: `frontend → adservice`, `cartservice`, `recommendationservice` y `recommendationservice → productcatalogservice` quedan `abstenida` (`pocas_trazas`), no `no_emitida` | Ninguno sin enmienda: es la decisión 1 (§3); la relectura ignoraba las operaciones con pocas trazas |
| Factibilidad, raíces extra de hoja: 487 frente a 495 | El motor: 01 §1.2.3 las cuenta en trazas con raíz; la relectura sumaba una por cada huérfana |
| Factibilidad, descartes: 612 trazas de salud y 201 vacías frente a 68 y 745 | Ninguno (mismo total, 813): el motor descarta entera la traza de una sonda gRPC de salud; la relectura la vaciaba |
| Resolución temporal por servicio: `currencyservice` y `paymentservice` dan 1000 µs en factibilidad; la relectura calculaba una sola para todos | El motor: 01 §1.3.1 define `ε(u)` por servicio. Solo afecta al calificador temporal y no cambia ninguna clase de la tabla |

## 5. Enmiendas registradas

| Id | Qué cambia | Texto corregido |
|---|---|---|
| E4 | Contrato de salida 0/1/2 en toda la línea de comandos; la categoría del error en el mensaje y en la salida estructurada | 05 §5.5; 01 §1.2.1 |
| E5 | `N_o ≥ N_min` es requisito de R1 y R2, no término: con pocas trazas, `abstenida` | 02 §2.1, §2.2; 01 §1.2.5; ejemplo de 05 §5.4.1 |
| E6 | Comparadores `≥`, `≤` y `=` con su margen | 01 §1.0; 02 §2.9 |

Ningún valor de parámetro cambió. El catálogo lista E1–E6 en `enmiendas_aplicadas`; sigue en la versión
1.0.0 (f1-cierre, decisión 11).

## 6. Propuestas de enmienda (no aplicadas)

1. **`existe_operacion`** (decisión 1): decidir si una operación por debajo de `N_min` es un testigo
   desconocido (lectura actual) o simplemente no es testigo (lo que hacía la relectura). La segunda deja
   `no_emitida` en factibilidad cuatro aristas que hoy se abstienen.
2. **G5 `no_tolera`** (decisión 2): o se admite que G5 bloquee sin evaluar `h` (y 01 §1.5 lo dice), o se
   declara `abstenida` con motivo `no_tolera`. La tabla inscrita de V1 espera `bloqueada`.
3. **P7 y la latencia.** La simulación de caché (01 §1.4.4) fija la caducidad en `t1(c) + τ`, de modo que la
   duración del span que llena la caché (una latencia) puede cambiar `h_inter`. P7 afirma independencia de
   la latencia. Opciones: anclar la caducidad en `t0` o excluir explícitamente ese uso de P7.
4. **Candidatos sin operación** (decisión 3): añadirlos a 01 §1.5.
5. **Atributo de truncado** del cliente de trazado para C3 (decisión 20).
6. **Forma de `operacional[].alcance`** (decisión 13) y **peso de R1-biblioteca** (decisión 15) en 03 §3.2.

## 7. Lo que queda

| Pendiente | Fase |
|---|---|
| `recolectar` con estructura de árbol, tamaños con unidad, claves y huellas gRPC, métricas, energía y manifiestos (§2) | F3 |
| `comparar`: postcondiciones, G3, G4 entre antes y después, ventanas disjuntas y veredicto de efecto | F4 |
| Añadir el paso `instantaneas_diagnostico` al flujo `.github/workflows/plataforma.yml` (fuera de las rutas de este trabajo; `verificar.sh` ya lo corre) | — |
| Decidir las propuestas de §6 antes de las campañas | autores |
| Rejilla de sensibilidad en el informe (hoy se obtiene llamando con `--parametro`) | F3 |
| Validación con `jsonschema` como dependencia de desarrollo (f1-cierre) | F2 |
