# Calidad · `DC4ZMY4T` · segunda evaluación

**Estudio:** Pontes y Curry, 2021, «Cloud-Edge Microservice Architecture for DNN-based Distributed Multimedia Event Processing»
**PDF leído:** adjunto `M4QHCP82` (DC4ZMY4T.pdf), pp. 1–8, versión no determinable (formato LNCS sin aviso editorial, DOI ni cabecera de repositorio)
**Tipo:** P, porque el aporte es una arquitectura de microservicios propia (p. 2: «we propose a microservices architecture for distributed MEP»), validada con una comparación frente al modelo sin el marco
**Bloque M:** aplica, porque informa cifras propias de potencia y afirma una reducción de energía (tabla 3, p. 7)

| Ítem | Respuesta | Valor | Evidencia (PDF p. N) |
|---|---|---:|---|
| G1 | Parcial | 0,5 | p. 2: «we detail our architecture design and its impact in terms of energy and speed»; p. 5: «To measure the impact of Energy and Speed that our framework adds». Objetivo de presentar la herramienta y medir su impacto, sin pregunta ni hipótesis |
| G2 | Parcial | 0,5 | (1) MEP con DNN para seguridad en obras (pp. 2–3); (2) hardware en tabla 2 (p. 5: Jetson TX2, servidor i9-9900K), pero Docker, Redis, TensorFlow, Jaeger sin versión (p. 4): falta la plataforma con su versión; (3) 19 microservicios, un nodo nube y un servicio OD en el borde, 5000 imágenes COCO (pp. 3, 5–6) |
| G3 | Parcial | 0,5 | §4.2–4.4 (pp. 5–6): comparación marco frente a modelo solo, adecuada al objetivo; no se informa número de corridas, duración ni versiones, por lo que no se puede repetir |
| G4 | Parcial | 0,5 | 8 % y 15 % cuadran con la tabla 3 (p. 7): (6,6 − 6,1)/6,6 = 7,6 %; (1,3 − 1,1)/1,3 = 15,4 %. Pero «100 times less resource utilisation» (pp. 1–2) se apoya solo en una afirmación sobre imágenes Docker en reposo sin datos (p. 4), y «the overhead for deployment … is very small» (p. 8) es argumentación |
| G5 | No | 0 | pp. 1–8: sin amenazas ni limitaciones; «preliminary» (pp. 1, 8) y el trabajo futuro (p. 8) no las discuten |
| G6 | Parcial | 0,5 | Resumen (p. 1): «100 times less resource utilisation»; el cuerpo (p. 4) dice «Redis uses 100 times less memory, 10 times less disk space and 5 times less CPU than Kafka when the systems are idle»: el 100 vale solo para memoria. 8 %, 15 % y nube despreciable sí están en la tabla 3 (p. 7) |
| P1 | Parcial | 0,5 | pp. 3–4: subdominios (tabla 1), fig. 2 y herramientas elegidas; alto nivel, sin interfaces, entradas, salidas ni supuestos de los 19 servicios |
| P2 | Sí | 1 | §4 (pp. 4–7): experimento en hardware con resultados (tabla 3) |
| P3 | Parcial | 0,5 | p. 5: «we compare the framework results against the baseline values of the DDN model execution without our framework»; condición sin la propuesta, sin justificar su elección como línea base |
| P4 | Sí | 1 | Prototipo desplegado en hardware real (Jetson TX2 y servidor, tabla 2, p. 5) con un conjunto de datos real (COCO 2017, p. 6) |
| P5 | No | 0 | Validación comparativa; pp. 5–6: no se informa orden, calentamiento, enfriamiento ni aislamiento durante las corridas |
| M1 | Parcial | 0,5 | p. 6: «two smart power plugs monitors that can estimate the energy usage every 10 seconds»; instrumento solo por su clase, sin modelo; alcance implícito (dispositivo entero) |
| M2 | No | 0 | pp. 5–7: un valor medio por condición en la tabla 3; la desviación típica solo se da para el reposo (p. 6); no se informa número de corridas |
| M3 | Parcial | 0,5 | Un publicador que envía las 5000 imágenes de COCO validación, lote 1 (pp. 5–6); no se informa tasa ni duración |
| M4 | Sí | 1 | Reposo medido con cifra: «2 Watts (standard deviation of 0) and 72.1 Watts (standard deviation of 0.3)» durante 5 minutos (p. 6) |
| M5 | No | 0 | Columna «Energy» en vatios (tabla 3, p. 7) y «8% of reduction in energy consumption» a partir de potencias medias (p. 7): W por energía; sin unidad funcional (con 1,1 frente a 1,3 FPS, la energía por imagen no se informa) |
| M6 | No | 0 | Diferencias del resumen (8 %, 15 %) solo con medias (p. 7) |
| M7 | No | 0 | pp. 1–8: sin enlace a código ni datos propios; solo el enlace al conjunto COCO (p. 6, nota 1), que es una entrada ajena |

**Rigor (G + tipo):** 0,50 (5,5 / 11)
**Metrología (M):** 0,29 (2 / 7)
**Global:** 0,42 (7,5 / 18) → banda baja

**Observaciones:**
- G1: dudé entre Parcial y Sí («To measure the impact of Energy and Speed», p. 5). Con Sí, global 8/18 = 0,44, banda baja.
- G5: dudé entre No y Parcial (lo «preliminar» como limitación de pasada). Con Parcial, 8/18 = 0,44, baja.
- G6: dudé entre Parcial y Sí (el «100 veces» está impreso en el cuerpo, p. 2 y p. 4). Con Sí, 8/18 = 0,44, baja.
- P3: dudé entre Parcial y Sí (la finalidad de medir el impacto justifica implícitamente la línea base). Con Sí, 8/18 = 0,44, baja.
- P5: el equipo se llama «Dedicated Server» (tabla 2), pero el texto no dice que estuviera dedicado al experimento; con Parcial, 8/18 = 0,44, baja.
- M3: dudé entre Parcial y Sí (un solo publicador implica concurrencia 1). Con Sí, 8/18 = 0,44, baja.
- Con todos los valores alternativos a la vez, global 11/18 = 0,61, banda media: la banda de este estudio es sensible.
