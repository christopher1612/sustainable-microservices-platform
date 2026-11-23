# Protocolo B3: R1, variante biblioteca, en Online Boutique (divisas en proceso)

**Estado: inscrito el 2026-11-18, antes de capturar, en la cadena B-E1 → B1 → B2 → B3.** Datos incorporados:

- **Niveles de B0** (`b0Resultados.json`): capacidad de trabajo C = 30 viajes/s; L40 = 12,5 y L75 = 22,5 viajes/s.
- **Efecto de copia de B0** (A/A entre copias, `ob-b` frente a `ob-a`, CPU del espacio de nombres por viaje): +0,78 %, IC 95 % [+0,54 %; +0,99 %], 8 pares. Es lo que las cuatro rotaciones equilibran. Por §6.4, si supera la mitad del efecto del tratamiento, la estimación principal se acompaña de la del modelo.
- **Efecto mínimo detectable** con 8 unidades de H1 (B0 §6.2): 0,16 %.
- **Criterio de aborto de B0 §8: se cumple.** El semiancho del IC 95 % del A/A entre copias es 0,22 %, frente al 50 % de la reducción esperada, 14,0 % (89 → 64 llamadas por viaje). *Decidido antes de inscribir:* la reducción esperada se toma en llamadas (informe 11 §7.4). El criterio se cumpliría también con cualquier reducción del CPU de al menos 0,44 %. B3 no necesita más rotaciones ni bloques.
- **Parámetros de E0:** frecuencia de referencia 2 507 475 kHz y umbral de fallos mayores 10.
- *Decidido antes de inscribir:* tolerancia de frecuencia del 15 %, no del 10 % de la serie B (`protocoloB0.md`). Con carga baja la frecuencia media sigue a la ocupación de la CPU: en B0 queda entre un 6 % y un 9 % bajo la referencia a 20 viajes/s y un 9,9 % a 10 viajes/s; en B-E1, a 12,5 viajes/s, entre un 6 % y un 11,4 % en los dos brazos, y la regla del 10 % invalidó ventanas L40 sin anomalía del anfitrión (`protocoloBE1.md` §10). Un brazo con menos CPU por viaje bajaría más la frecuencia, de modo que con el 10 % la regla invalidaría ventanas según el tratamiento. El 15 % sigue detectando el estrangulamiento térmico y los cambios de estado del procesador.
- *Decidido antes de inscribir:* la regla de frecuencia no se aplica a las ventanas del nivel `reposo` (`"frecuencia_sin_carga": false` en `estado_esperado`), como en S4. Sin carga, la frecuencia media del anfitrión queda un 10–11 % por debajo de la referencia de E0, que se midió con carga (`s1.md` §4), y la tolerancia invalidaría el reposo por la carga que no tiene.
- **Entorno:** Sock Shop (`sock-shop` y `ss-x`) a cero y Prometheus a 0 réplicas, comprobados por el plan; kernel 7.2.11-arch1-1; imágenes cargadas en los tres nodos el 2026-11-18T00:20:47Z (`plataforma/entorno/campana/imagenes-boutique.json`): `tesis-ob-checkoutservice:0.10.7-x` `sha256:2da5ac9ead7f13a3acf325436ef8ec2b9666886223c32cbd3eb28fcc86d1af17`; `tesis-ob-frontend:0.10.7-x` `sha256:5b4c35c1c5594adf935502809100c1317b912ec303e81486603fe8265cc523c5`; `tesis-ob-productcatalogservice:0.10.7-x` `sha256:60e7692f1afef6f65d67d4c89a7b6219029ad581e6a14b1647a27b7ce885171a`; `tesis-ob-recommendationservice:0.10.7-x` `sha256:fae4d64adcf56ba5c280678ba95830e3c4668af6f34e4617debe3916712a2f51`.

Rigen E0 (`protocoloE0.md`) y B0 (`protocoloB0.md`) en todo lo que este no cambia. Lo que se aparte de él durante la captura se informa como desviación.

## 1. Pregunta, hipótesis y métricas

