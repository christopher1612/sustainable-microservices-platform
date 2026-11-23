# Protocolo S1: diagnóstico de Sock Shop con el front-end trazado

**Estado: inscrito el 2026-11-16, antes de capturar.** Decisiones al inscribir: de E0 toma la frecuencia de referencia (2 507 475 kHz) y las reglas de reposo y de drenaje (`reglas_e0` en `s1.json`), que rigen las ventanas de silencio, y de E1 la regla «pasos sin respuesta»; no depende de los niveles de carga. Imágenes cargadas en los nodos el 2026-11-16: `tesis-orders-obs:0.4.7` `sha256:d13dc854016811d26bc7aa5d59573cf16e7db3728b8cd4935e42453361d768e5` (con la capa de observación: tamaños, huella, `Content-Encoding` e instancia), `tesis-user-ref:0.4.7` `sha256:fbf8884112500f76327353855dcc3995db7298f20f384c442f6deed6405ff220` y `weaveworksdemos/front-end:0.3.12` `sha256:b54402ef78a55ccb3dfbb719669c6740f682621f04cee62ae1f6359fb3b13ee4` (el resto, las imágenes de `ss-x`). Jaeger corre con `--memory.max-traces=10000`: cada censo trae unas 1 500 trazas y la consulta se limita a 5 000, y el censo registra si Jaeger se reinició durante él (`jaeger_estable`); un censo con Jaeger reiniciado no es válido. La captura del plan cubre los pasos 1, 2, 3, 4 y 6 de la sección 4; el paso 5 (sobrecosto del trazado, descriptivo) no tiene plan en el arnés y queda fuera de esta inscripción: su prueba previa está en la sección 7. Prometheus sigue a 0 réplicas (estado de captura tras E1); S1 no lo usa. Lo que se aparte de él durante la captura se informa como desviación. S1 no mide energía: es un censo estructural con el trazado encendido. Hereda de E1 la regla de validez «pasos sin respuesta» (`protocoloE1.md` §5; `"regla_pasos_sin_respuesta": true` en el plan) y la preparación del Redis de sesiones antes de cualquier comprobación fuera del arnés.

## 1. Preguntas

1. **Grafo completo:** con el front-end trazado, ¿qué aristas tiene el viaje inscrito, con cuántas llamadas y cuántos bytes por viaje, y salen todas de una sola fuente (Jaeger)?
2. **Peticiones a `user` por pedido:** ¿son 7 en la referencia, como predice la lectura del código del front-end 0.3.12 (`documentacion/mejora/investigacion/10-sock-shop-campanas.md` §3.2), y no 5 como dicen `campana3.md` y `protocoloCampana3.md` §1?
3. **Diagnóstico:** ¿qué emite el motor sobre el grafo completo con la regla `k/n` y con los predicados por operación?
4. **Sobrecosto del trazado del front-end** (descriptivo): ¿cuánto CPU por pedido añade el módulo precargado?

## 2. Predicciones inscritas

- **Aristas por viaje** (lectura del código, informe 10 §7.2): front-end→user 4, front-end→carts 3, front-end→catalogue 2, front-end→orders 1, orders→user 3, orders→carts 1, orders→payment 1, orders→shipping 1. n = 8 aristas y 16 llamadas por viaje. `session-db` y las bases de datos quedan fuera por el sufijo `-db`; RabbitMQ y `queue-master` por la lista de exclusión de `dependencias/aristas.py`.
- **Peticiones a `user` por pedido:** 7 (4 del front-end y 3 de `orders`).
- **Con k = 2 (umbral 2/8):** R1/R2 dispararía solo sobre front-end→user; `orders→user` dejaría de disparar. Es una predicción sobre la regla `k/n`; la de los predicados por operación se informa sin predicción previa.

## 3. Entorno y tratamiento

- **Copia:** `ss-x` (`plataforma/entorno/campana/ss-x/`), con las imágenes de referencia de la campaña 3, salvo `orders`, que corre `tesis-orders-obs:0.4.7` (upstream 0.4.7 con la capa de observación de `plataforma/refactor/observacion/`) para tener bytes también en las aristas que salen de `orders`. En sus spans cliente esa capa escribe `http.request.size` y `http.response.size` (cuerpo tal como se envía y se recibe; `SimpleClientHttpRequestFactory` no descomprime), `http.response.hash` (SHA-256 del cuerpo), `http.response.content_encoding` y `k8s.pod.name`; en sus spans servidor, `k8s.pod.name`.
- **Trazado encendido en toda la copia** con `plataforma/entorno/frontend_trazas/conmutar.py encender --ns ss-x --todo`:
  - front-end: módulo `trazas.js` precargado con `node -r` desde el ConfigMap `front-end-trazas`, sin cambiar la imagen (`weaveworksdemos/front-end:0.3.12`, Node 4.8). Emite un span SERVER por petición entrante, con identificador de traza, referencia al padre si llega con cabeceras B3 y operación de entrada «MÉTODO /ruta» normalizada, y un span CLIENT hijo por cada llamada saliente, con propagación B3 hacia los servicios aguas abajo, `http.url`, estado y bytes. Todos los spans llevan `k8s.pod.name` (instancia) y `trazado.resolucion_us` = 1; el tamaño de la respuesta se cuenta de lo escrito o leído (no de `Content-Length`), con `http.response.hash` (SHA-256 incremental del cuerpo), `http.response.content_encoding` y, si la respuesta declara un `Content-Type` JSON, `http.response.hash.canonico` (claves ordenadas y listas de valores simples ordenadas, porque `catalogue` devuelve las etiquetas en orden variable);
  - servicios Java con `-Dspring.zipkin.enabled=true`; `payment`, `user` y `catalogue` con `ZIPKIN`.
