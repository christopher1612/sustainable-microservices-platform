# Protocolo B0: piloto de Online Boutique sin tratamiento

**Estado: inscrito el 2026-11-17, antes de capturar.** Imágenes cargadas en los tres nodos el 2026-11-18T00:20:47Z (`material-local/campanas/preparar-b0.sh`; registro `plataforma/entorno/campana/imagenes-boutique.json`, con el índice y la configuración de cada una en cada nodo). Cada una es la última construcción registrada en `plataforma/refactor/boutique/imagenes.jsonl`. Las que usa B0: `tesis-ob-checkoutservice:0.10.7-x` `sha256:2da5ac9ead7f13a3acf325436ef8ec2b9666886223c32cbd3eb28fcc86d1af17`; `tesis-ob-frontend:0.10.7-x` `sha256:5b4c35c1c5594adf935502809100c1317b912ec303e81486603fe8265cc523c5`; `tesis-ob-productcatalogservice:0.10.7-x` `sha256:60e7692f1afef6f65d67d4c89a7b6219029ad581e6a14b1647a27b7ce885171a`; `tesis-ob-recommendationservice:0.10.7-x` `sha256:fae4d64adcf56ba5c280678ba95830e3c4668af6f34e4617debe3916712a2f51`. Las de referencia, para B-E1: `tesis-ob-checkoutservice:0.10.7-ref` `sha256:a5f2df98677084a283be1930843f299a64f84587d878fe4ed6c00ce6a3bc867a`; `tesis-ob-frontend:0.10.7-ref` `sha256:057830bf956804a6aed6aa0e031f93ba1c25474092513c92feed8387b1650fc6`; `tesis-ob-productcatalogservice:0.10.7-ref` `sha256:19a8fa4863f474f61a90d82dafa14f453730f1394bbf4cd91427a35236248cea`; `tesis-ob-recommendationservice:0.10.7-ref` `sha256:56bce2fc2a6724f10db7348d4b97ce6fc80d54b8cb4b84da08441a28dccaa763`. Las de `frontend`, `checkoutservice` y `recommendationservice` son construcciones posteriores a las de la prueba previa (sección 10), del mismo commit de upstream y con los mismos parches de las banderas que B0 deja apagadas. Decidido antes de inscribir (2026-11-17):

- **Parámetros de E0** (`e0.md`, `e0Resultados.json`): frecuencia de referencia 2 507 475 kHz y umbral de fallos mayores del espacio de nombres 10 (`freq_ref_khz`, `umbral_majfault` y `parametros_e0` en `b0.json`). La capacidad y los niveles de E0 son de Sock Shop y no se usan.
- **Reglas de reposo y de drenaje.** Las `reglas_e0` no se aplican: exigen una referencia del CPU de la copia en reposo, y no hay ninguna medida para una copia de Online Boutique. Rige el drenaje por CPU de la copia por debajo de 0,1 núcleos durante 10 s; en la prueba previa cerró en unos 11 s (sección 10). No hay reposo previo de un intermediario. B0 registra el CPU de la copia en el reposo de cada ventana, que servirá de referencia si B2 o B3 adoptan las reglas de E0.
- **Sock Shop durante la captura: `sock-shop` y `ss-x` a cero.** Es lo que protege la medición: ningún otro espacio de nombres consume CPU ni memoria en los nodos, y las dos copias del A/A entre copias caben sin depender del uso de Sock Shop. Lo hace el operador antes de empezar (`material-local/campanas/preparar-b0.sh`), y el plan lo comprueba (paso `entorno-b`). Es el mismo estado que exigen B-E1 y B3, así que la serie B no cambia de entorno entre campañas. `ss-x` vuelve a su referencia con `kubectl apply -k plataforma/entorno/campana/ss-x` cuando haga falta; el arnés asegura sus cuentas en cada arranque.
- **Prometheus a 0 réplicas**, como desde E1 (`protocoloE1.md` §10). El plan lo comprueba (`spec.replicas` del recurso `prometheus/k8s`).
- **Kernel del anfitrión: 7.2.11-arch1-1**, el de S5 y de la segunda parte de S3 (`protocoloS3.md` §11). El registro guarda el kernel en cada comprobación de precondiciones.
- **Imágenes `-ref`.** B0 no las usa. Se cargan en la misma preparación para que B-E1 pueda seguir a B0 sin otra intervención (sección 6, punto 5).