- **Pregunta:** ¿cuánto CPU y energía por viaje, y cuánto CPU y memoria en reposo, ahorra incorporar la conversión de divisas como biblioteca en sus dos consumidores (`frontend` y `checkoutservice`) y retirar el despliegue de `currencyservice`? Es la realización R1-biblioteca que el motor emite como alternativa a R2 sobre las aristas a `currencyservice`.
- **Hipótesis inscritas**, con el signo predicho:
  - **H1, bajo carga** (`sin_divisas` frente a `control`, niveles L40 y L75): efecto < 0 en la métrica principal;
  - **H2, en reposo** (nivel `reposo`, sin carga): CPU-segundos del espacio de nombres por segundo < 0 (ahorro estático del pod retirado);
  - **H3, memoria en reposo:** memoria residente del espacio de nombres < 0.
- **Métricas, en jerarquía** (cada una se contrasta solo si la anterior rechaza): para H1, (1) CPU-segundos del espacio de nombres por viaje completado; (2) energía del paquete por viaje (RAPL `package`); (3) CPU-segundos del par `frontend` + `checkoutservice` + `currencyservice` por viaje, con `currencyservice` = 0 en el brazo tratado (inscrito antes de capturar, informe 11 §5.5). Para H2, CPU del espacio de nombres por segundo y energía del paquete por segundo (RAPL no resuelve bien efectos de milivatios en reposo: se informa con su intervalo, y el CPU se acompaña de la energía modelada con la calibración P = P0 + α·núcleos). Instrucciones por viaje junto a cada métrica de carga. Las llamadas eliminadas no se convierten en julios.
- **Predicciones estructurales** (informe 11 §3.2 y §5.1; comprobadas en la sección 10): 89 → 64 llamadas por viaje y 14 → 12 aristas; desaparecen `frontend → currencyservice` (22 por viaje) y `checkoutservice → currencyservice` (3); el resto, igual.

## 2. Brazos, copias y rotaciones

R1 retira un despliegue: el ahorro estático no se puede conmutar por bandera. Se usan dos copias con las mismas imágenes, `ob-a` (NodePort 30111) y `ob-b` (30112), y cuatro rotaciones que alternan qué copia lleva el tratamiento: (control, tratado) = (ob-a, ob-b), (ob-b, ob-a), (ob-a, ob-b), (ob-b, ob-a). Con un único intercambio, copia y deriva temporal quedarían confundidas (`04-evaluacion-experimental.md` §4.2).

| Brazo | Overlay | `currencyservice` | `divisas_en_proceso` | Llamadas por viaje | Aristas |
|---|---|---|---|---|---|
| `control_a`, `control_b` | `ob-a`, `ob-b` | desplegado | apagada | 89 | 14 |
| `tratado_a`, `tratado_b` | `ob-a-sin-divisas`, `ob-b-sin-divisas` | retirado | encendida y fija | 64 | 12 |

