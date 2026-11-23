# Calidad · `DC4ZMY4T` · primera evaluación

**Estudio:** Pontes y Curry (2021), *Cloud-Edge Microservice Architecture for DNN-based Distributed Multimedia Event Processing*.
**PDF leído:** adjunto `M4QHCP82` (`DC4ZMY4T.pdf`), PDF pp. 1–8, versión no determinable (sin aviso editorial, DOI ni cabecera de repositorio; se trata como preprint en la sensibilidad).
**Tipo:** P, porque el aporte principal es una arquitectura de microservicios propia para procesamiento de eventos multimedia, evaluada frente al modelo DNN ejecutado sin la arquitectura.
**Bloque M:** aplica: informa potencia propia medida con enchufes inteligentes (Tabla 3, PDF p. 7) y afirma una reducción de energía (PDF p. 1).

| Ítem | Respuesta | Valor | Evidencia (PDF p. N) |
|---|---|---:|---|
| G1 | Parcial | 0,5 | PDF p. 2: «we propose a microservices architecture for distributed MEP over heterogeneous Cloud-Edge environments»; «we detail our architecture design and its impact in terms of energy and speed». No dice qué propiedad comprobable debe demostrar la evaluación. |
| G2 | Parcial | 0,5 | (1) Procesamiento de eventos multimedia con detección de objetos (PDF pp. 1–3). (3) Escala: 19 microservicios; un servicio de detección en el edge y un nodo en la nube; COCO 2017 Validation, 5000 imágenes (PDF pp. 3, 5–6). (2) Entorno: hardware de la Tabla 2 (Jetson TX2 e i9-9900K, PDF p. 5), sin versiones de Docker ni Tensorflow. Falta un elemento. |
| G3 | Parcial | 0,5 | PDF pp. 5–6: el diseño compara el modelo con y sin la arquitectura para energía y velocidad; la afirmación de «100 times less resource utilisation» (PDF p. 4) no tiene método descrito. Adecuado para parte de los objetivos. |
| G4 | Parcial | 0,5 | El 8 % y el 15 % salen de la Tabla 3 (PDF p. 7). El «Redis uses 100 times less memory, 10 times less disk space and 5 times less CPU than Kafka» (PDF p. 4) no se apoya en datos presentados. |
| G5 | No | 0 | PDF pp. 1–8: no hay amenazas ni limitaciones; «preliminary» y la prueba en más escenarios (PDF p. 8) son trabajo futuro. |
| G6 | Sí | 1 | Resumen (PDF p. 1): 100 veces menos recursos (impreso en PDF p. 4), 8 % menos energía (6,1/6,6 = 0,924, PDF p. 7), 15 % menos rendimiento (1,1/1,3 = 0,846) y aumento despreciable en la nube (72,3 frente a 72,1 W). Todo está en el cuerpo con el mismo valor redondeado. |
| P1 | Parcial | 0,5 | PDF pp. 3–4: subdominios (Tabla 1), Fig. 2 y herramientas elegidas con su motivo; los 19 microservicios, sus entradas y salidas no se describen. |
| P2 | Sí | 1 | PDF pp. 5–7: experimento en un entorno edge-nube con resultados de potencia, rendimiento y tiempos por proceso. |
| P3 | Sí | 1 | PDF p. 5: «we compare the framework results against the baseline values of the DDN model execution without our framework», justificado por el objetivo de medir el impacto que añade la arquitectura. |
| P4 | Sí | 1 | PDF p. 5: Jetson TX2 y servidor físico (Tabla 2). |
| P5 | No | 0 | PDF pp. 5–6: no se informa orden, calentamiento, enfriamiento, aislamiento ni máquina dedicada; «Dedicated Server» es el nombre del equipo de nube, no una medida de aislamiento declarada. |
| M1 | Parcial | 0,5 | PDF p. 6: «two smart power plugs monitors that can estimate the energy usage every 10 seconds» (fuente nombrada solo por su clase), alcance de dispositivo completo; el texto lo llama a la vez «energy consumption measurement» y estimación. |
| M2 | No | 0 | PDF pp. 6–7: un valor por condición, sin número de ejecuciones ni dispersión (solo el reposo, 5 min con desviación típica). |
| M3 | Parcial | 0,5 | PDF pp. 5–6: un publicador que envía las imágenes del conjunto de validación de COCO 2017, tamaño de lote 1; no se imprime cuántas imágenes se procesaron por experimento ni la tasa. |
| M4 | Sí | 1 | PDF p. 6: reposo medido con cifra: «2 Watts (standard deviation of 0) and 72.1 Watts (standard deviation of 0.3) for the Jetson and the Dedicated Server». |
| M5 | No | 0 | PDF p. 7, Tabla 3: columna «Energy» en vatios y «our solution leads to 8% of reduction in energy consumption» a partir de potencia media. Vatios usados por energía; sin unidad funcional. |
| M6 | No | 0 | PDF p. 7: el 8 % y el 15 % son solo diferencias de medias. |
| M7 | No | 0 | PDF pp. 1–8: no hay enlace a código ni a datos. |

**Rigor (G + tipo):** 0,59 (6,5 / 11)
**Metrología (M):** 0,29 (2,0 / 7)
**Global:** 0,47 (8,5 / 18) → banda baja

**Observaciones:**
- P5: duda entre No y Parcial (si el servidor de nube dedicado se tomara como máquina dedicada); se elige No (regla 3). Con Parcial, global 0,50 (9,0 / 18), banda media.
- M3: duda entre Parcial y Sí (carga cerrada de 5000 imágenes con un publicador si se procesó el conjunto entero, que el texto no dice); se elige Parcial. Con Sí, global 0,50, banda media.
- Con la misma tabla, la energía por imagen sube: 6,1 W / 1,1 FPS ≈ 5,5 J por imagen frente a 6,6 W / 1,3 FPS ≈ 5,1 J (PDF p. 7). La «reducción de energía» del 8 % es de potencia media, no de energía por unidad de trabajo.
- Versión: el PDF no lleva sede ni DOI; la ficha de extracción indica actas de Springer no verificables en esta copia.

## Conciliación del 2026-11-18

Sección añadida después de la conciliación de la primera y la segunda evaluación (`../conciliacion.md`, instrumento §6.4). La tabla de ítems de arriba y su puntuación son el resultado de la primera evaluación tal como se escribió y no se modifican. Aquí van solo los ítems en los que el valor conciliado difiere del de esta ficha; las entradas en las que se mantuvo el de esta ficha están en `../conciliacion.md`. La puntuación conciliada es la definitiva y la que usa la síntesis.

| Ítem | Primera | Segunda | Conciliado | Motivo |
|---|---|---|---|---|
| G6 | Sí | Parcial | Parcial | «100 times less resource utilisation» (PDF p. 1) frente a «100 times less memory, 10 times less disk space and 5 times less CPU» en reposo (PDF p. 4): discrepancia de valor que no cambia la conclusión; conciliación, entrada 6 |

**Rigor conciliado:** 0,55 (6,0 / 11)
**Metrología conciliada:** 0,29 (2,0 / 7)
**Global conciliado:** 0,44 (8,0 / 18) → banda baja (antes: 0,47, banda baja)
