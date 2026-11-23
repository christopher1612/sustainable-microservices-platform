# Protocolo B-E1: equivalencia de las imágenes de Online Boutique con banderas por defecto con las de referencia

**Estado: inscrito el 2026-11-17, antes de capturar, en cuanto terminó B0 (cadena B0 → B-E1).** Datos incorporados: los niveles de la rodilla de B0 (`b0Resultados.json`: capacidad de trabajo C = 30 viajes/s; L40 = 12,5 y L75 = 22,5 viajes/s, el 40 % y el 75 % de C redondeados a 2,5); los identificadores de las imágenes cargadas en los tres nodos (`tesis-ob-checkoutservice:0.10.7-ref` `sha256:a5f2df98677084a283be1930843f299a64f84587d878fe4ed6c00ce6a3bc867a`; `tesis-ob-checkoutservice:0.10.7-x` `sha256:2da5ac9ead7f13a3acf325436ef8ec2b9666886223c32cbd3eb28fcc86d1af17`; `tesis-ob-frontend:0.10.7-ref` `sha256:057830bf956804a6aed6aa0e031f93ba1c25474092513c92feed8387b1650fc6`; `tesis-ob-frontend:0.10.7-x` `sha256:5b4c35c1c5594adf935502809100c1317b912ec303e81486603fe8265cc523c5`; `tesis-ob-productcatalogservice:0.10.7-ref` `sha256:19a8fa4863f474f61a90d82dafa14f453730f1394bbf4cd91427a35236248cea`; `tesis-ob-productcatalogservice:0.10.7-x` `sha256:60e7692f1afef6f65d67d4c89a7b6219029ad581e6a14b1647a27b7ce885171a`; `tesis-ob-recommendationservice:0.10.7-ref` `sha256:56bce2fc2a6724f10db7348d4b97ce6fc80d54b8cb4b84da08441a28dccaa763`; `tesis-ob-recommendationservice:0.10.7-x` `sha256:fae4d64adcf56ba5c280678ba95830e3c4668af6f34e4617debe3916712a2f51`; `plataforma/entorno/campana/imagenes-boutique.json`); la frecuencia de referencia (2 507 475 kHz) y el umbral de fallos mayores (10) de E0; Sock Shop (`sock-shop` y `ss-x`) y `ob-x` a cero y Prometheus a 0 réplicas, comprobado por el plan; kernel 7.2.11-arch1-1. B0 dio el visto bueno automático de §6 de `analisis_b0.py`: unidades completas, intentos inválidos por debajo del 10 %, A/A en una copia con el 0 dentro del intervalo y semiancho previsto del IC 90 % de B-E1 con 12 bloques de 0,08 % (máximo 0,5 %). Es el E1 de Sock Shop (`protocoloE1.md`) aplicado a Online Boutique: rigen E0 (`protocoloE0.md`) y B0 (`protocoloB0.md`) en todo lo que este no cambia. Lo que se aparte de él durante la captura se informa como desviación.

## 1. Pregunta, métrica principal y criterio

- **Pregunta:** ¿las imágenes con los tratamientos conmutables por bandera (`frontend`, `checkoutservice`, `productcatalogservice` y `recommendationservice`, `tesis-ob-*:0.10.7-x`), con las banderas apagadas, cuestan lo mismo por viaje que las mismas imágenes sin cambios construidas con la misma cadena (`tesis-ob-*:0.10.7-ref`)? Es la condición previa de B2 (`protocoloB2.md`): medir `lote` y `divisas` por bandera en una sola copia, sin efecto de copia.
- **Métrica principal:** CPU-segundos del espacio de nombres activo por viaje completado en la ventana, leídos de `cpu.stat` de cada pod en los bordes exactos de los 180 s.
- **Estadístico:** por bloque, el logaritmo de la razón B/A de las medias de las dos ventanas de cada brazo.
- **Criterio de equivalencia (TOST), margen ±1 %:** el de E1: equivalencia si el intervalo de confianza al 90 % de la razón B/A (Hodges–Lehmann de los logaritmos de las razones por bloque y sus promedios de Walsh) queda entero dentro de [0,99; 1,01]. El análisis se estratifica por nivel y por orientación de las copias.
- **Si no hay equivalencia:** B2 vuelve al diseño de dos copias con al menos cuatro rotaciones (`documentacion/mejora/05-plan-de-accion.md` §5.6), como B3.

