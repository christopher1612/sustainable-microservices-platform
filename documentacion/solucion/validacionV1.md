# V1: validación de la detección con antipatrones inyectados — resultados

Protocolo inscrito: `documentacion/solucion/protocoloV1.md` (commit `b89c834`). Verdad de referencia:
`plataforma/refactor/v1/verdad.json`. Captura del 2026-11-15 (Sock Shop 11:11–11:54 y 13:02–14:20 UTC; Online
Boutique 11:55–12:58 UTC), turbo apagado (`no_turbo` = 1), censos estructurales sin energía. Análisis con
`python3 plataforma/entorno/validacion_v1.py analizar` (§7 del protocolo).

## 1. Resumen

- **Acuerdo de estado: 76 de 76 candidatos inyectados** con el estado que la especificación define (41 de 41 en Sock Shop,
  35 de 35 en Online Boutique): 50 esperados `emitida`, 20 `no_emitida`, 4 `bloqueada` (G1b y G5 en cada sistema) y 2
  `sin_candidato` (la ruta de salud). Ningún desacuerdo.
- **Calificadores:** todos los que fija la verdad coinciden (variante, clase temporal, `f_rep`, distribución de `M_t`, β, `h_inter`,
  `W`, guarda, `n_s`).
- **Controles:** los dos sistemas reproducen su referencia candidato a candidato (65/65 y 107/107) y conservan todos los estados con
  el par ajeno (P1: 65/65 y 107/107).
- **Perturbaciones:** las siete comprobaciones coinciden con la predicción en las tres capturas (controles de los dos sistemas y
  repetición entre activaciones de Sock Shop).
- **Líneas base:** `k/n` no detecta ninguna inyección (0/50 de cobertura, 26/26 de especificidad); la regla ingenua detecta 43/50
  y acierta la especificidad en 6/26.

## 2. Celdas capturadas, no válidas y repetidas

| Sistema | Celdas | Registros | Censos válidos | Repeticiones |
|---|---|---|---|---|
| Sock Shop | 38 (+ calentamiento) | `v1.json` (19 celdas; el arnés murió en la 20.ª) y `v1-cont.json` (las 19 restantes) | 38 de 38 | `ss-relleno-0`: su primer censo se perdió (sección 6.1); el de `v1-cont.json` es su única repetición |
| Online Boutique | 33 (+ calentamiento) | `v1-ob.json` | 33 de 33 | ninguna |

Todos los censos con todos los viajes admitidos, consultas a Jaeger sin truncar, Jaeger estable durante cada censo y sin spans
descartados, lotes fallidos ni llamadas fallidas en el espécimen (`validacion_v1.validez_censo`). Las 12 ventanas de silencio o
medidas de Sock Shop quedaron marcadas inválidas por el arnés solo por la regla de drenaje, y se recolectan igual (§5); las 10 de
Online Boutique, válidas. Las celdas `ss-comp-j3` y `esp-cache-no-tolera` reutilizan, como inscribe el protocolo, la captura del
control y la de `K` = 10.

## 3. Métricas

| Ámbito | Acuerdo de estado | Motor: cobertura / especificidad | k/n | Regla ingenua |
|---|---|---|---|---|
| sock-shop | 41/41 | 27/27 / 14/14 | 0/27 / 14/14 | 23/27 / 3/14 |
| online-boutique | 35/35 | 23/23 / 12/12 | 0/23 / 12/12 | 20/23 / 3/12 |
| conjunto | 76/76 | 50/50 / 26/26 | 0/50 / 26/26 | 43/50 / 6/26 |