Rige el protocolo E0 (`protocoloE0.md`) en todo lo que este no cambia: entorno, reparto de CPU, ventana, mediciones y reglas de validez. Lo que se aparte de él durante la captura se informa como desviación.

## 1. Pregunta, hipótesis y métricas

- **Preguntas:** (a) ¿qué tasa de viajes sostiene una copia de Online Boutique con el generador determinista, y cuáles son los niveles del 40 % y del 75 % para B2 y B3? (b) ¿cuánta dispersión tiene la diferencia pareada entre dos brazos idénticos en una copia (diseño por bandera de B2) y entre las dos copias `ob-a` y `ob-b` (diseño de dos copias de B3)? (c) ¿Funcionan el generador, los contadores por ventana y la regla de manipulación con este sistema?
- **No hay hipótesis de efecto.** B0 es un piloto A/A: lo que se inscribe es lo que se fijará con él (sección 6) y el criterio de aborto de B2 y B3 que depende de él (sección 8).
- **Métricas** (las de las campañas B, en el orden de su jerarquía): CPU-segundos del espacio de nombres por viaje completado; energía del paquete por viaje (RAPL `package`); CPU-segundos del par de cada tratamiento por viaje (B2: `frontend` + `productcatalogservice`; B3: `frontend` + `checkoutservice` + `currencyservice`). Instrucciones por viaje como lectura independiente de la frecuencia. Latencia p50 y p95 del viaje y por paso, desde el instante programado, y tasa lograda.

## 2. Generador, unidad funcional y brazos

- **Unidad funcional:** viaje de compra completado (`plataforma/entorno/viaje_boutique.py`): portada, producto p1, añadir p1, carrito, producto p2, añadir p2, carrito y pedido con la tarjeta válida del formulario; divisa EUR; p1 y p2 en rotación determinista sobre los nueve productos (siempre distintos); sesión fija por turno, con carrito propio que el pedido vacía. Admitido si el pedido responde 200 con número de confirmación y ningún paso falla. Carga abierta de Poisson con semilla; latencia desde el instante programado; aborto si un viaje arranca con más de 1 s de atraso. Son 89 llamadas gRPC por viaje en 14 aristas (informe 11 §5.1; comprobado en `ob-x`, sección 10).
- **Copia única** `ob-x` (`plataforma/entorno/campana/ob-x`, NodePort 30110): las imágenes de la tesis con las banderas apagadas, sin límites de CPU (límites de memoria de upstream), trazado apagado, sin generador de Locust. Brazos `A` y `A2`: la misma copia con las mismas banderas (ambas apagadas).
- **Dos copias** `ob-a` y `ob-b` (NodePort 30111 y 30112), con la misma base y las mismas banderas: brazos `Ca` y `Cb`.
- **Comprobación de manipulación por ventana:** los contadores de llamadas cliente de `frontend` y `checkoutservice` (`GET /admin/llamadas`, declarados en `contadores` de `b0.json`) deben dar por viaje 33, 22, 7, 5, 3, 2 y 1 llamadas de `frontend` a catálogo, divisas, carrito, recomendaciones, anuncios, envíos y pedido, y 2, 2, 3, 2, 1 y 1 de `checkoutservice` a carrito, catálogo, divisas, envíos, pago y correo (tolerancia ±0,25). La arista `recommendationservice → productcatalogservice` (5 por viaje) no tiene contador: se comprueba en el censo.
- **Censo al inicio** (pasos `trazas-x` y `censo-x`): el arnés aplica `ob-x-trazas` (Jaeger y colector propios de la copia) y hace un censo de 40 viajes a 2 viajes/s con el generador determinista (`plataforma/entorno/censo_boutique.py`, variante `base`, `exigir`): 89 llamadas por viaje en 14 aristas según las trazas y 84 según los contadores, todos los viajes admitidos y la consulta a Jaeger sin truncar. Si no, se aborta. El censo queda en el registro con su volcado de Jaeger, legible por `plataforma recolectar arnes --censo censo-x`. El paso `desplegar-x` vuelve a `ob-x` sin trazado y retira Jaeger y el colector (poda del paso `aplicar`).