- **Colector:** el Jaeger existente (`jaeger/jaeger`, `all-in-one:1.22.0` en memoria, límite de 512 Mi), puerto Zipkin 9411.
- **Al terminar:** `conmutar.py apagar --ns ss-x --todo --overlay plataforma/entorno/campana/ss-x`, que debe dejar la copia idéntica a su overlay (`kubectl diff -k` vacío), y `orders` vuelve a `tesis-orders-ref`.
- **Anfitrión:** precondiciones con el perfil `humo` (S1 no mide energía ni CPU confirmatorio); reparto de CPU de E0.

## 4. Procedimiento

1. Encender el trazado; calentar 900 s a 5 viajes/s (las JVM se reinician al cambiar `JAVA_OPTS`).
2. **Censos:** tres censos de 150 viajes cada uno con el generador abierto a 1, 5 y 10 viajes/s (llegadas uniformes, semilla **20261117**), con `frontend_trazas/censo.py`. Tras cada censo, una **ventana de silencio con el trazado encendido** (nivel sin carga `S0`: 30 s de reposo, que hacen de drenaje, y 60 s medidos con todos los bordes de una ventana), registrada como paso `<censo>-silencio`; la consulta a Jaeger se hace después y cubre la carga y el silencio, para que R3 tenga meseta y silencio de la misma fuente.
3. **Por censo se guardan:** la respuesta cruda de `/api/traces` (consulta por `front-end`, límite 5000) comprimida sin fecha junto al registro (`<censo>-jaeger.json.gz`), con la consulta, el límite, el intervalo `[inicio_us, fin_us)`, el intervalo de la carga, el identificador de la ventana de silencio, el archivo y su SHA-256 en el paso del registro; su copia para la tesis va a `documentacion/solucion/s1Spans.jsonl.gz`; las aristas (`dependencias.aristas.edges_from_jaeger`); los enlaces (spans CLIENT del front-end con padre en su span de entrada y con un hijo emitido por el destino); las operaciones de entrada; y las peticiones a `user` contadas de tres maneras independientes: spans CLIENT hacia `user`, spans SERVER de `user` y la diferencia de `request_duration_seconds_count` de su `/metrics` sin la ruta `health`.
4. **Motor:** el grafo de cada censo se pasa al motor de la plataforma con la regla `k/n` (k = 2, la de la tesis) y con los predicados por operación, si la agrupación por operación (F3) está disponible al capturar; si no, se guardan las trazas y el diagnóstico por operación se hace sin clúster después, declarándolo.
5. **Sobrecosto (descriptivo):** dos bloques ABBA a 10 viajes/s en los que A tiene el trazado del front-end apagado y B encendido, con el resto de la copia sin trazado; ventanas de 60 s medidos tras 60 s de rampa (el cambio reinicia el pod del front-end). Se informa el CPU del front-end y del espacio de nombres por pedido.
6. Apagar el trazado y comprobar el overlay.

**Duración estimada:** 1–2 h. Plan: `plataforma/entorno/campana/s1.json` (pasos 1, 2 y 6); el paso 5 con `frontend_trazas/conmutar.py` entre ventanas. `conmutar.py` y el paso `aplicar` esperan, además del despliegue, a que los servicios Java respondan 200 en `/health` (no tienen sonda de disponibilidad y tardan minutos en escuchar; sin esa espera un censo encontró `shipping` rechazando conexiones y ningún pedido admitido).

**Recolección y diagnóstico de cada censo:** `python3 -m plataforma recolectar arnes --registro s1.json --censo censo-1 --trazas <censo-1>-jaeger.json.gz --limite 5000 --paso censo-1-silencio --manifiestos censo-1-silencio:<volcado> --precondiciones <precondiciones> --declaraciones plataforma/entorno/campana/declaraciones/sock-shop.json --salida OBS` y `python3 -m plataforma diagnosticar OBS/observacion.json`; la demostración y sus cifras están en `documentacion/mejora/entorno/captura.md`.

## 5. Criterios de validez del censo

