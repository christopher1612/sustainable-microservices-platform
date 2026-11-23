# Calidad · `JHZL6V2N` · primera evaluación

**Estudio:** Lange, 2024. *ENeRgy sustaInability COding, a practical use case.* APSEC 2024.
**PDF leído:** adjunto `2X7TH86E` (`JHZL6V2N.pdf`), PDF pp. 1–10 (p. 1 portada HAL, cuerpo pp. 2–9, referencias hasta p. 10), versión preprint (HAL hal-04925890v1; Zotero registra DOI 10.1109/APSEC65559.2024.00050, que el PDF no imprime)
**Tipo:** P, porque el aporte principal es la plataforma propia ENRICO, que añade un paso de medición de energía al CI/CD (PDF p. 2); el caso de la simulación de n cuerpos es su demostración.
**Bloque M:** aplica: informa potencia y energía propias medidas con vatímetro y RAPL (Figs. 5, 6, 9–11; PDF pp. 6–8).

| Ítem | Respuesta | Valor | Evidencia (PDF p. N) |
|---|---|---:|---|
| G1 | Parcial | 0,5 | «This paper introduces a use case of our energy analysis platform… This paper presents how an user can use the the ENRICO platform to improve the implementation of an application» (PDF p. 2). Presenta una herramienta que permite X; el único subobjetivo evaluable es comparar RAPL con el vatímetro (PDF p. 7), y no hay propiedad comprobable para validar la plataforma. |
| G2 | Sí | 1 | Sistema: implementaciones de la simulación de n cuerpos en Python, C, Java y JavaScript (PDF pp. 6–7). Entorno: «Intel(R) Core(TM) i9-10920X… 128 GB RAM. It runs Debian 12 OS with Docker 20.10.24» (PDF p. 5). Escala: 100 pasos con 10.000 y 100.000 partículas, de 1 a 48 hilos (PDF pp. 6–7). |
| G3 | Parcial | 0,5 | El caso de uso muestra cómo se usa la plataforma (PDF pp. 5–8) y cada prueba se ejecuta tres veces (Listing 1, PDF p. 4). No es repetible con el texto: no enlaza el código de las implementaciones ni da versiones de Python, GCC o Node, y la comparación RAPL frente a vatímetro es una sola traza (Fig. 11, PDF p. 8). La plataforma no se valida frente al objetivo de «providing some recommendations to improve the code» (PDF p. 2): el caso no muestra ninguna recomendación generada. |
| G4 | Parcial | 0,5 | Las comparaciones entre versiones y lenguajes remiten a las Figs. 4–10 (PDF pp. 6–8). Se apoyan solo en argumentación o datos ajenos: la ventaja de Java por disponibilidad de desarrolladores («According to various sources [34]», PDF p. 8) y la mejora atribuida a SIMD en NumPy (PDF p. 6), que no se mide. |
| G5 | Parcial | 0,5 | Limitaciones de pasada: la plataforma «is currently in the development process and is only integrated with Gitlab» (PDF p. 4); «the number of particles is too low to observe a significant difference» (PDF p. 7). Sin sección ni párrafo de amenazas. |
| G6 | No | 0 | El resumen afirma que «transitioning from a monolith to microservices can reduce energy consumption» (PDF p. 2): el cuerpo no lo estudia y dice lo contrario («Using modern architecture like microservices, for instance, can increase the energy footprint», PDF p. 2). También promete que la plataforma da «recommendations to improve the code» (PDF p. 2), que el caso de uso no muestra (PDF pp. 5–9). |
| P1 | Parcial | 0,5 | Arquitectura (Fig. 1, PDF p. 4), etiquetas de inicio y fin, paso de CI (Listing 1, PDF p. 4), entradas (merge request, pruebas) y salida (comentario en GitLab, Fig. 3, PDF p. 5). No describe cómo combina RAPL y vatímetro para calcular la energía («computes the energy consumption using RAPL data and wattmeter data», PDF p. 4), ni la lógica del «energy code smell» y la «energy gate» (PDF p. 5). |
| P2 | Parcial | 0,5 | Herramienta de evaluación ejecutada en el caso de uso (PDF pp. 6–8). La comparación RAPL frente a vatímetro (Fig. 11, PDF p. 8) enfrenta las dos fuentes internas de la plataforma; sus salidas no se contrastan con una referencia independiente. |
| P3 | No | 0 | No compara ENRICO con otra herramienta; Scaphandre y Greenspector solo se citan (PDF p. 3). |
| P4 | No | 0 | Hardware real (PDF p. 5), pero el sistema es un algoritmo ilustrativo con versiones escritas para el ejemplo («a practical use case of the platform applied to a standard algorithm», PDF p. 2). |
| P5 | Parcial | 0,5 | La demostración compara versiones y lenguajes. Un control: nodo dedicado («ENRICO uses a dedicated node with specific monitoring capabilities», PDF p. 4; «a dedicated node is required», PDF p. 5). No se informa orden, calentamiento ni enfriamiento. |
| M1 | Sí | 1 | Enchufe con chip BL0942 gestionado por un ESP8266 (PDF p. 5) y RAPL; alcance: el nodo entero frente a la CPU («the wattmeter… collects power from the entire system… whereas RAPL only estimates the power of the CPU», PDF p. 8); «physical measurements and estimated measurements (using RAPL)» (PDF p. 9). |
| M2 | Parcial | 0,5 | «Because tests are executed three times» (PDF p. 4); las figuras dan un valor por condición sin dispersión (Figs. 4–10, PDF pp. 6–8). La única desviación típica es la del factor de tiempo entre C y Java nativo (PDF p. 7). |
| M3 | Sí | 1 | Carga cerrada: 100 pasos con 10.000 o 100.000 partículas y concurrencia de 1 a 48 hilos (PDF pp. 6–7). |
| M4 | Parcial | 0,5 | No mide el reposo (PDF pp. 4–8). Una medida de aislamiento: nodo dedicado, con la monitorización en otro nodo (PDF pp. 4–5). |
| M5 | No | 0 | Unidades mal usadas para la energía: «Energy (w/h)» (Fig. 5, PDF p. 6) y «Watt/hour» (Fig. 10, PDF p. 8). |
| M6 | No | 0 | Las diferencias de la conclusión (Java o C frente a Python o JavaScript, PDF p. 9) se apoyan en valores únicos por condición. |
| M7 | No | 0 | PDF pp. 1–10: no enlaza código ni datos propios. |

**Rigor (G + tipo):** 0,41 (4,5 / 11)
**Metrología (M):** 0,43 (3,0 / 7)
**Global:** 0,42 (7,5 / 18) → banda baja

**Observaciones:**

Valores menores elegidos por duda (regla 3):

- P1: la arquitectura, las entradas y las salidas están; falta el cálculo de energía y la lógica de recomendación. Valor alternativo Sí: global 8,0/18 = 0,44, banda baja.
- P3: la comparación de RAPL con el vatímetro podría leerse como comparación con la fuente que usan otras herramientas (regla 4). Valor alternativo Parcial: global 8,0/18 = 0,44, banda baja.
- P4: la simulación de n cuerpos es un núcleo de cálculo clásico; si se aceptara como benchmark, P4 sería Sí: global 8,5/18 = 0,47, banda baja.

Lecturas anotadas (no son dudas de valor):

- La decisión de elegibilidad propone excluirlo por no cumplir CI3 (`documentacion/slr/elegibilidad/incluidos-loteB.csv`): el sistema estudiado es un algoritmo de n cuerpos, no un sistema de microservicios. Si los autores lo confirman, esta ficha queda solo como registro.
- Las tres alternativas juntas darían 9,5/18 = 0,53, banda media.