## 3. Diseño

- **Rodilla:** una ventana medida por tasa (10, 20, 30, 40, 45, 50, 55 y 60 viajes por segundo) en `ob-x`, brazo `A`. Capacidad de trabajo: la mayor tasa en que el generador cumple la regla de emisión (`protocoloE0.md` §5, razón 11, enmienda 1: todas las llegadas programadas emitidas, retraso de arranque p99 ≤ 50 ms y al menos el 97 % admitidas; la razón lograda/pedida se informa y no decide) con latencia p95 del viaje menor que el doble de la de 10 viajes/s.
- **A/A en una copia:** 3 bloques ABBA/BAAB × 2 niveles (24 ventanas), semilla 20261201.
- **A/A entre copias:** `ob-x` a cero, `ob-a` y `ob-b` desplegadas y calentadas 900 s; 2 bloques × 2 niveles (16 ventanas), semilla 20261202.
- **Niveles provisionales:** L40 = 20 y L75 = 35 viajes por segundo, de una estimación corta del 2026-11-15 (sección 10). Los A/A de B0 se miden con ellos, porque la rodilla se mide en la misma campaña. La rodilla de B0 los sustituye para B-E1, B2 y B3.
- **Ventana:** la de E0 (30 s de reposo, 30 s de rampa, 180 s medidos y drenaje por CPU de la copia; no hay colas). **Calentamiento:** 900 s a 10 viajes por segundo tras cada despliegue (cartservice es .NET y adservice Java; el informe 11 §5.4 lo deja a confirmar con la meseta de CPU por viaje).
- **Duración estimada:** 48 ventanas × 4,43 min ≈ 3,5 h, más el censo con trazado (0,15 h), dos despliegues con 900 s de calentamiento (0,6 h), calibración y retiradas (0,1 h): **≈ 4,5 h**. Plan exacto: `plataforma/entorno/campana/b0.json`.

## 4. Declaraciones que pide la especificación

Ninguna regla se aplica en B0. Se registran las que usarán B2 y B3 (`plataforma/entorno/campana/b-declaraciones.json`): sin políticas operacionales (réplicas fijas en 1, sin HPA) y activaciones observables.

## 5. Reglas de validez

Las generales de E0 (`protocoloE0.md` §5): cargador, temperatura, frecuencia, generador que cumple la regla de emisión (razón 11, enmienda 1 de E0), confinamiento, memoria v2, reinicios, errores del generador, drenaje (aquí solo por CPU de la copia: no hay colas), banderas (el estado leído de algún pod no coincide con el del brazo) y manipulación (contadores fuera de tolerancia o ilegibles); con dos copias, la de copia en espera. Las propias del sistema las declara su perfil en el arnés (`plataforma/entorno/sistemas.py`, `online-boutique`):

- **pedidos:** la diferencia del contador de llamadas cliente `SendOrderConfirmation` de `checkoutservice` (`GET /admin/llamadas`, puerto 8081), leída antes de lanzar la carga y después del drenaje, debe ser igual a los viajes admitidos por el generador. `checkoutservice` llama a `SendOrderConfirmation` una vez por pedido, después del cobro y del envío, y el contador no depende del trazado ni del generador: es el equivalente de la cuenta de `orders-db` de Sock Shop;
- **estrangulamiento:** `nr_throttled` > 0 en algún servicio de la copia medida (sin límites de CPU no debería ocurrir).