| Regla, fila y dosis (esperado `emitida`) | Motor | k/n | Regla ingenua |
|---|---|---|---|
| R1 fila 5 {"j": 3} | 2/2 | 0/2 | 2/2 |
| R1 fila 6 {"j": 2, "limite_cpu": "100m", "trabajo_ms": 0} | 2/2 | 0/2 | 2/2 |
| R2 fila 1 {"j": 2} | 2/2 | 0/2 | 2/2 |
| R2 fila 1 {"j": 3} | 2/2 | 0/2 | 2/2 |
| R2 fila 1 {"j": 6} | 2/2 | 0/2 | 2/2 |
| R2 fila 2 {"j": 2, "resolucion": "1 ms"} | 2/2 | 0/2 | 2/2 |
| R2 fila 2 {"j": 2, "resolucion": "1 µs"} | 2/2 | 0/2 | 2/2 |
| R2 fila 2 {"j": 6, "resolucion": "1 ms"} | 2/2 | 0/2 | 2/2 |
| R2 fila 2 {"j": 6, "resolucion": "1 µs"} | 2/2 | 0/2 | 2/2 |
| R2 fila 3 {"j": 2} | 2/2 | 0/2 | 2/2 |
| R2 fila 3 {"j": 3} | 3/3 | 0/3 | 2/3 |
| R2 fila 4 {"j": 3, "p": "1/2"} | 2/2 | 0/2 | 2/2 |
| R2 fila 4 {"j": 3, "p": "3/4"} | 2/2 | 0/2 | 2/2 |
| R2 fila 5 {"j": 3} | 2/2 | 0/2 | 2/2 |
| R3 fila 7 {"T_s": 1} | 2/2 | 0/2 | 1/2 |
| R3 fila 7 {"T_s": 20} | 2/2 | 0/2 | 1/2 |
| R3 fila 7 {"T_s": 5} | 2/2 | 0/2 | 1/2 |
| R3 fila 9 {"T_s": 1, "tasa": 2.0} | 2/2 | 0/2 | 2/2 |
| R4 fila 10 {"relleno_kib": 16} | 3/3 | 0/3 | 2/3 |
| R4 fila 10 {"relleno_kib": 4} | 3/3 | 0/3 | 2/3 |
| R4 fila 10 {"relleno_kib": 64} | 3/3 | 0/3 | 2/3 |
| R5 fila 11 {"K": 10, "tasa": 5.0, "tau_s": 45.0} | 2/2 | 0/2 | 2/2 |
| R5 fila 11 {"K": 100, "tasa": 5.0, "tau_s": 45.0} | 2/2 | 0/2 | 2/2 |

Lectura: `k/n` no detecta ninguna inyección: en las observaciones del espécimen hay una o dos aristas y ningún `k ≥ 2` es
satisfacible (P2); en los sistemas, las aristas inyectadas no concentran llamadas. La regla ingenua elige la arista más llamada haya o
no antipatrón: en el espécimen suele ser la inyectada, de ahí su cobertura alta y su especificidad baja. Sus 7 fallos de cobertura
son las inyecciones en aristas que no son las más llamadas (`orders → user` con la agregación apagada y con relleno de 4, 16 y 64 KiB,
y `v1-panel → v1-prov` con T = 1, 5 y 20 s en Online Boutique); sus 6 aciertos de especificidad, las dos rutas de salud (sin arista),
`v1-panel` con T = 60 y 120 s, `orders → user` con la agregación encendida y con relleno 0.

## 4. Resultado por fila de la tabla inscrita

| Fila | Celdas (los dos sistemas salvo indicación) | Estado observado = esperado | Cifras |
|---|---|---|---|
| 1. Bucle secuencial | j = 2, 3, 6 | R2 `emitida`, lote, secuencial | — |
| 2. Bucle en paralelo | j = 2, 6 × 1 µs, 1 ms | R2 `emitida` | 1 µs: `paralela`. 1 ms: j = 2 `paralela` con 112 y 109 activaciones paralelas de 120 (8 y 11 indeterminadas), j = 6 `paralela` (120); igual a la clase recalculada de las duraciones |
| 3. Composición | espécimen j = 2, 3; Sock Shop `orders → user` j = 1 y j = 3 | `emitida` composición; `no_emitida` con la agregación encendida | — |
| 4. Rama | p = 1/4, 1/2, 3/4 | `no_emitida`, `emitida`, `emitida` | `f_rep` = 1/4, 1/2, 3/4 exactos (frontera p = 1/2 cumplida) |
| 5. Repetición entre activaciones | j = 3 | R2 `v1-medio → v1-prov` `no_emitida` (`M_t` = 1 en 120 de 120); R2 `v1-entrada → v1-medio` `emitida`; R1 `emitida` (fusión) | — |
| 6. Proveedor exclusivo | libre / estrangulado | R1 `emitida` (fusión) / `bloqueada` (G1b) | — |
| 7. Sondeo ocioso | T = 1, 5, 20, 60, 120 s (Online Boutique: espécimen; Sock Shop: S4) | `emitida` ×3, `no_emitida` ×2 | espécimen: `n_s` = 61, 12, 3, 1, 0, los previstos por la fase |
| 8. Sondeo de salud | — | `sin_candidato` | — |
| 9. Sondeo con trabajo útil | — | `GET /estado` `emitida`; `GET /items/{id}` `no_emitida` | — |
| 10. Relleno | espécimen 0, 1, 4, 16, 64 KiB; Sock Shop 0, 4, 16, 64 KiB | `no_emitida` hasta 1 KiB, `emitida` desde 4 | β = 300, 1 337, 4 409, 16 697, 65 849 B (espécimen); 389, 4 498, 16 786, 65 938 B (`GET /customers/{id}`) |
| 11. Caché ideal | K = 10, 100, 1000 | `emitida`, `emitida`, `no_emitida` | `h_inter` = 19/20, 2/3, 0: los calculados de antemano |
| 12. Escrituras | — | `no_emitida` | `W` = 2 |
| 13. G5 `no_tolera` | — | `bloqueada` (G5) | — |
| 14. Control | — | 65/65 y 107/107 con la referencia | — |
| 15. Control metamórfico | 10 peticiones/s | P1 65/65 y 107/107 | Sock Shop: `k/n` pasa a disparar en `v1-ajeno-a → v1-ajeno-b` (k = 2) y la regla ingenua pasa de `front-end → user` a la arista ajena; Online Boutique: sin cambio en las dos líneas base |