## 2. Brazos

| Brazo | `frontend`, `checkoutservice`, `productcatalogservice`, `recommendationservice` | Banderas |
|---|---|---|
| A (referencia) | `tesis-ob-*:0.10.7-ref` | — |
| B (banderas por defecto) | `tesis-ob-*:0.10.7-x` (identificadores al inscribir) | `lote` y `divisas_en_proceso` apagadas en `frontend` y `checkoutservice` |

- **Imágenes:** `plataforma/refactor/boutique/construir.sh` construye las dos variantes desde el mismo commit de upstream con la misma cadena (Go 1.27.0 Alpine y distroless fijado por digest; Python para `recommendationservice`); `-ref` es upstream sin cambios (`construir.sh --cargar referencias`). El resto de servicios usa las imágenes publicadas de v0.10.7, iguales en los dos brazos.
- **Qué hacen las banderas apagadas:** el camino de cada petición es el de upstream; la imagen añade la lectura de dos enteros atómicos por petición, el punto de control `/admin` (puerto 8080 en `frontend`, 8081 en `checkoutservice`) y un incremento atómico por llamada cliente (`/admin/llamadas`). La instrumentación de tamaños (`tesis_observacion.go`) solo actúa con el trazado encendido, y en B-E1 está apagado.
- **Qué se comprobó antes de inscribir** (2026-11-15, `ob-x`, no confirmatorio; `protocoloB2.md` §10): con las banderas apagadas, 89 llamadas por viaje en 14 aristas, las mismas páginas, importes y total de pedido que el resto de variantes, y en las pruebas de cada construcción páginas idénticas byte a byte en las cuatro combinaciones de banderas.
- **Comprobación de la bandera en cada ventana de B:** el arnés fija las banderas apagadas y lee el estado de cada pod antes de abrir la ventana; si no coincide, la ventana es inválida.
- **Equivalencia funcional, tras cada rotación y al final** (`plataforma/entorno/campana/b-e1/equivalencia.py`): 18 viajes del generador determinista en cada copia (las nueve parejas de productos de la rotación, dos veces), con los hechos de cada página (estado, título, importes en orden, enlaces a productos y total del pedido) iguales viaje a viaje entre las dos copias y todos los viajes admitidos. No usa trazado ni `/admin` (las imágenes de referencia no lo tienen). Si falla tras una rotación, se aborta.

## 3. Copias y rotación

- **Copias:** `ob-a` (NodePort 30111) y `ob-b` (30112), con la base `plataforma/entorno/segundo_sistema/boutique-x` y las cuatro imágenes de la tabla. Overlays: `plataforma/entorno/campana/b-e1/{ab,ba}/{ob-a,ob-b}/`. `sock-shop`, `ss-x` y `ob-x` escalados a cero durante la captura (paso `sock-shop-a-cero`).
- **Rotación:** la asignación brazo → copia se intercambia **tres veces** (cuatro periodos), con orientaciones AB, BA, AB, BA (A en `ob-a` en la orientación AB). Tres bloques por nivel quedan en AB y tres en BA. (El borrador tenía cuatro intercambios, cinco periodos y 9 bloques por nivel; véase la decisión previa a la captura, sección 4.) El brazo de cada ventana se lee de las imágenes que corre la copia (brazos por imagen del arnés).
- **Calentamiento tras cada rotación:** las dos copias a la vez, alternando brazos, 900 s a 10 viajes por segundo (paso `aplicar` con `calentar_s`); `cartservice` es .NET y `adservice` Java, y B0 confirma la meseta.

## 4. Diseño en bloques