Dos riesgos conocidos antes de capturar, que B0 mide y que deciden la cadena (§6.5):

- **Frecuencia.** La referencia de E0 (2 507 475 kHz) se midió con la carga de Sock Shop. Con otra carga, la frecuencia media puede quedar fuera del ±5 %: en S2, a L40, quedó un 4,2 % por debajo en mediana. Decidido antes de inscribir (2026-11-17): en toda la serie B (B0, B-E1, B1, B2 y B3) la tolerancia de la regla de frecuencia es del 10 % (`"tolerancia_frecuencia": 0.10` en `estado_esperado`). La frecuencia media del anfitrión sigue a su ocupación, y los brazos de B-E1, B2 y B3 difieren en CPU por diseño: con el 5 %, la regla invalidaría sobre todo las ventanas del brazo que ahorra, como pasó en el primer arranque de S4 (`protocoloS4.md` §12). Las reglas de temperatura, `no_turbo` y `epp` siguen detectando el estrangulamiento y los cambios de gobernador.
- **Copia en espera.** En el A/A entre copias, la copia que no se mide no debe pasar del 5 % del CPU de la medida. Online Boutique en reposo gasta menos de 0,1 núcleos, pero a 20 viajes/s la proporción puede quedar cerca del límite.

No hay reposo previo de un intermediario (Online Boutique no tiene RabbitMQ).

## 6. Análisis (inscrito) y qué fija B0

1. Para cada A/A y cada métrica: diferencia pareada en escala logarítmica por par ABBA, estimador de Hodges–Lehmann e intervalo al 95 %. No hay prueba de hipótesis.
2. **Efecto mínimo detectable** de B2 y B3 con sus unidades inscritas tras la reducción del 2026-11-17 (B2, 8 bloques × 2 niveles = 16 unidades; B3, 4 bloques por nivel = 8 unidades de H1), a partir de la dispersión observada: (z₀,₉₇₅ + z₀,₈₀) · s / √n, con s la de los pares del A/A en una copia para B2 y la de los bloques del A/A entre copias para B3.
3. **Fija:** los niveles L40 y L75 (40 % y 75 % de la capacidad de trabajo, redondeados a 2,5 viajes/s), el calentamiento (meseta de CPU por viaje en la primera ventana de cada brazo), y si B3 necesita más rotaciones o bloques (sección 8).
4. Descriptivo: CPU por viaje de cada servicio, RSS por pod en reposo y bajo carga, instrucciones por viaje.
5. **Cadena B0 → B-E1.** B-E1 solo necesita de B0 los niveles. Se inscribe y se lanza a continuación de forma automática (`material-local/campanas/cadena-b0-be1.sh`, con `plataforma/entorno/analisis_b0.py --decidir` y `--inscribir-be1`) si se cumplen todas estas condiciones:
   - la rodilla pasa a 10 viajes/s y alguna tasa hasta 60 falla, de modo que C queda determinada;
   - L40 < L75;
   - todas las unidades bloque × nivel de los dos A/A están completas;
   - como mucho el 10 % de los intentos de ventana de los A/A son inválidos;
   - el IC 95 % del A/A en una copia contiene el 0 en la métrica principal;
   - el semiancho previsto del IC 90 % de B-E1 con 12 bloques (t₀,₉₅;₁₁ · s_bloque / √12, con la s de los bloques del A/A entre copias) no pasa de 0,5 %, la mitad de su margen.

   Si falla alguna, la cadena se detiene después de versionar B0 y se decide con los autores. La rodilla decide con la regla de emisión y la latencia, no con la validez de la ventana: una ventana de la rodilla puede caer por frecuencia (la referencia de E0 es de Sock Shop) y seguir diciendo si el sistema sostiene la tasa.

## 7. Criterios de lectura

- Un A/A en una copia con intervalo que excluye el 0 en la métrica principal indica deriva temporal o un brazo que no es idéntico: se investiga antes de B2.
- La diferencia entre copias (A/A entre copias) es el efecto de copia que las rotaciones de B3 deben equilibrar; se informa con su intervalo.