- **Qué hace el tratamiento:** `frontend` y `checkoutservice` llaman a `divisas.Convertir` y `divisas.Codigos` (`plataforma/refactor/boutique/fuentes/divisas/`) en lugar de `Convert` y `GetSupportedCurrencies`: la conversión de `server.js` portada a Go con la misma tabla (el `currency_conversion.json` de upstream se copia en el paquete al construir y se incrusta) y la misma aritmética de dobles de Node, incluidos `Math.round` (empates hacia +∞), el `%` de JavaScript y la conversión de protobufjs a `int64` e `int32`. Las mismas imágenes en los dos brazos; el tratado arranca con `TESIS_DIVISAS_EN_PROCESO=1` y `TESIS_DIVISAS_FIJAS=1` (la bandera no se puede apagar en ese brazo) y sin el Deployment, el Service ni la ServiceAccount de `currencyservice`.
- **Cambio de rotación** (paso `rotN-aplicar` del arnés, con `podar` y `replicas`): aplicar el overlay de control en una copia y el tratado en la otra; la poda retira de la tratada el Deployment, el Service y la ServiceAccount de `currencyservice` (lo que el overlay deja de declarar, solo en el espacio de nombres de esa copia y solo objetos creados con `kubectl apply`); esperar a los despliegues y calentar 900 s a 10 viajes por segundo repartidos entre los dos brazos de la rotación. Al volver una copia de tratada a control, `apply` recrea `currencyservice` y reinicia `frontend` y `checkoutservice` (cambia su entorno): el calentamiento cubre los dos. Las banderas y la ausencia del servicio se comprueban en cada ventana (siguiente punto), no en un paso aparte.
- **Por ventana:** contadores de llamadas cliente de `frontend` y `checkoutservice` (`GET /admin/llamadas`) por viaje: 22 y 3 llamadas a `currencyservice` en el control, 0 en el tratado, y el resto de aristas igual (tolerancia ±0,25); el estado de las banderas de cada pod; los pedidos por el contador de `SendOrderConfirmation` (`protocoloB0.md` §5); los brazos tratados declaran `"ausentes": ["currencyservice"]` y el arnés invalida la ventana si al abrirla corre algún pod o Deployment de `currencyservice` en su copia (regla «ausencia»); el volcado de manifiestos al abrir y al cerrar lo deja registrado.
- **Censo final** con trazado del brazo tratado (pasos `retirar-ab`, `trazas-fin` y `censo-fin`: `ob-a` y `ob-b` a cero y `ob-x-sin-divisas-trazas` con poda en `ob-x`, brazo `censo_tratado`): 64 llamadas por viaje en 12 aristas por las trazas y 59 por los contadores, ningún span de `currencyservice` y ningún pod suyo (variante `sin_divisas` de `censo_boutique.py`).

## 3. Declaraciones que pide la especificación (R1, `02-catalogo.md` §2.1)

- **Variante:** biblioteca completa. `Cons(currencyservice) = {frontend, checkoutservice}`; los dos incorporan la biblioteca, así que el despliegue se retira. No es fusión: hay dos consumidores (`ex < 1`).
- **Declaración `sin_estado` de `currencyservice`** (`plataforma/entorno/campana/b-declaraciones.json`): verdadera. Lo que la sostiene: `server.js` (v0.10.7) atiende `getSupportedCurrencies` y `convert` leyendo `data/currency_conversion.json` con `require()` (fichero de la imagen, en caché, nunca escrito) y devuelve una función pura de la petición; no hay variables de módulo mutables usadas entre llamadas ni acceso a almacén, red o disco salvo el exportador de trazas y el perfilador (desactivado). El único efecto por llamada es una línea de registro, que se pierde al consolidar (compromiso de observabilidad, no estado). En la telemetría, `currencyservice` no emite ningún span cliente: no se observa almacén (`Alm(v) = ∅`), y la declaración no queda refutada. La refutarían una tabla que cambiara en ejecución (descarga periódica, recarga por señal; no existe en v0.10.7), spans cliente de `currencyservice` hacia un almacén u otro servicio, o respuestas distintas a la misma petición (`rpc.request.hash` igual y `rpc.response.hash` distinto).
- **Equivalencia numérica (oráculo):** el servicio real (imagen publicada de v0.10.7, Node) y la biblioteca dan resultados idénticos campo a campo en las 190 740 conversiones de la malla (34 × 34 códigos, los 33 de la tabla más uno desconocido, por 165 importes: los precios del catálogo, el envío, bordes y 150 importes aleatorios con semilla 20261114) y la misma lista de `GetSupportedCurrencies` (`plataforma/refactor/boutique/oraculo/resultado.json`). Las 17 340 respuestas de los importes fijos se guardan en el paquete y se vuelven a comprobar en cada construcción de las imágenes.
- **G1b (saturación):** sin límites de CPU, `θ` no está definido: «no aplicable (sin límite)». **G4:** sin políticas operacionales (réplicas fijas, ningún HPA); se evidencia con los volcados de manifiestos de cada ventana.
- **Postcondición:** `c(u → currencyservice) = 0` en todas las ventanas del brazo tratado; `currencyservice` no emite spans ni figura en el volcado de manifiestos; para toda arista ajena, `R_t` por transacción igual al del control (sección 10); el conjunto de operaciones y la unidad funcional no cambian.
- **Compromisos declarados:** pérdida del despliegue y del escalado independientes, del aislamiento de fallos y de la heterogeneidad tecnológica; la tabla de tipos duplicada en dos binarios, con riesgo de deriva; las líneas de registro por conversión desaparecen.

