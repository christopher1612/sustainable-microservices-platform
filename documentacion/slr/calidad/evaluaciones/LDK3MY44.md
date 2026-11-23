# Calidad · `LDK3MY44` · primera evaluación

**Estudio:** Saboor, Hassan, Akbar, Shah, Hassan, Magsi y Siddiqui, 2022. *Containerized Microservices Orchestration and Provisioning in Cloud Computing: A Conceptual Framework and Future Perspectives.* Applied Sciences 12, 5793.
**PDF leído:** adjunto `B4IC3JSQ` (`LDK3MY44.pdf`), PDF pp. 1–21, versión publicada (cabecera MDPI y DOI 10.3390/app12125793, PDF p. 1). La capa de texto superpone restos de la versión «x FOR PEER REVIEW» en varias páginas; las pp. 11–18 se leyeron como imagen.
**Tipo:** P, porque el aporte principal es un marco conceptual propio de cuatro servicios de agente (PDF p. 1; Fig. 8, PDF p. 12), evaluado en parte con una simulación.
**Bloque M:** aplica, porque afirma un efecto sobre la energía y el carbono («lower energy consumption, and relatively reduced carbon dioxide emissions», PDF p. 1) sin informar ninguna cifra propia de energía: M1–M6 puntúan 0 según la regla del bloque.

| Ítem | Respuesta | Valor | Evidencia (PDF p. N) |
|---|---|---:|---|
| G1 | Parcial | 0,5 | «This study presents a conceptual framework to manage the high amount of microservice execution while reducing response time, energy consumption, and execution costs» (PDF p. 1): objetivo genérico, sin pregunta ni propiedad comprobable para la validación. |
| G2 | Parcial | 0,5 | Sistema: prototipo de microservicios ficticio (Fig. 7, PDF p. 11) y dominio de comercio electrónico con DDD (PDF p. 16). Escala: «150 microservices distributed across three data centers», 750 min (PDF p. 16). Entorno: «A custom-built simulation program» (PDF p. 16), sin herramienta, versión ni configuración. Falta el elemento (2). |
| G3 | Parcial | 0,5 | La simulación compara el reparto por patrones de diseño con un reparto aleatorio (PDF p. 16) y puede responder solo a la parte de tiempo de respuesta del objetivo; la energía y el coste no se evalúan. No se describe el modelo del simulador ni sus parámetros, por lo que no es repetible (PDF pp. 16–17). |
| G4 | Parcial | 0,5 | La reducción del tiempo de respuesta (623,83 ms frente a 457,45 ms, PDF p. 16) se apoya en la simulación propia. La reducción de CO2 se apoya en otro estudio de los autores: «The simulation findings showed that the predistribution of microservices… greatly decreases carbon dioxide emissions while increasing green energy use [58]» (PDF p. 17). |
| G5 | Parcial | 0,5 | De pasada: el aislamiento de los contenedores «is an open issue but not addressed in the article due to the study's focus and limitation» (PDF p. 10); «the preliminary results of the limited framework evaluation» (PDF p. 16). Un solo tipo. |
| G6 | No | 0 | El resumen afirma que los servicios «can lead to a reduced number of network calls, lower energy consumption, and relatively reduced carbon dioxide emissions» (PDF p. 1); el cuerpo solo muestra tiempos de respuesta (Figs. 12–13, PDF pp. 16–17); ni llamadas de red, ni energía, ni CO2 propios. |
| P1 | Parcial | 0,5 | Los cuatro módulos (partición inteligente, asignación dinámica, optimización de recursos, mutación) se describen a alto nivel con diagramas (Figs. 8–11, PDF pp. 12–14), sin algoritmos, entradas ni salidas definidas. |
| P2 | Parcial | 0,5 | Se valida en simulación uno de los cuatro módulos: «To narrow the test, the evaluation of an intelligent partitioning module… has been made» (PDF p. 16); la optimización de recursos remite a «a separate study» (PDF p. 17). |
| P3 | Parcial | 0,5 | Compara con un reparto aleatorio de los microservicios entre centros de datos (PDF p. 16), condición sin la propuesta, sin justificarla como línea base. |
| P4 | No | 0 | Simulación hecha a medida que no informa los valores ni la fuente de sus parámetros (PDF pp. 16–17). |
| P5 | NA | — | La comparación es una simulación, no un experimento con ejecución física de tratamientos (PDF p. 16). |
| M1 | No | 0 | Sin cifra propia de energía (PDF pp. 15–18): las Ecs. (5) y (7) son definiciones tomadas de la literatura, no fuentes de una cifra. |
| M2 | No | 0 | Sin cifra propia de energía (regla del bloque). |
| M3 | No | 0 | Sin cifra propia de energía (regla del bloque). |
| M4 | No | 0 | Sin cifra propia de energía (regla del bloque). |
| M5 | No | 0 | No hay cifra de energía, potencia o carbono (PDF pp. 1–18). |
| M6 | No | 0 | Sin cifra propia de energía (regla del bloque); la reducción de energía y CO2 del resumen no tiene datos. |
| M7 | No | 0 | «Data Availability Statement: Not applicable» (PDF p. 18); no enlaza código ni simulador. |

**Rigor (G + tipo):** 0,40 (4,0 / 10)
**Metrología (M):** 0,00 (0,0 / 7)
**Global:** 0,24 (4,0 / 17) → banda baja

**Observaciones:**

Valores menores elegidos por duda (regla 3): ninguno.

Lecturas anotadas (no son dudas de valor):

- P5 se trata como NA porque la comparación es simulada, como en las demás fichas del lote; si se aplicara, sería No y el global quedaría en 4,0/18 = 0,22, banda baja.
- La decisión de elegibilidad lo mantiene como incluido por E4.3(b) (táctica operacional: consolidación y apagado de microservicios con la energía como objetivo), con la salvedad anotada en `documentacion/slr/elegibilidad/incluidos-loteB.csv`.