- **Niveles:** L40 = 12,5 y L75 = 22,5 viajes por segundo (rodilla de B0).
- **Bloques:** 6 por nivel, 12 en total, ABBA/BAAB sorteado (`campana2.plan_blocks`, una extracción para los 6 bloques), semilla **20261231**; periodos de rotación: bloque 1 (AB), 2–3 (BA), 4–5 (AB) y 6 (BA).
- **Parada inscrita:** 12 bloques; un bloque con alguna ventana inválida se repite una vez al final de su periodo. **Tope:** 10 h.
- **Duración estimada:** 48 ventanas × 4,43 min ≈ 3,5 h, más cuatro despliegues con poda y 900 s de calentamiento (1,1 h), las cinco equivalencias funcionales, la calibración y la retirada (0,2 h): **≈ 4,8 h**. Plan exacto: `plataforma/entorno/campana/b-e1.json`.
- **Decisión previa a la captura (2026-11-17): de 18 a 12 bloques.** Por plazo, los autores reducen a 2/3 los bloques de las campañas aún no inscritas; B-E1 está en borrador y no tiene ninguna ventana capturada, así que la decisión no depende de sus datos. Justificación de potencia:
  - El criterio es un TOST de ±1 %. En E1 (Sock Shop, el mismo diseño de dos copias con rotaciones y ABBA) el intervalo al 90 % quedó holgadamente dentro del margen con 18 bloques (−0,33 %, [−0,45 %; −0,15 %], `e1Resultados.json`), y en S2 el IC 95 % de H1 tiene un semiancho de unos 0,15 puntos (`s2Resultados.json`). Con 12 bloques en lugar de 18 el semiancho crece en torno a √(18/12) ≈ 1,22 veces, y seguiría dentro de ±1 % si el ruido de Online Boutique por bloque es del orden del de Sock Shop. El efecto de copia y el ruido de Online Boutique los mide B0 antes de inscribir; si B0 indica que 12 bloques no bastan para decidir con ±1 %, se informa antes de inscribir.
  - **Equilibrio.** Los periodos se reparten AB, BA, AB, BA con 1, 2, 2 y 1 bloques: cada orientación lleva 3 bloques por nivel, y la posición media en el tiempo es parecida en las dos (bloques 1, 4 y 5 en AB, y 2, 3 y 6 en BA), de modo que una deriva lenta apenas se confunde con la orientación. El borrador dejaba 5 bloques en AB y 4 en BA. Hay un intercambio menos, y por tanto un despliegue y una equivalencia menos.

## 5. Reglas de validez

Las de B0 (§5) con dos excepciones que impone el brazo A:

- **sin manipulación por contadores:** las imágenes de referencia no tienen `/admin/llamadas`, así que el plan no declara contadores por ventana; la estructura se comprueba con la equivalencia funcional de cada rotación;
- **sin regla de pedidos:** el contador de `SendOrderConfirmation` de `checkoutservice` no existe en `tesis-ob-checkoutservice:0.10.7-ref`; el plan la retira de su perfil (`"perfil": {"pedidos": null, "reglas": ["estrangulamiento"]}`) y queda la cuenta de viajes admitidos del generador (pedido con 200 y número de confirmación), igual en los dos brazos. El registro de `emailservice` no sirve de cuenta independiente: el kubelet lo rota cada 10 MiB, unas pocas ventanas a 35 viajes/s.

Se mantienen copia en espera, banderas (en B) y estrangulamiento. Un bloque entra en el análisis solo si sus cuatro ventanas son válidas. Lo que registra cada ventana es lo de E1 (`protocoloE1.md` §5), con los volcados de manifiestos de las dos copias como identidad del brazo.

## 6. Análisis (inscrito)

El de E1 (`protocoloE1.md` §6) sobre la métrica de la sección 1: TOST ±1 % estratificado por nivel y orientación; secundarias informadas sin elegir (CPU por viaje de los cuatro servicios con bandera y del espacio de nombres, RAPL `package` por viaje, instrucciones por viaje); no inferioridad de la latencia p95 del viaje (+5 %) y equivalencia de la tasa lograda (±2 %); efecto de copia descriptivo; sensibilidad con todas las ventanas válidas y sin el primer bloque de cada rotación.

## 7. Criterios de lectura