## 4. Diseño en bloques

- **Niveles:** `reposo` (sin carga), L40 = 12,5 y L75 = 22,5 viajes por segundo (rodilla de B0).
- **Por rotación:** un bloque ABBA/BAAB de reposo (4 ventanas) y un bloque ABBA/BAAB por nivel de carga (8 ventanas). Semillas 20261211–20261214 (reposo) y 20261221–20261224 (carga).
- **Total:** 4 bloques ABBA por nivel de carga (8 pares) y 4 de reposo (8 pares), equilibrados entre copias (cada copia lleva el tratamiento en dos rotaciones).
- **Sock Shop escalado a cero** (`sock-shop` y `ss-x`) y `ob-x` a cero durante la campaña: lo hace el operador; el plan solo lo comprueba (paso `sock-shop-a-cero`). `ob-x` está en las copias del plan solo para el censo final. Con las dos copias y la pila de monitoreo cabe en memoria (una copia de Online Boutique ocupa unos 0,45 GiB en uso real bajo carga, sección 10).
- **Parada inscrita:** todos los bloques del plan; un bloque con alguna ventana inválida se repite una vez al final de su rotación. **Tope:** 10 h.
- **Duración estimada:** 48 ventanas × 4,43 min ≈ 3,5 h, más cuatro rotaciones con despliegue, poda y 900 s de calentamiento (1,4 h), el censo final (0,2 h), calibración y retiradas (0,2 h): **≈ 5,3 h**. Plan exacto: `plataforma/entorno/campana/b3.json`.
- **Decisión previa a la captura (2026-11-17): de 80 a 48 ventanas.** Por plazo, los autores reducen a 2/3 las campañas aún no inscritas; B3 está en borrador y no tiene ninguna ventana capturada, así que la decisión no depende de sus datos. Cómo se reduce sin romper el equilibrio:
  - Se mantienen las cuatro rotaciones: con menos, copia y tratamiento quedarían desequilibrados, porque cada copia debe llevar el tratamiento en dos rotaciones, o copia y deriva temporal quedarían confundidas. Las rotaciones cuestan 1,4 h fijas.
  - Se mantiene el bloque de reposo de cada rotación. H2 y H3 ya están al límite de unidades (abajo).
  - La carga pasa de dos bloques a uno por nivel y rotación: 4 bloques por nivel, 8 unidades bloque × nivel para H1 (antes 16), con la misma estructura en las cuatro rotaciones.
  - Quedan 48 ventanas en lugar de las ~56 que daría reducir exactamente a 2/3. Las 56 no caben en un diseño equilibrado: harían falta 5 bloques de carga por nivel repartidos entre cuatro rotaciones. En horas, 5,3 frente a 7,8, es decir, el 68 %.
  - **Potencia de H1:** en Sock Shop la precisión de este tipo de diseño sobra frente a efectos de pocos por ciento (en S2, con 22 unidades, el IC 95 % de H1 tiene un semiancho de unos 0,15 puntos frente a un efecto de −4,2 %, `s2Resultados.json`). Con 8 unidades el semiancho crece en torno a √(16/8) ≈ 1,4 veces respecto al borrador. El p mínimo exacto, 1/256 ≈ 0,004, queda por debajo del nivel más exigente de Holm entre tres hipótesis (≈ 0,017). El criterio de B0 sobre el efecto de copia sigue decidiendo antes de inscribir.
  - **Unidad de H2 y H3 (corrección previa a la captura).** Con la unidad bloque × nivel, el reposo tiene 4 unidades, y la prueba exacta por cambio de signo no puede bajar de 1/16 = 0,0625: H2 y H3 no podrían rechazar con α = 0,05 ni con el diseño del borrador. Para H2 y H3 la unidad pasa a ser el par ABBA de reposo (8 pares, dos por rotación, p mínimo 1/256), con la estratificación por rotación de §6.3. Cada par compara las dos copias en ventanas contiguas; las dos mitades de un mismo bloque (AB y BA) llevan la deriva lineal con signos opuestos, de modo que ese sesgo se compensa en el conjunto, aunque no en cada par.

