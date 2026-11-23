# Calidad · `4ILWDXXW` · primera evaluación

**Estudio:** Prathama, Gunawan y Gama (2024), *Green Computing Implementation for Indonesian Higher Education Adopting Serverless Microservices Architecture*, 10th International Conference on Smart Computing and Communication (ICSCC).
**PDF leído:** adjunto `5UKMSZ6M` (`4ILWDXXW.pdf`), PDF pp. 1–5, versión publicada (pie de IEEE con DOI 10.1109/ICSCC62041.2024.10690844, PDF p. 1).
**Tipo:** P, porque el aporte principal es un prototipo propio de arquitectura serverless de microservicios que «mimics the actual IT architecture of a private university» (PDF p. 2), no un sistema existente estudiado en su contexto.
**Bloque M:** aplica: el estudio afirma una reducción de energía y de carbono (PDF pp. 1 y 5) sin informar ninguna cifra propia, por lo que M1–M6 puntúan 0.

| Ítem | Respuesta | Valor | Evidencia (PDF p. N) |
|---|---|---:|---|
| G1 | Sí | 1 | PDF p. 1: «RQ1: How do serverless microservices impact the utilization of computational resources…»; «RQ2: What quantifiable environmental benefits can be achieved…». Preguntas explícitas que dicen qué debe mostrar la validación (beneficios ambientales cuantificables). |
| G2 | Parcial | 0,5 | (1) Universidad privada de Indonesia, tres microservicios (PDF p. 2). (3) Escala: tres servicios, del 28 sep al 19 oct de 2023 (PDF p. 3). (2) Entorno: «GCP cloud run», «GCP API Gateway», MySQL y NoSQL (PDF p. 2) sin versiones ni configuración de las instancias. Falta un elemento. |
| G3 | No | 0 | PDF pp. 2–4: el método monitoriza latencia, CPU y memoria de un solo despliegue, sin condición de comparación; RQ1 pregunta por un impacto y RQ2 por beneficios ambientales cuantificables, que no se miden. Afirma un efecto sin comparación. |
| G4 | Parcial | 0,5 | Latencia y uso de CPU/memoria se apoyan en las Figs. 2–3 (PDF pp. 3–4). La conclusión «decreased energy usage and minimized carbon emissions» (PDF p. 5) no tiene datos propios. |
| G5 | No | 0 | Resultados y conclusión (PDF pp. 3–5): no se discuten limitaciones; solo trabajo futuro («Future research endeavors should delve into the scalability aspect», PDF p. 5). |
| G6 | No | 0 | Resumen (PDF p. 1): «a notable reduction in energy consumption and carbon footprints». El cuerpo no informa energía ni carbono (PDF pp. 3–4). |
| P1 | Parcial | 0,5 | PDF p. 2: arquitectura de alto nivel (Fig. 1; Cloud Run, API Gateway, tres microservicios) sin entradas, salidas ni supuestos. |
| P2 | Sí | 1 | PDF pp. 3–4: el prototipo se despliega y se monitoriza tres semanas con resultados medibles (latencia de arranque y de petición, CPU y memoria; «average CPU utilization of the Administrative Service stood at 45%», PDF p. 4). |
| P3 | No | 0 | PDF pp. 2–4: no hay línea base (ni arquitectura no serverless ni monolito). |
| P4 | Parcial | 0,5 | PDF pp. 2–3: desplegado en GCP (infraestructura real), pero es un prototipo de tres servicios que «mimics» la arquitectura de la universidad. Caso fuera de columna; regla 4: se cumple una condición de Sí (hardware real). |
| P5 | NA | — | La validación no es un experimento comparativo. |
| M1 | No | 0 | PDF pp. 2–4: no hay cifra propia de energía; «Energy efficiency will be assessed by tracking the actual expenses on CPU, memory, and container» (PDF p. 2). |
| M2 | No | 0 | Sin cifra propia de energía (regla del bloque). |
| M3 | No | 0 | Sin cifra propia de energía; además, «under varying loads» (PDF p. 2) sin generador, perfil ni duración. |
| M4 | No | 0 | Sin cifra propia de energía. |
| M5 | No | 0 | Sin cifra propia de energía. |
| M6 | No | 0 | Sin cifra propia de energía; la reducción afirmada no se analiza. |
| M7 | No | 0 | PDF pp. 1–5: no hay enlace a código ni a datos. |

**Rigor (G + tipo):** 0,40 (4,0 / 10)
**Metrología (M):** 0,00 (0,0 / 7)
**Global:** 0,24 (4,0 / 17) → banda baja

**Observaciones:**
- Elegibilidad: señalado como posible exclusión por CI4. Se propone incluir (táctica: adopción de microservicios serverless con escalado dinámico para reducir energía, que es el objetivo declarado del estudio, RQ2). CE6 no aplica: el resumen nombra energía y carbono y el protocolo excluye usar CE6 en ese caso. La falta de cifras propias se recoge aquí, no en la elegibilidad.
- G4: duda entre Parcial y No (los dos hallazgos ambientales de la conclusión carecen de datos; los de utilización tienen datos descriptivos). Se queda en Parcial porque al menos parte de las conclusiones se apoya en datos; con No, global 0,21, banda baja.
- P4: caso fuera de columna (prototipo en nube real); regla 4. Con No, global 0,21, banda baja.
- El texto dice que la CPU del servicio administrativo tiene «standard deviation of 5%» (PDF p. 4) tras describir «a sequence of peaks» en la Fig. 3; no cambia ninguna conclusión.