- 150 viajes admitidos de 150 en cada censo.
- Respuesta de Jaeger no truncada.
- Al menos el 99 % de los spans CLIENT del front-end con padre en su span de entrada y con hijo del destino. Si no, el grafo se informa con esa cobertura y la arista afectada se marca.
- Las tres cuentas de peticiones a `user` coinciden. Si discrepan, se informan las tres y se investiga antes de corregir el texto de la campaña 3.

## 6. Lectura

- Si las tres cuentas dan 7 peticiones a `user` por pedido, `campana3.md` y `protocoloCampana3.md` §1 se corrigen de «5 → 3 (−40 %)» a «7 → 5 (−29 %)» con una nota de corrección fechada que cite S1; la conclusión de la campaña 3 no cambia.
- El grafo de n = 8 y lo que el motor emite sobre él se informan como sensibilidad de la salida del motor a la cobertura de la observación, junto al grafo de n = 4 de la tesis.
- Los bytes de front-end→catalogue (la lista completa del catálogo) se informan, pero una recomendación de R4 sobre esa arista se lee con cuidado: el consumidor final es el navegador.

## 7. Prueba de humo previa (2026-11-14, no confirmatoria)

En la prueba del entorno, con `ss-x` y las imágenes de referencia, un censo de 150 viajes a 3 viajes/s dio: front-end→user 4,0, front-end→carts 3,0, front-end→catalogue 2,007 (una lectura extra del catálogo al arrancar el generador), front-end→orders 1,0, orders→user 3,0 y una llamada por pedido a carts, payment y shipping desde `orders`; 1 501 de 1 501 spans CLIENT del front-end enlazados con su span de entrada y con el span del destino; y 7,0 peticiones a `user` por pedido por las tres vías (1 050 por 150 pedidos). En la misma prueba, dos parejas de ventanas de 60 s a 10 viajes/s con el trazado del front-end encendido y apagado (resto de la copia sin trazado) dieron un sobrecosto del módulo de +2,2 y +1,0 ms de CPU del front-end por pedido (+9 % y +4 %), +2,7 y +1,7 ms en el espacio de nombres (+4 % y +3 %) y unos 2 ms más de latencia mediana del viaje; con todo el trazado encendido el espacio de nombres subió de 72,9 a 95,0 ms por pedido. Esos datos no entran en S1.

## 8. Captura complementaria del paso 5: sobrecosto del trazado (inscrita el 2026-11-16, antes de capturar)

La captura de S1 cubrió los pasos 1, 2, 3, 4 y 6, y el paso 5 quedó fuera de su inscripción porque no tenía plan en el arnés. Se inscribe aquí como captura complementaria, con su propio plan y registro, antes de capturarla. Es descriptiva: no tiene hipótesis ni entra en la familia de contrastes.

- **Pregunta:** ¿cuánto CPU por pedido añade el trazado del *front-end* (`trazas.js` precargado), en el *front-end* y en el espacio de nombres, con el resto de la copia sin trazado?
- **Copia y brazos:** `ss-x` con las imágenes de referencia. Los brazos `sin_trazas` (A) y `con_trazas` (B) difieren solo en el trazado del *front-end*, que se conmuta entre ventanas con un paso `trazado` del plan (`frontend_trazas/conmutar.py`, solo el *front-end*). Cada cambio reinicia su pod; al apagar, se comprueba que la copia vuelve a su overlay (`kubectl diff -k` vacío).
- **Diseño:** dos bloques a 10 viajes por segundo, el primero ABBA y el segundo BAAB, en ese orden fijado de antemano. Ventanas de 30 s de reposo, 60 s de rampa (absorben el reinicio del front-end) y 60 s medidos. Antes de empezar, 300 s de calentamiento a 10 viajes por segundo. Plan: `plataforma/entorno/campana/s1-sobrecosto.json` (registro `material-local/campanas/s1/s1-sobrecosto.json`).
- **Reglas:** las de E0 y E1 (reglas de reposo y drenaje de E0, regla de emisión del generador, pasos sin respuesta), con el perfil de precondiciones `humo` de S1. No se aplica la regla de frecuencia: a 10 viajes por segundo la frecuencia media queda por debajo de la referencia de E0, medida a carga mayor, y la medida es descriptiva. Tampoco se exigen el turbo ni el EPP por ventana, aunque se registran. No hay repeticiones: una ventana inválida se informa.
- **Análisis (descriptivo):** por bloque, la diferencia B − A y la razón B/A − 1 de la media de las dos ventanas de cada brazo, para el CPU del *front-end* por pedido, el del espacio de nombres por pedido y la latencia mediana del viaje. Se informan los dos bloques y su media, junto a la prueba previa de la sección 7 (+1,0 y +2,2 ms en el *front-end*). Lo calcula un guion `plataforma/entorno/analisis_s1_sobrecosto.py`, que se escribirá antes de analizar.
- **Duración:** unos 45 min: ocho ventanas de unos 3,5 min, seis conmutaciones de unos 2 min y el calentamiento.

