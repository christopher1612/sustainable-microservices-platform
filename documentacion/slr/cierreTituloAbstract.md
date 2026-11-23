# Cierre del cribado de título y abstract

**Corpus:** 273 registros de `01-identificacion-scopus`.  
**Fecha de cierre:** 2026-10-18.  
**Reglas:** las confirmadas por los autores y aplicadas con corrección de la dirección en cada ola.

Un incluido de esta etapa pasa a texto completo. Todavía no entra a la matriz de extracción. No se descargaron PDF.

## Conteo

| Conjunto | Registros | A texto completo | Excluidos | Frontera |
|---|---:|---:|---:|---:|
| Muestra de calibración | 30 | 14 | 15 | 1 |
| Ola 1A | 40 | 14 | 26 | 0 |
| Ola 1B | 40 | 17 | 23 | 0 |
| Ola 2A | 40 | 16 | 24 | 0 |
| Ola 2B | 40 | 21 | 19 | 0 |
| Ola 3A | 42 | 18 | 24 | 0 |
| Ola 3B | 41 | 17 | 24 | 0 |
| **Total** | **273** | **117** | **155** | **1** |

117 + 155 + 1 = 273. La frontera es C03, `44ALZ2L7`, y también pasa a texto completo. El conjunto para la siguiente etapa es **118**.

## Qué no significa este número

118 no son 118 reglas ni 118 refactorizaciones. La mayoría de las inclusiones son tácticas operacionales: placement, réplicas, autoscaling, DVFS como política y scheduling. Eso alimenta la capa complementaria y la RQ2. No alimenta el catálogo de 5 a 7 reglas.

El núcleo para leer primero es más chico: arquitectónicas, mixtas, medición, revisión y plataforma. Ahí están, entre otros, O'Dea (`7FIVZKAA`), Xiao, Gao y Bogner (`PADJYJWH`), la migración monolito-microservicios (`VYPWIQ5W`), Malavolta y Sock Shop (`UEGZCAUF`), Kepler (`BQVSGLUX`), ENRICO (`JHZL6V2N`) y la comparación gRPC/MQTT (`A6UDCVFI`).

## Siguiente etapa

La lista con clase corregida está en `documentacion/slr/listaMaestra118.md`. El texto completo empieza por el lote 1, 21 estudios. El lote 3, operacional, no se lee todavía.
