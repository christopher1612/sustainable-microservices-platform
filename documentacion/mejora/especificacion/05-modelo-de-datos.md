# 5. Modelo de datos: observación e informe

Especificación del catálogo, versión 1.0. Fecha: 2026-11-14. Define lo que la plataforma ingiere
(**observación**) y lo que emite (**informe** y, al comparar antes y después, **comparación**, §5.7,
enmienda E11). Sustituye, como base de diseño, al esquema de observación
por aristas propuesto en [I-08] §7.b: allí la unidad era la arista agregada; aquí es el span, y las aristas
son derivadas. Notación de `01-modelo-y-predicados.md` (§1.x). Marcas como en los documentos anteriores.

## 5.0 Principios

1. **Fuera de línea y congelado.** `recolectar` escribe archivos con su huella; `informe` y `comparar`
   operan solo sobre esos archivos. La reproducibilidad no depende del clúster [I-08] §7.f.
2. **Tipado y validado.** Clases de datos con validación en tiempo de ejecución (biblioteca estándar) y un
   JSON Schema 2020-12 publicado para cada documento; el validador de JSON Schema solo como dependencia de
   desarrollo [I-08] §7.b.
3. **Nada implícito.** Lo que no está en la observación no existe: un campo ausente no es cero, una
   declaración ausente no es «sí» ni «no» (§1.5, evaluación trivalente).
4. **Trazabilidad.** Cada cifra del informe puede seguirse hasta un archivo con huella SHA-256.

## 5.1 Versionado

- Cada documento lleva `esquema` (`plataforma/observacion`, `plataforma/informe`, `plataforma/catalogo`,
  `plataforma/comparacion`) y `version` semántica `MAYOR.MENOR.PARCHE`.
- **MAYOR**: cambia el significado o el tipo de un campo existente, o se elimina un campo. Un lector rechaza
  un MAYOR que no conoce, con error (no con abstención).
- **MENOR**: campos nuevos opcionales. Un lector ignora los campos que no conoce de un MENOR superior y lo
  advierte.
- **PARCHE**: aclaraciones sin efecto en los datos.
- El informe registra la versión de la observación, del catálogo (con su SHA-256), de la plataforma (con el
  commit) y el conjunto completo de parámetros efectivos.
- **Adaptador heredado** `v0`: lee la observación actual (`{aristas, completo, silencio_por_arista, …}`) y
  los registros `*Spans.jsonl`; produce una observación `1.x` con `estructura: plana`. Otro adaptador
  reproduce, sobre la observación, la salida del motor actual byte a byte; los guiones
  `recalcular_cobertura`, `recalcular_boutique` y `sensibilidad_k --check` lo comprueban en integración
  continua.

## 5.2 Observación `plataforma/observacion` 1.0.0

Documento JSON (con las tablas grandes en archivos JSON Lines comprimidos referenciados por huella).

### Cabecera

| Campo | Tipo | Obligatorio | Contenido |
|---|---|---|---|
| `esquema`, `version` | cadena | sí | `plataforma/observacion`, `1.0.0` |
| `sistema` | objeto | sí | `nombre`, `version`, `namespace`, `imagenes` (lista de `{servicio, imagen, digest}`) |
| `protocolo` | objeto | sí | `id`, `archivo`, `sha256` y `commit` del protocolo inscrito; `condicion` (brazo), `nivel_carga`, `repeticion`, `bloque` |
| `anfitrion` | objeto | sí | `no_turbo`, `perf_event_paranoid`, `nmi_watchdog`, `swappiness`, `gobernador`, `cpuset_generador`, `kernel`, `modelo` |
| `ventanas` | lista | sí | `{id, tramo ∈ {meseta, silencio, reposo, drenaje, arranque}, inicio_us, fin_us, trazado: bool}`; sin solaparse |
| `unidad_funcional` | objeto | sí | `nombre`, `operacion` (`servicio_entrada`, `metodo`, `ruta_plantilla`), `criterio_exito` (código de estado), `conteo_externo` por ventana con su `fuente` |
| `fuentes` | lista | sí | `{id, tipo ∈ {jaeger, otlp, zipkin, prometheus, cgroup, rapl, perf, manifiestos}, archivo, sha256, consulta, limite, truncada: bool, descartes: {motivo: n}}` |
| `trazado` | objeto | sí para predicados por traza | `muestreo` (`{politica ∈ {completo, cabecera_uniforme, otra}, tasa}`), `resolucion_us` por servicio (declarada o «inferida»), `estructura ∈ {arbol, plana}` |
| `clasificacion_servicios` | objeto | sí | `{servicio: clase}` para almacenes, intermediarios y telemetría; `servicio_entrada`; `servicios_con_actividad_propia`; `almacenes_de` (`{proveedor: [almacén]}`) |
| `puntos_de_acceso` | objeto | sí | `plantillas_ruta` (lista ordenada de `{regex, plantilla}`); `rutas_salud`; `metodos_lectura` (gRPC); `recursos_relacionados` (opcional, para escrituras de R5) |
| `declaraciones` | objeto | no | §5.3 |
| `carga` | objeto | sí | `generador`, `modelo ∈ {abierto, cerrado}`, `tasa` o `usuarios`, `cardinalidad_claves` (`{cuentas, productos, …}`), `semilla` |

