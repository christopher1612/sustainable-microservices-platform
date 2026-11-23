# Calidad · `PADJYJWH` · primera evaluación

**Estudio:** Xiao, Gao y Bogner, 2025. *On the Effectiveness of Microservices Tactics and Patterns to Reduce Energy Consumption: An Experimental Study on Trade-Offs.* ICSA 2025.
**PDF leído:** adjunto `UV2C9QG6` (`PADJYJWH.pdf`), PDF pp. 1–12, versión preprint (arXiv 2501.14402v3; Zotero registra DOI 10.1109/ICSA65012.2025.00025, que el PDF no imprime)
**Tipo:** E, porque compara tres tácticas y tres patrones con una línea base sin modificar, con tres niveles de carga, 30 repeticiones y orden aleatorio (PDF pp. 3–5); el orquestador Midori es una herramienta auxiliar, no el aporte.
**Bloque M:** aplica: informa energía propia en J (Fig. 3, Tabla II; PDF pp. 5–6).

| Ítem | Respuesta | Valor | Evidencia (PDF p. N) |
|---|---|---:|---|
| G1 | Sí | 1 | Objetivo, RQ1 y RQ2 e hipótesis nulas explícitas (PDF pp. 1–2, 5). |
| G2 | Parcial | 0,5 | Sistema: Online Boutique, diez servicios en cinco lenguajes (Tabla I, PDF pp. 3–4). Escala: 60, 120 y 180 usuarios (PDF p. 4). Entorno: clúster del Green Lab con «Intel Xeon Silver 4208 CPU @ 2.10 GHz and 395 GB of RAM», Kubernetes, Istio y kube-proxy (PDF pp. 3–4), sin versión del sistema operativo ni de Kubernetes, Istio o Scaphandre. Elemento (2) incompleto. |
| G3 | Sí | 1 | Factorial 7 × 3 con 30 repeticiones en secuencias aleatorias, pruebas t con Holm-Bonferroni y Cohen's d, y Sigrid para la mantenibilidad (PDF pp. 4–5); artefactos en Zenodo (PDF pp. 2, 10). Responde RQ1 y RQ2 y se puede repetir. |
| G4 | Parcial | 0,5 | Los hallazgos remiten a las Tablas II–VI (PDF pp. 6–9). La discusión se contradice con los resultados en una cifra que no cambia la conclusión: dice que T3 «consistently improved both quality attributes for all load levels… the response time improvement was the largest for low loads» (PDF p. 9), y la Tabla III da para T3 con carga baja un aumento del tiempo de respuesta de 25,9 % (d = 1,679, PDF p. 7), como el propio §IV-B reconoce (PDF p. 6). La conclusión de que hay técnicas que ahorran energía sin perder rendimiento sigue en pie con P3. |
| G5 | Sí | 1 | §VI «Threats to Validity» con validez de constructo, interna y externa (PDF p. 10). |
| G6 | Parcial | 0,5 | Coinciden «up to 5.6%» (T3, carga media, Tabla II, PDF p. 6) y «up to 25.9%» (T3, carga baja, Tabla III, PDF p. 7). No coinciden: «decreased it by up to 72.5%» (PDF p. 1), cuando la Tabla III da −81,5 % para P3 con carga media (PDF p. 8); y «Two techniques increased the throughput, by 1.9% and 34.0%» (PDF p. 1), cuando la Tabla IV da aumentos significativos para tres (T3, 1,9 % y 2,6 %; P1, 1,1 %; P3, 1,1 %, 13,1 % y 34,0 %; PDF p. 8). Discrepancias de valor y de conteo que no cambian la conclusión. |
| E1 | Sí | 1 | Independientes con niveles: técnica (línea base, T1–T3, P1–P3) y carga (baja, media, alta); dependientes: energía en J, tiempo de respuesta, throughput y cinco subcaracterísticas de mantenibilidad (PDF pp. 4–5). |
| E2 | Sí | 1 | «compare measurements to an unoptimized baseline» (PDF p. 2); «In addition to the baseline without any modifications» (PDF p. 4). |
| E3 | Sí | 1 | Orden aleatorio («executing a randomized sequence of the 21 configurations 30 times»), enfriamiento («a resting time of 1 minute so that the machine could cool down») y procesos innecesarios apagados (PDF p. 5). |
| E4 | Parcial | 0,5 | Online Boutique nombrado y justificado con criterios (mantenido, popular, ejecutable en local, diverso, de 5 a 20 servicios; PDF p. 3), sin versión: solo el enlace a GitHub (nota 7, PDF p. 3). |
| M1 | Parcial | 0,5 | Scaphandre sobre RAPL, que cubre «CPUs and DRAM» (PDF p. 4), tratado como medición. No dice qué abarca la cifra: nodo, conjunto de nodos o pods; la explicación de T1 sugiere que suma varios nodos («the additional nodes increased the overall energy consumption», PDF p. 9), pero no se declara. |
| M2 | Sí | 1 | 30 repeticiones por configuración (PDF p. 5) y cajas por técnica y carga (Fig. 3, PDF p. 6). |
| M3 | Sí | 1 | Locust con límite de 60, 120 o 180 usuarios, rampa de 30 s a tasa constante y 30 s estables, ensayos de 60 s analizados en los últimos 30 s (PDF pp. 4–5; Fig. 2). |
| M4 | Sí | 1 | Dos medidas de aislamiento: procesos innecesarios apagados (PDF p. 5) y máquinas del Green Lab reservadas («they were not using the same machines due to a shared calendar system», PDF p. 10). |
| M5 | Sí | 1 | J con la ventana escrita junto a la cifra: «The median values for the measured 1-second intervals of all treatments are in the range of 21 to 23 J» (PDF p. 5). |
| M6 | Parcial | 0,5 | Cada diferencia frente a la línea base tiene prueba t corregida y Cohen's d (Tablas II–IV, PDF pp. 6–8). La afirmación del resumen de que «Request load moderated the effectiveness of reducing energy consumption» (PDF p. 1) se apoya en el patrón de significancias por nivel de carga, sin prueba de interacción. |
| M7 | Sí | 1 | https://doi.org/10.5281/zenodo.12730144 (PDF pp. 2, 10). |