## 5. Perturbaciones fuera de línea

| Captura | Descarte 1 / 5 / 10 % (trazas perturbadas; R2 comprobadas) | Duplicados | Permutado | Muestreo de cola | Propagación rota |
|---|---|---|---|---|---|
| Control de Sock Shop | 4 / 28 / 60 trazas; 12 de 12 en cada fracción | sin cambios | sin cambios | R1 y R2 abstenidas (`muestreo_no_admisible`) | `orders → carts`: abstenida (`propagacion_rota`), el resto sin cambio |
| Control de Online Boutique | 0 / 10 / 20 trazas; 28 de 28 | sin cambios | sin cambios | ídem | `checkoutservice → emailservice`: ídem |
| Repetición entre activaciones (Sock Shop) | coincide en las tres | sin cambios | sin cambios | ídem | `v1-medio → v1-prov`: ídem |

## 6. Desviaciones

1. **Caída por memoria del Jaeger compartido.** A las 11:55:14 UTC el pod de Jaeger (`jaeger/jaeger`, 512 Mi, sin tope de trazas,
   que no se aplicó por decisión al inscribir) fue terminado por falta de memoria (`OOMKilled`; 21 reinicios, eran 20) durante la
   consulta del censo de `ss-relleno-0`. El arnés murió con `RemoteDisconnected` sin registrar la celda. Las 19 celdas anteriores
   quedaron completas y válidas. Es el único reinicio de la captura (el criterio de aborto de §5 son dos).
2. **Plan de continuación.** `plataforma/entorno/campana/v1-cont.json`, generado con `celdas.py continuar` desde el plan inscrito: solo
   las celdas no capturadas, con las mismas banderas, censos y semillas, y los pasos de despliegue, trazado, calentamiento y retirada.
   La verdad y las celdas no cambiaron. Registro nuevo, `v1-cont.json`. `ss-relleno-0` es la repetición única de la celda perdida.
3. **Tolerancia del censo de V1 a un corte de Jaeger** (commit `8fa4e80`, antes de la continuación): un error de conexión durante un
   censo deja la celda registrada con `error` y el arnés sigue; el análisis la marca no válida. No se reintenta la consulta (las
   trazas perdidas no se recuperan) y no cambia nada de lo medido. No llegó a activarse.
4. **Correcciones del análisis posteriores a la captura** (ninguna cambia la verdad, los estados esperados ni el motor):
   - `b8e2271`: en el descarte de spans, la raíz de una traza es la del servicio de entrada. Con los datos de Online Boutique, donde
     los servidores en Node no propagan el padre y también son raíces, se tomaba a veces una de esas raíces hoja por la raíz y se
     elegían spans cuya retirada no deja la traza incompleta; la predicción esperaba `abstenida` en 4 de 28 R2 de `GET /` con un
     10 % de descarte y el motor, correctamente, no se abstenía. El fallo estaba en la selección de spans del análisis, no en la
     predicción inscrita ni en el motor: la corrección aplica la definición de traza completa de 01 §1.2.3 tal como está escrita.
     Tras corregirla, 28 de 28.
   - `8b7a978`: el análisis lee el registro inscrito y sus continuaciones y toma, de cada celda, el último censo válido (§5).
   - `b0deeb6`: cada registro se recolecta desde una copia propia (enlaces duros). La recolección busca los archivos
     de un registro también en las carpetas hermanas y, con los registros de los dos sistemas en el mismo directorio, resolvía el
     registro del generador de `esp-medio-j3-v` (y de `esp-excl-v`, `esp-excl-estrangulado-v`) de Sock Shop al de Online Boutique,
     que se llama igual: la huella no coincidía y la recolección rechazaba esas tres celdas. No cambia ningún archivo capturado. El
     comportamiento de `recoleccion.arnes.buscar_archivo` se corrigió después (§7).
   - `8daf09b` y `5fafd99`: métricas del conjunto y paquete reducido de los informes para el recálculo desde el repositorio.