### Spans (`spans.jsonl.gz`)

Un registro por span, tras deduplicar por `(traza, span, tipo)`:

| Campo | Tipo | Obligatorio | Notas |
|---|---|---|---|
| `traza`, `span` | cadena | sí | |
| `padre` | cadena o `null` | sí (puede ser `null`) | `null` solo si no se registró; nunca se omite |
| `referencias` | lista | no | `{tipo ∈ {CHILD_OF, FOLLOWS_FROM}, span}` |
| `servicio`, `instancia` | cadena | sí, `instancia` puede ser `null` | `instancia` = nombre del pod |
| `tipo` | enumerado | sí | `server`, `client`, `producer`, `consumer`, `internal` |
| `nombre` | cadena | sí | |
| `inicio_us`, `duracion_us` | entero | sí | |
| `ventana` | cadena o `null` | sí | id de la ventana que contiene `inicio_us` |
| `estado` | objeto | sí | `{error: bool, http: entero o null, rpc: cadena o null}` |
| `http` | objeto o `null` | no | `{metodo, url, ruta, ruta_plantilla}` |
| `rpc` | objeto o `null` | no | `{sistema, servicio, metodo}` |
| `destino` | objeto o `null` | en spans cliente | `{servicio, por ∈ {hijo_servidor, rpc, anfitrion, peer}}` o `null` con motivo en `descartes` |
| `tamanos` | objeto o `null` | no | `{peticion, respuesta, unidad ∈ {carga_util, cable}, comprimido: bool}`; cada valor entero o `null` |
| `clave_lectura` | cadena o `null` | no | Clave canónica (§1.1) o su huella SHA-256 |
| `huella_respuesta` | objeto o `null` | no | `{tipo ∈ {hash, tamano}, valor}`; desde 1.2.0, `forma ∈ {bytes, canonica}` con `tipo: hash` |
| `atributos` | objeto | no | Resto de atributos, sin perder ninguno |

### Métricas por servicio (`metricas.jsonl`)

Un registro por `(ventana, pod, contenedor)` con los valores en los dos bordes de la ventana (no solo la
diferencia, para poder detectar reinicios y desbordes):

`{ventana, servicio, pod, contenedor, cgroup, cpu: {usage_usec, nr_periods, nr_throttled, throttled_usec},
memoria: {current_muestras: [...], pgfault, pgmajfault, workingset_refault_anon, workingset_refault_file,
pswpin, pswpout, psi_some_total_us, psi_full_total_us}, perf: {instrucciones, ciclos, ciclos_ref,
time_enabled, time_running} | null, red: {rx_bytes, tx_bytes} | null, limite_cpu_milinucleos | null,
reiniciado: bool}`.

### Energía (`energia.jsonl`)

`{ventana, dominio ∈ {package, core, uncore, dram, psys}, energia_uj_inicio, energia_uj_fin,
max_energy_range_uj, desbordes}`. Nunca se suman `core` y `package`.

### Manifiestos

`{archivo, sha256, objetos_autoescalado: [{tipo ∈ {HorizontalPodAutoscaler, ScaledObject,
VerticalPodAutoscaler}, nombre, objetivo}], despliegues: [{nombre, servicio, replicas_declaradas,
replicas_por_ventana: {ventana: [min, max]}, limites, volumenes_persistentes: bool}], nodos: [{nombre,
region, zona}]}`.

### Marcas de la recolección y versión 1.1.0

**Fuente truncada.** `limite` es el número máximo de trazas que se pidió en cada consulta (el parámetro
`limit` de la API de Jaeger o su equivalente) y `consulta`, el texto completo de la consulta (URL con sus
parámetros, o la ruta del archivo de la que se leyó si la consulta no se conoce). `truncada` es verdadero
si alguna consulta de la fuente devolvió al menos `limite` trazas, o si el volcado lo declara (campo
`truncado` del censo del arnés). Con un límite desconocido (`limite: null`) y sin declaración, `truncada` es
falso y la recolección lo advierte: es una suposición, no un dato.

**Span truncado (C3, 01 §1.2.3).** El atributo `plataforma.truncado` de un span marca que el cliente de
trazado o el colector descartaron parte de él: `{origen, elementos: {atributos, eventos, enlaces}, limite}`,
con `origen ∈ {otlp, jaeger, zipkin, instrumentacion}`, los conteos descartados que la fuente declara (OTLP
`droppedAttributesCount`, `droppedEventsCount`, `droppedLinksCount`; una advertencia de Jaeger que contiene
«truncat») y el límite configurado si se conoce (o `null`). Una instrumentación propia lo declara con la
etiqueta `trazado.truncado` (verdadero, o el número de elementos descartados). Una traza con algún span
marcado es incompleta.

**Versión 1.1.0 (MENOR).** Campos opcionales; una observación 1.0.0 sigue siendo válida y significa lo
mismo:

- `metricas[].lectura` y `energia[].lectura`: `{nivel ∈ {pod, servicio, anfitrion}, bordes ∈ {lecturas,
  diferencia}, no_registrados: [campo]}`. Ausente equivale a `{nivel: pod, bordes: lecturas,
  no_registrados: []}`. Con `bordes: diferencia` la fuente solo guardó la diferencia en la ventana (el
  registro del arnés): cada contador vale `{inicio: 0, fin: Δ}` y un reinicio solo se conoce por el estado
  de los pods. Con `nivel: servicio`, el registro suma los pods del servicio y `pod` repite el servicio.
  `no_registrados` nombra, con su ruta (`cpu.nr_periods`, `memoria.current_muestras`,
  `energia_uj_inicio`), los campos que la fuente no registró: llevan 0 como relleno y el motor los trata
  como desconocidos, nunca como cero.
- `manifiestos.asignaciones`: `[{pod, servicio, nodo, ventanas: [id]}]`, el nodo en que corrió cada pod en
  las ventanas en que se observó (de los volcados de `kubectl get pods -o json` o del registro del arnés).

**Versión 1.2.0 (MENOR, enmienda E18).** También solo campos opcionales; una observación 1.0.0 o 1.1.0
sigue siendo válida y significa lo mismo:

- `anfitrion`: el estado del anfitrión que el arnés registra en su cabecera, `epp` (preferencia de energía
  y rendimiento del gobernador), `perfil_energia` (`powerprofilesctl get`), `perfil_plataforma`
  (`/sys/firmware/acpi/platform_profile`), `smt` (1 o 0), `cpus_en_linea`, `frecuencia_min_khz` y
  `frecuencia_max_khz`, `cpuset_nodos` (`{nodo: {cpus, efectivo}}`, el `cpuset.cpus` configurado y el
  efectivo de cada nodo del clúster) y `afinidad_arnes` (CPU en que corre el arnés). Cada uno vale `null`
  si no se registró.
- `unidad_funcional.conteo_externo[]`: `archivo` y `sha256`, el registro del generador del que sale el
  conteo, relativo al directorio de la observación, y su huella.
- `huella_respuesta.forma ∈ {bytes, canonica}` en los spans con `tipo: hash`: el hash es de los bytes del
  cuerpo o de su forma canónica (claves ordenadas y listas de valores simples ordenadas). Ausente equivale a
  `bytes`. La forma canónica solo se toma cuando el archivo de declaraciones del sistema la pide para ese
  proveedor (`huellas_respuesta`, §5.3); un span hacia ese proveedor que no la trae queda sin huella, nunca
  con la de los bytes.
- `archivo_declaraciones`: `{archivo, sha256, version}`, el archivo de declaraciones del sistema (§5.3) con
  que se recolectó la observación: su nombre sin directorio (para que la huella no dependa de la máquina),
  su SHA-256 y su versión. `comparar` lo usa para exigir las mismas declaraciones en los dos lados.

**Versión 1.3.0 (MENOR, enmienda E15).** `declaraciones.carbono_incorporado` (§5.3), la declaración
opcional del término `M` del SCI.

**Versión 1.4.0 (MENOR, enmienda E21).** Solo campos opcionales:

- `fuentes[].consultas`: `[texto]`, cada consulta de una fuente que funde varias respuestas en un solo
  archivo (el censo de Online Boutique consulta Jaeger una vez por servicio y guarda el documento fundido),
  por separado y en el orden en que se hicieron; entonces `consulta` es `null`. Una fuente de una sola
  consulta sigue usando `consulta`.
- `carga.arranque_s` y `carga.viajes_arranque`: la duración del arranque del generador antes de la meseta
  del censo (s) y los viajes emitidos en él. No cuentan en la unidad funcional: el conteo externo del censo
  es el de la meseta.

La recolección escribe la versión mínima que expresa el contenido: 1.4.0 si lleva alguno de los campos de
1.4.0; si no, 1.3.0 si las declaraciones traen `carbono_incorporado`; si no, 1.2.0 si la observación lleva
alguno de los campos de 1.2.0; si no, 1.1.0, con los mismos bytes que antes. Desde 1.2.0 registra siempre
`archivo_declaraciones`.

### Validación adicional en código

`fin_us > inicio_us` y ventanas sin solape; `duracion_us ≥ 0`; booleanos estrictos (la cadena `"false"` es un
error, no verdadero [I-08] N3); conteos enteros no negativos; identidad única de span; toda referencia de
`ventana` existe; si `trazado.estructura = arbol`, debe haber spans `server`; si una fuente tiene
`truncada: true`, la observación es **no evaluable** (§1.2.1).

## 5.3 Declaraciones

Toda declaración lleva `origen` (`operador`, `analisis_estatico`, `medida`) y, si procede, `evidencia`.