## 5. Reglas de validez

Las de B0 (§5), incluida la de copia en espera de E0 (la copia que no se mide no debe consumir más de lo inscrito durante la ventana de la otra), más **ausencia**: al abrir una ventana del brazo tratado corre en su copia algún pod o Deployment de `currencyservice` (lo declara el brazo con `ausentes`; el volcado de manifiestos de apertura y cierre lo deja registrado). Una unidad bloque × nivel entra en el análisis solo si sus cuatro ventanas son válidas.

## 6. Análisis (inscrito)

1. **Contraste por par ABBA:** log(y_tratado / y_control) en cada mitad del bloque; unidad de análisis: el bloque × nivel (media de sus dos pares) para H1, y el par de reposo para H2 y H3 (sección 4, decisión previa a la captura).
2. **Estimación:** Hodges–Lehmann con intervalo al 95 %; porcentaje (e^x − 1).
3. **Prueba:** aleatorización por cambio de signo estratificada por nivel y por rotación, unilateral en la dirección predicha.
4. **Efecto de copia:** el modelo log(y) ~ tratamiento + copia + rotación + posición, con todas las ventanas válidas, estima el efecto de copia; se informa junto al A/A entre copias de B0. Si el efecto de copia supera la mitad del efecto del tratamiento, la estimación principal se acompaña de la del modelo.
5. **Multiplicidad:** Holm entre H1–H3 con α = 0,05 sobre la métrica principal; dentro de cada hipótesis, la jerarquía de la sección 1. H1 entra en la familia entre reglas y sistemas de `04-evaluacion-experimental.md` §4.6.
6. **Controles negativos (TOST al 90 %, margen ±2 %):** CPU por viaje de `productcatalogservice`, `cartservice`, `adservice` y `shippingservice`.
7. **No inferioridad:** latencia p95 del viaje, margen +5 %; equivalencia de la tasa lograda, margen ±2 %.
8. **Descriptivo:** CPU por viaje de `frontend` y `checkoutservice` (sube: ahora convierten ellos), balance frente al CPU de `currencyservice` que desaparece, memoria por pod, efecto por nivel y por rotación; comparación con la parte dinámica medida en B2 (brazo `divisas`).
9. **R1 frente a R2:** la comparación de B3 con B2 es descriptiva (otro diseño, otras aristas: R2 actúa sobre el catálogo y R1 sobre las divisas). La matriz completa arista × regla quedaba para B6, fuera del alcance desde el 2026-11-17 (trabajo futuro).

## 7. Criterios de lectura

- H1 y H2 rechazan: R1 ahorra en carga y en reposo. Se informa la fracción del ahorro en carga que no explica el brazo `divisas` de B2 (que no retira el pod).
- H1 rechaza y H2 no: el ahorro es dinámico; el pod retirado no cuesta en reposo lo que el diseño puede resolver.
- La comparación con Xiao et al. (T2, empaquetar en un contenedor, −3,3 % y −4,0 % de potencia) es solo de signo y orden de magnitud: ellos no consolidan código, miden potencia del nodo y no usan unidad funcional (informe 11 §4).

## 8. Criterios de aborto

- Antes de capturar: el criterio de B0 para B3; Sock Shop no está a cero; el censo o la equivalencia funcional del brazo tratado fallan tras dos correcciones (se abandona el tratamiento).
- Durante la captura: los de `campana.motivo_aborto`; una rotación cuyo cambio de overlay no deja la copia tratada sin `currencyservice`; `nr_throttled` > 0 persistente; memoria fuera de la regla en más del 20 % de las ventanas; el tope de horas.