Los de E1 (`protocoloE1.md` §7): con equivalencia, B2 se mide por bandera en `ob-x`; con el intervalo fuera del margen, B2 pasa a dos copias y se informa la diferencia; con un intervalo que contiene el margen, B-E1 no decide y se decide con los autores si se amplía en una campaña nueva inscrita.

## 8. Criterios de aborto

Los de `campana.motivo_aborto`, las precondiciones que fallan antes de un bloque, la equivalencia funcional que falla en una rotación y Sock Shop u `ob-x` con pods al empezar.

## 9. Límites y pendientes

- **No ejecutado.** Plan y overlays validados (`campana.py validar`); las imágenes `-ref` están construidas (`imagenes.jsonl`) pero no cargadas en los nodos.
- La construcción de `-x` y `-ref` no es bit a bit reproducible: se inscriben los identificadores cargados y el registro de cada ventana guarda el `imageID` de cada pod.
- Sin contadores en A, una diferencia estructural que no cambie las páginas (una llamada de más que no altera el resultado) solo se detectaría por el CPU; la tabla de llamadas de B se comprueba en B2.

## 10. Desviaciones operativas de la captura (2026-11-17/18)

- **Interrupción por una tarea programada del sistema (00:19).** `plocate-updatedb` arrancó durante la fase p1; las precondiciones entre bloques (`procesos_ajenos`) detuvieron la captura. La ventana solapada quedó inválida por fallos mayores y la primera tras reanudar, por lecturas del intercambio (`pswpin`). Se reanudó el mismo registro (00:25). Desde `d44af7d` el arnés espera hasta 30 min a que pase una precondición pasajera en lugar de abortar.
- **Aborto por un fallo del arnés (02:56).** El criterio de más del 20 % de ventanas inválidas se evaluaba solo sobre las ventanas de la fase en curso, no sobre la campaña, aunque el plan reparte los 12 bloques entre cuatro fases (`bloques_totales`). Al cerrar el primer bloque de p3, dos ventanas L40 inválidas por frecuencia (10,4 % y 11,4 % bajo la referencia, una por brazo) daban 2/8 = 25 % de la fase. Sobre la campaña eran 3/32 = 9 %, con 6 de 8 bloques completos. Corregido en `76f24be`: las fases anteriores aportan sus ventanas y bloques inscritos, sin los reintentos. Se reanudó el mismo registro (02:58). No cambia ninguna regla de validez ni el plan (mismo `plan_sha256`).
- **Frecuencia en L40.** Las ventanas L40 quedan entre un 6 % y un 11 % bajo la referencia de E0 en los dos brazos, porque la frecuencia media sigue a la ocupación de la CPU. La regla se mantiene sin cambios: las ventanas que la exceden quedan inválidas y su bloque pasa a la ronda de reintentos. El efecto es simétrico entre brazos.
- **Enmienda del criterio de aborto (03:15).** Con el criterio ya evaluado sobre la campaña, el de bloques completos a mitad del plan detuvo la captura con 6 de 9 (67 %). Los tres incompletos se explican por las dos ventanas que solapan con `updatedb` y las ventanas L40 que caen bajo la frecuencia de referencia. Las inválidas se reparten entre brazos (A 3, B 2) y el anfitrión no muestra ninguna anomalía (temperatura, gobernador, `no_turbo` y procesos ajenos en orden). La ronda de reintentos recupera los bloques incompletos, y B0 prevé un semiancho del IC 90 % de 0,08 % con 12 bloques, frente al 0,5 % admitido. Se decidió seguir con una enmienda que solo toca el aborto: el umbral a mitad del plan baja del 70 % al 50 % y el de inválidas sigue en el 20 %. Queda en `enmiendas` de `b-e1.json`, con fecha y motivo; el arnés la aplica sin cambiar la huella del plan y no admite enmiendas de las reglas de validez. Se reanudó el mismo registro.
- **Retirada final (05:05).** Con todos los bloques y la calibración registrados, el paso `retirar` (réplicas a 0) falló al intentar asignar los brazos por sus imágenes, que ya no corrían. Era un fallo del arnés, corregido en `aa4b26c`: un paso de retirada no asigna brazos. Se reanudó solo para registrar la retirada. No afecta a ninguna ventana.