| Declaración | Forma | Uso |
|---|---|---|
| `sin_estado` | `[{servicio, declarado: bool}]` | R1-biblioteca; se refuta con `Alm(v) ≠ ∅` |
| `tolerancia_obsolescencia` (G5) | `[{proveedor, punto_de_acceso, tolerancia_s: número, clave_completa: bool} \| {proveedor, punto_de_acceso, no_tolera: true}]` | R5 |
| `proyecciones` | `[{consumidor, proveedor, punto_de_acceso, direccion, campos: [...], muestra: archivo, sha256} \| {..., bytes_usados, metodo}]` | R4 |
| `operacional` (G4) | `[{alcance, etiqueta}]` o `{sin_politicas_operacionales: true}`; `alcance` es un servicio (`orders`), una arista (`orders->user`) o una arista y un punto de acceso (`orders->user\|GET /customers/{id}`), y alcanza a todo candidato cuyo servicio, arista o arista y punto de acceso coincidan | G4 |
| `factor_emision` | `{valor_g_kwh, tipo ∈ {medio, margen_combinado, margen_operacion, ciclo_de_vida}, fuente, anio, url}` | Carbono; G3 en `comparar` |
| `alpha` | `{w_por_nucleo, intervalo, r2, ventanas_calibracion: [...]}` | Energía asignada; se rechaza si las ventanas coinciden con las de diagnóstico |
| `operacion_por_firma`, `activacion_unica` | §1.2.6 | Solo para observaciones planas; rotulan los resultados `por_declaracion` |
| `preferencia` | lista ordenada de reglas | Presentación de alternativas (`02-catalogo.md` §2.7) |
| `carbono_incorporado` (opcional, enmienda E15; observación 1.3.0) | `{te_kgco2e, vida_util_anios, fraccion_reservada, fuente}`: huella del equipo (kgCO₂e, > 0), vida útil (años, > 0), fracción del equipo reservada a la carga (en (0, 1]) y su fuente | Término `M` del SCI (`04-marco-taxonomico.md` §4.4), informado aparte de `O`: por ventana, `M/R = TE · 1000 · t / (VU · 365,25 · 86 400) · RS / U` gCO₂e por unidad funcional, con `t` la duración de la ventana en segundos y `U` sus unidades; el informe da la mediana de las ventanas (`incorporado_ug_uf`), el SCI con `M` (`sci_ug_uf`) y sin él (`operacional_ug_uf`). Si falta, `M` queda ausente con su motivo y el SCI se informa solo con el término operacional, dicho así |

**Archivo de declaraciones del sistema `plataforma/declaraciones` 1.2.0** (enmiendas E18 y E15). Lo que la
telemetría no dice y la recolección necesita se versiona por sistema junto al plan de campaña, con su
esquema JSON publicado: `sistema`, `clasificacion_servicios`, `puntos_de_acceso`, `unidad_funcional`
(nombre, operación y criterio de éxito), `trazado` (muestreo y resolución por servicio), `tamanos` (unidad y
compresión por servicio emisor), `alias_servicios` y `servicios_rpc` (nombres de la telemetría), las
declaraciones de esta sección (`declaraciones`) y `pendientes` (lo que no consta y queda ausente a
propósito). Toda entrada lleva su origen y su evidencia. La versión 1.1.0 (MENOR) añade
`huellas_respuesta`: `[{proveedor, punto_de_acceso | null, forma ∈ {bytes, canonica}, origen, evidencia}]`,
la forma de la huella de respuesta que vale para un proveedor (`punto_de_acceso: null`) o solo para uno de
sus puntos de acceso (`«MÉTODO plantilla»` o método gRPC). La versión 1.2.0 (MENOR) admite en
`declaraciones` el carbono incorporado (`carbono_incorporado`, tabla anterior). La observación registra el
archivo usado en `archivo_declaraciones` (§5.2).

**Declaraciones de `comparar`** (enmienda E13). Las da el operador al comparar (`--declarar
ASPECTO=EVIDENCIA`), con su evidencia como texto, y quedan en `entradas.intervencion.declaraciones` del
documento de comparación (§5.7). Respaldan un aspecto de una guarda de `comparar` que no tiene evidencia
en algún lado; una evidencia de cambio prevalece sobre ellas (conflicto: se bloquea).

| Declaración | Respalda | Ejemplo de evidencia |
|---|---|---|
| `sin_politicas_operacionales` | G4: autoescalado y réplicas (también vale la declaración `operacional` de las dos observaciones) | `replicas: 1` en los manifiestos; sin HPA ni `ScaledObject` |
| `asignacion_fija` | G4: asignación de pods a nodos | `nodeSelector` del componente |
| `anfitrion_fijo` | Control del anfitrión: turbo, gobernador y perfil de energía | Protocolo de la campaña con `no_turbo` y el perfil fijados |

## 5.4 Informe `plataforma/informe` 1.2.0

Las versiones 1.1.0 y 1.2.0 añaden cada una un bloque opcional a la 1.0.0 (MENOR, enmienda E20): un informe
1.0.0 sigue siendo válido y significa lo mismo. `diagnosticar` escribe la versión mínima que expresa el
contenido: 1.0.0 sin energía, 1.1.0 si lleva `carbono` y 1.2.0 si lleva `sensibilidad` (con o sin
`carbono`).