**Rigor (G + tipo):** 0,80 (8,0 / 10)
**Metrología (M):** 0,86 (6,0 / 7)
**Global:** 0,82 (14,0 / 17) → banda alta

**Observaciones:**

Valores menores elegidos por duda (regla 3):

- M6: las pruebas por nivel de carga podrían bastar para la afirmación de moderación. Valor alternativo Sí: global 14,5/17 = 0,85, banda alta.
- G2: entorno con hardware y plataformas nombradas, sin versiones. Valor alternativo Sí: global 14,5/17 = 0,85, banda alta.

Lecturas anotadas (no son dudas de valor):

- G4: si la afirmación sobre T3 se tomara como un hallazgo contradicho, G4 sería No: global 13,5/17 = 0,79, banda alta. Se juzga como cifra porque el hallazgo del resumen y la conclusión no depende de T3.
- M4: los propios autores reconocen que «the simultaneous operations in the cluster could also have slightly impacted power or performance measurements» (PDF p. 10).
- Ninguna alternativa cambia la banda.

## Conciliación del 2026-11-18

Sección añadida después de la conciliación de la primera y la segunda evaluación (`../conciliacion.md`, instrumento §6.4). La tabla de ítems de arriba y su puntuación son el resultado de la primera evaluación tal como se escribió y no se modifican. Aquí van solo los ítems en los que el valor conciliado difiere del de esta ficha; las entradas en las que se mantuvo el de esta ficha están en `../conciliacion.md`. La puntuación conciliada es la definitiva y la que usa la síntesis.

| Ítem | Primera | Segunda | Conciliado | Motivo |
|---|---|---|---|---|
| G4 | Parcial | No | No | El signo del efecto de T3 en carga baja se contradice: los resultados dan un aumento significativo del tiempo de respuesta (+25,9 %, PDF pp. 6–7) y la discusión dice que T3 mejoró los dos atributos en todas las cargas, con la mayor mejora en carga baja (PDF p. 9): contradicción en un hallazgo; conciliación, entrada 13 |

**Rigor conciliado:** 0,75 (7,5 / 10)
**Metrología conciliada:** 0,86 (6,0 / 7)
**Global conciliado:** 0,79 (13,5 / 17) → banda alta (antes: 0,82, banda alta)
