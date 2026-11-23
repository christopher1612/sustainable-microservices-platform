# Calidad · `T7P48XJA` · primera evaluación

**Estudio:** Brondolin y Santambrogio, 2020, *A Black-box Monitoring Approach to Measure Microservices Runtime Performance*
**PDF leído:** adjunto `R62IX52E` (`T7P48XJA.pdf`), PDF pp. 1–24 (pp. 24–26, referencias), versión publicada (ACM TACO 17(4), doi:10.1145/3418899, PDF p. 1)
**Tipo:** P, porque el aporte es una herramienta propia de monitorización (agente eBPF y sistema de recogida) con atribución de potencia por hilo, contenedor y pod; su validación incluye experimentos comparativos, por lo que puntúa P5
**Bloque M:** aplica (potencia de RAPL atribuida por contenedor)

| Ítem | Respuesta | Valor | Evidencia (PDF p. N) |
|---|---|---:|---|
| G1 | Sí | 1 | Propiedades comprobables declaradas: «we demonstrate how the proposed methodology generates less overhead on the monitored benchmarks w.r.t. similar approaches in the state-of-the-art. At the same time, we are able to guarantee a reasonable accuracy» (PDF p. 2) |
| G2 | Sí | 1 | (1) DeathStarBench (social-network, media-microsvc) y NPB (PDF pp. 14–15); (2) dos Dell PowerEdge R720xd con 2× Xeon E5-2680, 380 GB, Ubuntu 16.04 con kernel 4.15, Docker 18.06.2, Kubernetes 1.17.3 (PDF p. 14); (3) 21, 5 y 27 pods y tasas de 250 a 8000 peticiones por segundo (Tabla 1, PDF p. 15) |
| G3 | Parcial | 0,5 | Exactitud contra patrones de referencia (perf, time, wrk2) con 20 o 30 corridas y sobrecoste frente a Weave Scope y Sysdig (PDF pp. 15–22) responden a casi todos los objetivos, pero no a la exactitud de la potencia atribuida: «a golden standard for power attribution in case of workloads co-location does not exist ... formal correctness cannot be verified» (PDF p. 17) |
| G4 | Sí | 1 | Exactitud (Figs. 8–11, PDF pp. 16–19), sobrecoste (Figs. 12–15, PDF pp. 20–22) y estudio de caso (Tabla 4, Fig. 16, PDF pp. 22–23) se apoyan en datos; la potencia se presenta con cautela («reasonable results», PDF p. 17) y la conclusión dice «reasonably accurate w.r.t. its goal» (PDF p. 24) |
| G5 | Parcial | 0,5 | Limitaciones mencionadas de pasada dentro de los resultados: sin patrón de referencia para la potencia (PDF p. 17), percentil 99 poco fiable con carga alta (PDF p. 18), NPB poco representativo de microservicios (PDF p. 15), clúster pequeño (PDF p. 20); no hay sección ni párrafo de amenazas |
| G6 | No | 0 | El resumen afirma que el enfoque «generates less overhead w.r.t. black-box approaches available in the state-of-the-art» (PDF p. 1), pero Weave Scope tiene menos sobrecoste con compose post (PDF p. 20) y con read home timeline «Sysdig cloud was able to outperform it in all cases for all configurations» (PDF pp. 20–21); y afirma «fine-grain accurate metrics» cuando la exactitud de la potencia no se puede verificar (PDF p. 17) |
| P1 | Sí | 1 | Diseño del agente eBPF y del backend, Ecs. 1–2 de atribución con el supuesto HTr = 1,1 para Sandy e Ivy Bridge, flujo de eventos y métricas de red (PDF pp. 5–13) |
| P2 | Parcial | 0,5 | Herramienta de evaluación contrastada con referencias independientes para contadores, tiempo, CPU y red (perf, time, wrk2, PDF pp. 15–19), pero no para la potencia, que solo se comprueba por plausibilidad (potencia escalada, Tabla 3, PDF p. 17) |
| P3 | Sí | 1 | Comparación del sobrecoste con otras herramientas (Weave Scope y Sysdig cloud), justificadas (PDF pp. 19–22) |
| P4 | Sí | 1 | Clúster físico de dos servidores con DeathStarBench (PDF pp. 14–15) |
| P5 | No | 0 | No se informa ningún control de E3; fijar cada pod a una máquina «to avoid too much noise» (PDF p. 20) y fijar hilos a núcleos disjuntos (PDF p. 17) no son orden, calentamiento, enfriamiento, aislamiento de procesos ajenos ni máquina dedicada |
| M1 | Sí | 1 | RAPL, dominio *core* por socket (Ec. 2, PDF p. 7), atribuido por hilo y agregado por contenedor y pod (PDF pp. 2, 6–7); tratado como medición («the power consumption measured with RAPL», PDF p. 7) |
| M2 | Sí | 1 | IC del 95 % por configuración de tiempo, energía y potencia (Tabla 3, PDF p. 17) con 20 corridas por experimento (PDF p. 16) |
| M3 | Sí | 1 | wrk2 con tasas por nivel y 120 s (Tabla 1, PDF p. 15); NPB tamaño C con 40 o 10 hilos (PDF pp. 16–17); 10 000 peticiones por segundo con 60 conexiones en el estudio de caso (PDF p. 21) |
| M4 | No | 0 | No se mide ni se descuenta el reposo y no se describen medidas de aislamiento (PDF pp. 14–17); la «isolation» de la Tabla 3 es ejecutar cada NPB sin el otro, no una línea base |
| M5 | Sí | 1 | J y W usados correctamente, con la unidad de trabajo escrita: ejecución de EP o MG (Tabla 3, PDF p. 17) |
| M6 | Parcial | 0,5 | La diferencia de sobrecoste del resumen y la conclusión se apoya en IC del 95 % (Figs. 12–15, PDF pp. 20–22), sin prueba ni tamaño de efecto |
| M7 | Sí | 1 | `https://github.com/necst/DEEP-mon` (PDF p. 24) |