## 8. Criterios de aborto

- Antes de capturar: el censo inicial no reproduce 89 llamadas por viaje en 14 aristas, o la memoria disponible del anfitrión no admite las dos copias (Sock Shop está a cero durante toda la captura, véase el estado; el paso `entorno-b` aborta si no lo está).
- Durante la captura: los de `campana.motivo_aborto`, las precondiciones que fallan antes de un bloque y el tope de horas.
- **Para B2 y B3** (informe 11 §7.4): si la mitad del intervalo al 95 % de la diferencia A/A de la métrica principal supera el 50 % de la reducción esperada del tratamiento, ese tratamiento no se captura con el número de bloques inscrito: se aumentan bloques o se cambia de nivel antes de inscribirlo.

## 9. Límites y pendientes

- **Arnés.** `plataforma/entorno/campana.py` ejecuta el plan con el perfil `online-boutique` (`sistemas.py`): lanza `viaje_boutique.py`, nombra los servicios por la etiqueta `app`, cuenta los pedidos con el contador de `checkoutservice`, drena por CPU, no registra cuentas ni espera a servicios sin sonda, y su paso `aplicar` retira lo que el overlay deja de declarar (`podar`) y fija las réplicas (`replicas`). Comprobado en `ob-x` el 2026-11-15 (sección 10 y `documentacion/mejora/entorno/online-boutique.md`).
- **Recolección.** `plataforma recolectar arnes` registra `carga.generador = generador_abierto` para cualquier registro: no lee `meta.generador` (que el arnés ya guarda con su SHA-256). Es un dato de la observación, no del diagnóstico.
- Las imágenes no tratadas (cart, ad, shipping, email, payment, currency) son las publicadas de v0.10.7, iguales en todos los brazos; las tratadas se construyen desde el mismo commit con la misma cadena (Go 1.27.0 Alpine, distroless fijado por digest).

## 10. Prueba previa (2026-11-15, no confirmatoria)

**Arnés generalizado** (`documentacion/mejora/entorno/online-boutique.md`): en `ob-x`, el censo de 40 viajes del arnés da 89 llamadas por viaje en 14 aristas por las trazas y 84 por los contadores, con los 40 viajes admitidos; un bloque de juguete de B2 (ventanas de un minuto, 5 y 10 viajes/s, llegadas uniformes) se completa con las seis ventanas válidas y la regla de pedidos cumplida en todas (375 y 750 pedidos por ventana según el contador y según el generador). Con llegadas de Poisson y ventanas de un minuto a 5 viajes/s, dos de tres ventanas cayeron por la razón lograda/pedida (0,963 y 0,943): el número de llegadas varía un 5,8 % a ese tamaño; en las ventanas de 180 s del plan, un 1,7 %.

**Preparación** (antes del arnés):

En `ob-x`, con `sock-shop` y `ss-x` desplegados y en uso por otras personas, turbo desactivado y sin confinamiento de los nodos (el generador sí, en las CPU 5 y 11):

- **Censo** (20 viajes, trazado encendido): 89 llamadas por viaje en 14 aristas, con el reparto por arista del informe 11 §5.1; 84 por los contadores (todas salvo `recommendationservice → productcatalogservice`). Todos los viajes admitidos.
- **Capacidad corta** (40 s de llegadas, ventana de 30 s): 10, 20, 30 y 40 viajes/s sostenidos sin errores (latencia p50 del viaje 76–93 ms, p95 133–205 ms, retraso de arranque p99 ≤ 2,2 ms; el generador gastó 6,2 s de CPU en 40 s a 40 viajes/s); a 60 viajes/s la latencia p50 subió a 2,5 s y el generador abortó; a 80 y 100, también. Capacidad de trabajo provisional: unos 45–50 viajes/s. Evidencia en `plataforma/refactor/boutique/evidencia/`.