5. **Desviaciones inscritas** (protocolo §9), aceptadas al inscribir: resolución gruesa por truncado; sondeo de Sock Shop con S4 y 61 s
   de silencio (con T = 60 el sondeo de S4 dio `n_s` < 2, como se esperaba); trabajo útil a 2 viajes/s; relleno de Sock Shop sin la
   dosis de 1 KiB; reutilización de capturas en las filas 3 y 13.

## 7. Adjudicación de los disparos no inyectados (2026-11-18)

Los 15 renglones de `validacionV1Adjudicacion.csv` se adjudicaron con la rúbrica de 07 §7.2 sobre el código de las versiones
desplegadas (Sock Shop: `front-end` 0.3.12 y `orders` 0.4.7; Online Boutique v0.10.7; el espécimen en
`plataforma/refactor/v1/especimen.py`). Cada renglón cita el archivo y las líneas en que está la estructura que la transformación
sustituye.

| Resultado | Renglones |
|---|---|
| **Correcto** (la estructura existe y la transformación conserva el comportamiento) | 13: las dos R2 de `POST /orders` hacia `user` en Sock Shop, las siete R2 de lectura de Online Boutique (divisas y catálogo desde `frontend`, catálogo desde `checkoutservice`) y los cuatro colaterales del espécimen (R1 `v1-entrada → v1-medio` y R2 `v1-entrada → v1-excl` en cada sistema) |
| **Indeterminado** (realizable solo cambiando la semántica) | 2: `checkoutservice → cartservice` (`GetCart` antes del cobro, `EmptyCart` después) y `checkoutservice → shippingservice` (`GetQuote` antes del cobro, `ShipOrder` después) en `POST /cart/checkout` |
| **Incorrecto** (la estructura no existe) | 0 |

- **Ningún artefacto de la carga ni de la instrumentación.** Las 15 emisiones corresponden a llamadas que el código hace.
- **Los dos indeterminados son los que el motor marca con `incluye_escritura`.** Son las composiciones de lectura y escritura
  de `checkout` que la especificación ya señalaba como caso dudoso (hallazgo H3). Agruparlas obliga a vaciar el carrito o a
  enviar antes del cobro, o a cobrar sin el costo de envío.
- **Cinco de los correctos se trataron en campañas.** S2 agregó `orders → user` y B2 las cuatro R2 sobre el catálogo; su
  equivalencia funcional, comprobada en esas campañas, confirma que la transformación conserva el comportamiento.
- **Desviación del procedimiento.** La adjudicación la hicieron los dos autores juntos y por consenso, no en dos pasadas
  independientes como preveía §7 del protocolo, de modo que no se informa acuerdo entre adjudicadores. La rúbrica se aplica
  sobre la existencia de una estructura en el código, que cualquiera puede comprobar con las líneas citadas. Los campos del
  segundo adjudicador quedan vacíos.

**Búsqueda de archivos de la recolección** (§6.4): corregida. `recoleccion.arnes.buscar_archivo` recibe la huella que guarda el
registro y, entre los candidatos del mismo nombre, devuelve el que la cumple (`test_captura.BuscarArchivoTests`). La copia de
trabajo de `aislar_registro` se conserva; con ella el resultado no cambia.

## 8. Archivos

| Archivo | Contenido |
|---|---|
| `validacionV1Resultados.json` | los análisis de los dos sistemas (comparación por candidato, métricas, controles, perturbaciones, disparos no inyectados) y el conjunto |
| `validacionV1Adjudicacion.csv` | disparos no inyectados con su adjudicación (§7) |
| `validacionV1PaqueteSockShop.json.gz`, `validacionV1PaqueteOnlineBoutique.json.gz` | informes del motor reducidos a lo que lee la comparación, por celda: `test_validacion_v1.Versionado` recalcula desde ellos y la verdad la comparación, las métricas, los disparos, los controles y el conjunto, y los compara con `validacionV1Resultados.json` |
| `validacionV1RegistroSockShop.json.gz`, `validacionV1RegistroSockShopCont.json.gz`, `validacionV1RegistroOnlineBoutique.json.gz` | los registros del arnés, con los nombres de los procesos ajenos del anfitrión anonimizados (`comm`); originales en `material-local/campanas/v1/` con SHA-256 `3d5ab8e32e39…`, `75284dc265ef…` y `0d4880dcc198…` |

Los volcados crudos de Jaeger, los manifiestos y los registros del generador (unos 13,6 MB: 2,9, 5,0 y 5,7 MB por registro) quedan en
`material-local/campanas/v1/*-viajes/` con su huella en el registro; no se versionan porque no caben en unos pocos MB. Repetir
`analizar` entero (recolección, diagnóstico y perturbaciones) exige esos volcados; el recálculo desde el repositorio parte de los
informes reducidos.