| Campo | Contenido |
|---|---|
| `esquema`, `version` | `plataforma/informe`, `1.0.0`, `1.1.0` o `1.2.0` |
| `entradas` | `observacion_sha256`, `catalogo: {version, sha256}`, `plataforma: {version, commit}`, `parametros` (todos los efectivos), `enmiendas_aplicadas` |
| `evaluable` | `{valor: bool, motivos: [...]}`; si es `false`, no hay `resultados` |
| `calidad` | Trazas leídas, admitidas, ambiguas, huérfanas, incompletas, no nominales, raíces extra de hoja, descartes por motivo; `inc_W`; `orf` por arista; resolución por servicio |
| `operaciones` | `[{id, N_o, inc_o, w, nu}]` |
| `aristas` | `[{u, v, llamadas, cob_v, ex, consumidores_v, k_estrella, k_superados}]` (incluye la línea base `k/n`) |
| `linea_base` | `{k_n: [...], ingenua: {elige, eleccion_unica}}` |
| `guardas` | `[{id ∈ {G1a, G1b, G3, G4, G5}, estado ∈ {activa, inactiva, satisfecha_por_construccion, no_aplicable, no_evaluada}, origen ∈ {declarada, evidenciada, ambas, catalogo}, conflicto: bool, evidencia: [...]}]` |
| `resultados` | §5.4.1 |
| `prioridad` | `{estado, ventanas_diagnostico: [...], orden: [{resultado_id, rango, grupo_empate, W: {mediana, min, max}, componentes, energia_j_uf, carbono_ug_uf, instrucciones_uf, criterio_desempate}]}` |
| `hotspots` | `[{servicio, cuota: {mediana, min, max}, en_H: bool, recomendaciones: [...], etiqueta ∈ {tocado, cobertura_incompleta, sin_causa_comunicacional}}]` |
| `carbono` | Opcional, desde 1.1.0: §5.4.2 |
| `sensibilidad` | Opcional, desde 1.2.0: §5.4.3 |
| `advertencias` | Lista de cadenas legibles |

En `entradas.parametros`, cada parámetro lleva `{valor, inscrito, desviado, en_rejilla}`: el valor efectivo,
el inscrito, si se aparta de él (`desviado` concuerda con los dos) y si el efectivo está en la rejilla de
sensibilidad inscrita (`null` si el parámetro no la tiene).

### 5.4.1 Resultado por candidato

```json
{
  "id": "R2|POST /orders|orders->user",
  "regla": "R2",
  "alcance": {"operacion": "POST /orders", "u": "orders", "v": "user", "punto_de_acceso": null, "direccion": null},
  "estado": "emitida",
  "terminos": [
    {"nombre": "f_rep(m=2) >= phi_rep", "valor": "1", "umbral": "1/2", "margen": "1/2", "verdad": true}
  ],
  "estadisticos": {"m_tilde": 3, "margen_m": 1, "distribucion_M_t": {"3": 150}, "wilson_f_rep": [0.975, 1.0],
                   "frontera_incierta": false,
                   "requisitos": [{"id": "pocas_trazas", "nombre": "N_o >= N_min", "valor": "150", "umbral": "30",
                                   "margen": "120", "cumple": true}]},
  "calificadores": {"variante": "composicion", "clase_temporal": "variable", "por_declaracion": true},
  "requisitos_faltantes": [],
  "guarda": null,
  "postcondicion": {"magnitud": "M_t(orders->user)", "comparador": "<=", "valor": 1, "en_toda_transaccion": true},
  "ficha": {"transformacion": "...", "compromisos": ["..."], "alcance_metrologico": "...", "evidencia": "..."}
}
```

- Los requisitos con término (`N_o ≥ N_min`, calidad, `orf`, duración del silencio, lecturas, muestra) no son
  términos del predicado (enmienda E5): se informan en `estadisticos.requisitos` y, si fallan, el estado es
  `abstenida` con el requisito en `requisitos_faltantes`.
- `estado ∈ {emitida, no_emitida, abstenida, bloqueada}` (§1.5). Valores racionales como cadenas exactas
  (`"17/33"`) y, aparte, su redondeo para mostrar.
- En `no_emitida`, al menos un término con `verdad: false` y su margen negativo: es el «por qué no».
- En `abstenida`, `requisitos_faltantes` no vacío y concreto (`"tamanos_incompletos (12 de 450)"`).
- En `bloqueada`, `guarda: {id, origen, evidencia}`.
- El informe incluye **todos** los candidatos, no solo los emitidos; la presentación agrupa R1 y R2 sobre la
  misma arista como alternativas y separa «guarda» de «requisito».

### 5.4.2 Carbono (versión 1.1.0)

El bloque `carbono` resume la energía y el carbono por unidad funcional en las ventanas de diagnóstico de la
prioridad (`04-marco-taxonomico.md` §4.3–§4.4). Se incluye solo si la observación trae registros de RAPL;
si ninguna ventana de diagnóstico tiene el dominio `package`, el bloque se omite y el informe sale 1.0.0.