## 9. Límites y pendientes

- **Arnés:** ejecuta el plan con el perfil de Online Boutique (`protocoloB0.md` §9); los cambios de rotación usan el paso `aplicar` con poda. El plan usa cuatro brazos con nombre de copia (`control_a`, `tratado_b`, …) y el análisis los agrupa por la clave `tratamiento`, que `campana.py` conserva en el plan sin interpretarla.
- **Lazo cerrado de R1 con datos reales** (2026-11-15, censos de 40 viajes en `ob-x`, `documentacion/mejora/entorno/online-boutique.md`): con el archivo de declaraciones versionado, R1 sobre `frontend → currencyservice` queda abstenida antes de tratar por `evidencia_operacional` (G4), y `comparar` no puede comprobar su postcondición («tratamiento fuera del motor»); al rediagnosticar el brazo `divisas` dejan de emitirse las tres R2 sobre esa arista. Con la declaración operacional que propone `b-declaraciones.json` (no fusionada) y una ventana medida junto al censo, R1 se emite (variante biblioteca). Fusionar esa declaración es condición para que B3 tenga su postcondición verificable.
- Las variables `CURRENCY_SERVICE_ADDR` siguen definidas en el brazo tratado: el cliente gRPC es perezoso y no conecta mientras no se use; se declara.
- El reparto de pods entre nodos lo decide el planificador; se registra en cada ventana. Si B0 muestra un efecto de copia grande, se fija con `nodeSelector` antes de inscribir.

## 10. Prueba previa (2026-11-15, no confirmatoria)

En `ob-x` con trazado (`plataforma/refactor/boutique/evidencia/sin_divisas.json`), aplicando `ob-x-sin-divisas-trazas` y borrando `currencyservice`: 20 viajes admitidos; 64 llamadas por viaje en 12 aristas por las trazas y 59 por los contadores; ninguna arista a `currencyservice`; mismas páginas, importes y total de pedido que el control en los 20 viajes; `POST /admin/brazo` con `divisas_en_proceso: false` rechazado con 400 en ese brazo. Uso real de memoria de la copia completa bajo carga, unos 0,45 GiB (`kubectl top`, suma de pods). Oráculo de divisas: 190 740 de 190 740 conversiones idénticas.

## 11. Enmienda 1 (2026-11-18, tras el primer arranque; antes de ver ningún contraste)

El primer arranque (10:12–11:14, hora local) se detuvo a mano tras la primera rotación de reposo. Las 8 ventanas de reposo salieron inválidas por dos reglas que no tienen sentido sin carga; las 2 de carga medidas fueron válidas.

- **Manipulación por contadores.** Los esperados se declaraban por viaje sin restringirlos por nivel. Sin carga no hay viajes, el denominador es cero y el arnés marca «sin denominador». Ahora los esperados declaran `"niveles": ["L40", "L75"]`. En reposo la manipulación la comprueba la regla de ausencia (§5), que no cambia.
- **Copia en espera.** Sin carga, las dos copias están en reposo y la proporción entre ellas ronda el 100 % (90–107 % en el primer arranque). La regla relativa (5 %) no dice nada en ese caso. En las ventanas sin carga rige ahora un tope absoluto: la copia en espera no pasa de 0,1 núcleos de media durante la ventana (`"espera_sin_carga_nucleos": 0.1` en `estado_esperado`). Es el mismo umbral con el que se declara drenada una copia (`drenaje_nucleos`). Con carga, la regla relativa no cambia.

No cambia nada más del plan: brazos, rotaciones, semillas, niveles, análisis ni criterios. B3 se captura entera desde el principio con el plan enmendado. El registro del primer arranque se conserva sin versionar (`material-local/campanas/b3-arranque1/`), y ninguna de sus ventanas entra en el análisis. En ese arranque solo se vieron el CPU por ventana y la validez, ningún contraste entre brazos.