**Rigor (G + tipo):** 0,68 (7,5 / 11)
**Metrología (M):** 0,79 (5,5 / 7)
**Global:** 0,72 (13,0 / 18) → banda media

**Observaciones:**

- G6 (valor menor No; alternativo Parcial, si «black-box approaches» se lee como las de métricas comparables, es decir, Sysdig): global 13,5/18 = 0,75 → alta.
- P2 (valor menor Parcial; alternativo Sí, si basta con contrastar las métricas de rendimiento): global 13,5/18 = 0,75 → alta.
- G3 (valor menor Parcial; alternativo Sí): global 13,5/18 = 0,75 → alta. Cualquiera de las tres alternativas lleva la banda a alta: se señala para la conciliación.
- La validación de la potencia usa NPB, no microservicios (PDF pp. 15–17); la potencia por pod de la Tabla 4 (PDF p. 22) es una sola observación ilustrativa.
- Es el primario S1 de la revisión `YIT7ZVC9` (de este lote).

## Normalización del 2026-11-14

Sección añadida después de la evaluación, al normalizar la aplicación del instrumento entre lotes (`../reglasDeAplicacion.md`). La tabla de ítems de arriba y su puntuación son el resultado original y no se modifican; aquí se da el resultado normalizado. Se informan siempre los dos.

| Ítem | Original | Normalizado | Regla | Evidencia o motivo |
|---|---|---|---|---|
| M6 | Parcial | NA | R4 | El sobrecoste del resumen y la conclusión es aumento de latencia («The overhead is computed as the increase in latency», PDF p. 20; PDF pp. 1, 24); no se afirma ninguna diferencia de energía o potencia entre condiciones |

**Rigor normalizado:** 0,68 (7,5 / 11)
**Metrología normalizada:** 0,83 (5,0 / 6)
**Global normalizado:** 0,74 (12,5 / 17) → banda media (original: 0,72, banda media)