| Campo | Contenido |
|---|---|
| `ventanas` | Ventanas de diagnóstico con energía y unidades funcionales; vacía si ninguna se pudo usar |
| `dominios` | Dominios de RAPL sumados, `⊆ {package, dram}`; `core` nunca se suma |
| `clase_energia` | `medida` |
| `energia_j_uf`, `potencia_w`, `productividad_uf_s` | `{mediana, min, max}` entre las ventanas de `E/U`, `E/t` y `U/t` (o `null` sin ventanas): la energía por unidad funcional se informa siempre junto a la potencia y la productividad. `E` es la diferencia de bordes de cada dominio con sus desbordes (`fin − inicio + desbordes · max_energy_range_uj`) o la diferencia que guardó la fuente si sus bordes son `diferencia` |
| `factor` | El factor de emisión declarado `{valor_g_kwh, tipo, fuente, anio, url}` (§5.3), o `null` si falta o no trae fuente y año |
| `clase_carbono` | `modelada` |
| `operacional_ug_uf` | `O/R = E · I / (3,6·10⁶ · U)` en µgCO₂e por unidad funcional, `{mediana, min, max}`; `null` sin factor (exige `factor`) |
| `incorporado_ug_uf` | `M/R`, mediana de las ventanas (§5.3, `carbono_incorporado`), o `null` si `M` no se declara |
| `sci_ug_uf` | `(O + M)/R` por ventana, `{mediana, min, max}`; sin `M`, igual a `operacional_ug_uf`; `null` sin factor |
| `sensibilidad_factor` | `[{tipo, valor_g_kwh, fuente, anio, operacional_ug_uf}]`: `O/R` con la mediana de `E/U` y cada factor de 04 §4.4 (medio, los dos márgenes combinados, margen de operación, ciclo de vida); no son parámetros del catálogo |
| `frontera` | Texto de la frontera `SCI_proc` (04 §4.4): `O` es una cota inferior y el resultado no es un puntaje SCI conforme |
| `motivos` | Lo que falta o se supuso, con el dato: `sin_dram`, `carbono_abstenido`, `energia_no_registrada (dominio, ventana)`, `sin_unidades_funcionales (ventana)`, `carbono_incorporado_no_declarado` o `carbono_incorporado_declarado (…)` con sus valores |

### 5.4.3 Sensibilidad (versión 1.2.0)

El bloque `sensibilidad` es el resultado de `plataforma sensibilidad` (`02-catalogo.md` §2.9) sobre la misma
observación y el mismo catálogo, cuando se pide con `diagnosticar --sensibilidad`; el informe por defecto no
lo lleva. Su forma: `{tipo: plataforma/sensibilidad, observacion_sha256, catalogo: {version, sha256},
evaluable, motivos, inscrito: {emitidas, candidatos}, parametros: [{id, inscrito, rejilla, valores: [{valor,
inscrito, emitidas, aparecen, desaparecen, cambios: [{id, de, a}]}]}], pares: [{parametros, celdas}],
linea_base_k: {inscrito, rejilla, por_k: [{k, inscrito, aristas}]}, advertencias}`; con `evaluable` falso
solo lleva los motivos. Validación adicional: `tipo` es `plataforma/sensibilidad`, `observacion_sha256` es
la de `entradas` y `catalogo.sha256` el del catálogo del informe. No sugiere valores (02 §2.9).

## 5.5 Códigos de salida

Contrato único de la línea de comandos (enmienda E4, `02-catalogo.md` §2.11):

| Código | Situación |
|---|---|
| 0 | Observación evaluable: el informe se emitió, haya o no recomendaciones, también con abstenciones |
| 1 | Fallo interno inesperado del programa (se imprime la traza); los guiones de verificación usan 1 solo para «hay diferencias» y 2 para sus propios errores (corrige [I-08] N22) |
| 2 | Entrada rechazada: uso inválido, archivo ausente, JSON mal formado, formato no reconocido, versión MAYOR desconocida, campo obligatorio ausente, inconsistencia de identidad, huella que no coincide u observación no evaluable (fuente truncada) |

La categoría del rechazo (`formato`, `version`, `dato`, `identidad`, `huella`, o el motivo de no
evaluabilidad) va en el mensaje de error y en la salida estructurada (`--json`: `{"error": {categoria,
archivo, campo, linea, mensaje}}`, o el informe con `evaluable: false` y sus motivos), no en el código.
`comparar` usa el mismo contrato: unas observaciones no comparables son una entrada rechazada con su
categoría, y el documento de comparación lo dice con `comparable: false` y sus motivos (§5.7). Ninguna condición de los datos produce código 0 con apariencia de abstención (P9).

## 5.6 Qué deben capturar las campañas nuevas que las trazas guardadas no traen

| Dato | Por qué | Cómo |
|---|---|---|
| Referencia al span padre y spans `server` de todos los servicios | Raíz, operación, activaciones, completitud, cobertura y exclusividad; separación red/servicio de la latencia (§6.10) | Ampliar `filas_cliente` para conservar `padre`, `referencias` y spans de todos los tipos [I-08] §7.d |
| Trazas del *front-end* de Sock Shop | Cobertura de `user`, `carts`, `orders`, `catalogue`; R5 sobre el catálogo; decisión D6 | Módulo precargado en Node que envuelve `http.request` y emite spans Zipkin [I-10] §7.2 |
| Ruta y estado en el span raíz | Operación y transacción nominal | Atributos `http.route` o `url.path` y código de estado del span servidor de entrada |
| Tamaños en gRPC | R4 en Online Boutique | `stats.Handler` en Go y ganchos en Python que escriben `rpc.request.size` y `rpc.response.size` [I-11] §3.3 |
| Clave de lectura en gRPC | R5 en Online Boutique | Huella del mensaje de petición serializado (`rpc.request.hash`) en los mismos puntos |
| Huella `hash` de la respuesta | `δ` de R5 y `φ_nc` de R3: la huella de tamaño no detecta cambios de contenido (§6.7) | `http.response.hash` / `rpc.response.hash` (xxhash64 o SHA-256 truncado del cuerpo) |
| Instancia por span | Caché por réplica (R5) | `k8s.pod.name` o `host.name` en el recurso |
| Ventana de silencio con spans por punto de acceso | R3 por punto de acceso | Conservar los spans del silencio, no solo el conteo por arista |
| Política de muestreo declarada | Admisión (§1.2.2) | Campo `trazado.muestreo` |
| `cpu.stat` con estrangulamiento | G1b | Leer `nr_periods`, `nr_throttled`, `throttled_usec` además de `usage_usec` |
| `memory.stat`, `memory.pressure`, `memory.current` | Métrica `MEM` | En los bordes de ventana, mismo cgroup [I-06] §2.2 |
| Instrucciones y ciclos por cgroup | Métrica `INS` | `perf_event_open` con `PERF_FLAG_PID_CGROUP` [I-06] §2.3 |
| Bytes de red del pod | Métrica `RED` | `/proc/<pid>/net/dev` en los bordes |
| Volumen de manifiestos y réplicas por ventana | G4 evidenciada | `kubectl get hpa,scaledobject,vpa,deploy -o json` y serie de réplicas |
| Proyecciones de R4 y declaraciones G5 y `sin_estado` | Requisitos de R4, R5 y R1 | Redactadas en el protocolo de cada campaña, antes de capturar |
| Cardinalidad de claves de la carga | Representatividad de R5 | Campo `carga.cardinalidad_claves` |
| Plantillas de ruta del sistema | Operaciones correctas (en Online Boutique la regla por defecto parte la página de producto en nueve, §6.5) | Campo `puntos_de_acceso.plantillas_ruta` |

El tamaño de las trazas crece aproximadamente al doble al conservar los spans servidor; el formato
`jsonl.gz` lo absorbe [I-06] §2.1.

## 5.7 Comparación `plataforma/comparacion` 1.1.0

Documento que emite `comparar` (enmienda E11), validado por `plataforma.modelo` y con su JSON Schema
publicado. La versión 1.1.0 añade campos opcionales a la 1.0.0 (MENOR): un documento 1.0.0 sigue siendo
válido y significa lo mismo.

| Campo | Contenido |
|---|---|
| `esquema`, `version` | `plataforma/comparacion`, `1.1.0` |
| `entradas.antes`, `entradas.despues` | `{observacion_sha256, informe_sha256, ventanas: [id], intervalos: [{id, inicio_us, fin_us}]}` |
| `entradas.catalogo`, `entradas.plataforma` | `{version, sha256}` del catálogo; `{version, commit}` |
| `entradas.registro` | Opcional: `{archivo, sha256, brazo_antes, brazo_despues, ventanas_antes, ventanas_despues}` del registro de campaña con bloques pareados; los dos brazos son distintos y ninguna ventana está en los dos |
| `entradas.parametros`, `entradas.tratadas`, `entradas.intervencion` | Parámetros efectivos (iguales a los del informe de antes); recomendaciones tratadas; multiplicidad esperada, efectos laterales, aviso no visible, declaraciones de `comparar` (§5.3), métrica principal, estimador, margen de equivalencia y tolerancia del balance |
| `comparable` | `{valor: bool, motivos: [...]}`; si es `false`, lleva motivos y no hay `postcondiciones`, `lazo`, `efecto` ni `veredictos` |
| `postcondiciones` | `[{resultado_id, regla, descripcion, cumplida: bool \| null, detalle, terminos: [{nombre, comparador ∈ {>=, <=, =}, valor, umbral, margen, cumple: bool \| null, detalle}]}]`; `cumplida` concuerda con sus términos (un falso decide; si no, un desconocido deja desconocido) y un término decidido lleva su valor |
| `lazo` | `{informe_despues_sha256, deja_de_emitirse, sigue, aparece, transiciones: [{id, antes, despues}]}`: el rediagnóstico de la observación de después |
| `guardas` | Resumen `[{id ∈ {G3, G4}, estado ∈ {activa, inactiva, no_evaluada}, evidencia}]` |
| `controles` | `[{id ∈ {G3, G4, anfitrion}, aspecto, estado, origen ∈ {evidenciada, declarada, ambas} \| null, antes, despues, bloquea ⊆ {efecto, carbono}, evidencia}]`; un control inactivo dice su origen |
| `efecto` | `{fuente ∈ {observaciones, registro, ninguna}, estimador ∈ {diferencia, razon_logaritmica, descriptivo} \| null, marcas, metrica_principal, metricas, balance, carbono, motivos}`; con `fuente: observaciones` lleva la marca `sin_replicas` |
| `efecto.metricas[]` | `{id, descripcion, clase ∈ {medida, estimada, modelada}, rol ∈ {efecto, compromiso, contexto, validez}, nivel, unidad, n, antes, despues, diferencia, relativo, ic95_relativo, p, p_holm, sentido ∈ {baja, sube, sin_cambio_detectado, descriptivo, sin_datos}, equivalencia, detalle}` |
| `efecto.balance[]` | `{nivel, tolerancia, afectados, servicios: {servicio: relativo}, afectados_relativo, terceros_relativo, namespace_relativo, clasificacion ∈ {optimizacion_neta, desplazamiento, empeoramiento_neto, sin_efecto, indeterminado}, detalle}` |
| `veredictos` | `[{resultado_id, regla, transformacion ∈ {verificada, no_verificada, no_evaluable}, efecto ∈ {corroborado, no_detectado, contrario, no_atribuible, descriptivo, sin_datos}, impedido_por, balance, explicacion}]`; `impedido_por` no vacío si y solo si el efecto es `no_atribuible`; sin bloques pareados no hay `corroborado`, `contrario` ni `no_detectado` (`04-marco-taxonomico.md` §4.5) |
| `advertencias` | Lista de cadenas legibles |

**Identidad de una ventana.** Una ventana se identifica por su observación y su intervalo, no solo por su
identificador: dos observaciones distintas pueden usar el mismo (`meseta`). Un mismo identificador en los
dos lados solo se admite si los dos lados traen sus intervalos y no se solapan; ninguna ventana de antes
puede solaparse con una de después. Un documento no comparable no valida sus ventanas, porque el rechazo
puede deberse precisamente a un solape.

### 5.7.1 Bloque de carbono del efecto (`efecto.carbono`)

Inscrito con la enmienda E23, tal como lo emite `comparacion/efecto.py`. Es `null` si no hay energía por unidad
funcional en ninguno de los dos lados; con un registro sin energía del paquete es `{estado: abstenido, motivos}`. Si
no, tiene la forma siguiente (son claves de un diccionario libre del documento 1.1.0, sin cambio de versión).

| Campo | Contenido |
|---|---|
| `estado` | `calculado` con factor de emisión; `abstenido` sin él (la energía se informa igual) |
| `factor` | El factor declarado `{valor_g_kwh, tipo, fuente, anio, url, origen, evidencia}` (§5.3), o `null` |
| `clase_carbono` | `modelada` |
| `niveles` | `{nivel: fila}`; el nivel es el del registro o `-` con una sola pareja de observaciones (filas abajo) |
| `incorporado_ug_uf` | Siempre `null` en la comparación: `M/R` va por nivel y lado en `niveles` |
| `incorporado` | Solo si los dos lados declaran el mismo `carbono_incorporado` (§5.3): esa declaración |
| `frontera` | Texto de la frontera `SCI_proc` (04 §4.4), el mismo del informe (§5.4.2) |
| `nota` | Con el factor constante, el cambio de carbono es `ΔE · I / R` y no añade evidencia sobre el diseño más allá de `ΔE` |
| `motivos` | Lo que falta o se supuso: `carbono_abstenido`, `sin_dram`, `carbono_incorporado_no_declarado`, `carbono_incorporado_no_comparable (…)` si solo un lado declara `M` o las declaraciones difieren, `carbono_incorporado_declarado (…)` con sus valores, `carbono_incorporado sin productividad en los niveles …` |

Cada fila de `niveles`:

| Campo | Contenido |
|---|---|
| `energia_j_uf_antes`, `energia_j_uf_despues`, `delta_energia_j_uf` | Energía por unidad funcional de cada lado y su diferencia (con un registro, la del estimador del efecto; con observaciones, la mediana de las ventanas) |
| `clase_energia` | `medida (RAPL …, anfitrión)`, con los dominios sumados |
| `operacional_ug_uf_antes`, `operacional_ug_uf_despues`, `delta_operacional_ug_uf` | `O/R` de cada lado y su diferencia, en µgCO₂e por unidad funcional; solo con factor |
| `sensibilidad_delta_ug_uf` | `[{tipo, valor_g_kwh, delta_operacional_ug_uf}]`: el cambio de `O/R` con cada factor de 04 §4.4; solo con factor |
| `incorporado_ug_uf_antes`, `incorporado_ug_uf_despues`, `delta_incorporado_ug_uf` | `M/R = TE · t / VU · RS / U` con `t / U = 1 / X`, la productividad de cada lado en el nivel; solo con `M` común y productividad en los dos lados. Con el mismo equipo y la misma fracción reservada, su cambio solo refleja el de la productividad |
| `sci_ug_uf_antes`, `sci_ug_uf_despues`, `delta_sci_ug_uf` | `O/R + M/R` de cada lado y su diferencia; solo con factor y con `M` |
