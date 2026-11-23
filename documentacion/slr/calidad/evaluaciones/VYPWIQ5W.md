# Calidad · `VYPWIQ5W` · primera evaluación

**Estudio:** Berry, Castelltort, Lange, Teriihoania, Tibermacine y Trubiani, 2024, *Is it Worth Migrating a Monolith to Microservices? An Experience Report on Performance, Availability and Energy Usage*
**PDF leído:** adjunto `8GRKVKIS` (`VYPWIQ5W.pdf`), PDF pp. 1–11 (referencias omitidas), versión no determinable (sin cabecera de repositorio, aviso editorial ni DOI en el PDF)
**Tipo:** E, porque compara configuraciones del monolito y de la versión de microservicios con la misma carga, en un servidor dedicado y con 10 corridas por prueba (control experimental); la etiqueta «experience report» no decide el tipo y la versión migrada de un sistema concreto no es artefacto propio
**Bloque M:** aplica (energía del servidor medida con un vatímetro)

| Ítem | Respuesta | Valor | Evidencia (PDF p. N) |
|---|---|---:|---|
| G1 | Sí | 1 | PDF p. 2: RQ1 (extraer la tarea más costosa en un microservicio frente al monolito y sus réplicas), RQ2 (número de réplicas en la versión MSA) y RQ3 («How resource (system and energy) usage evolves throughout application configurations?») |
| G2 | Sí | 1 | (1) Aplicación web de autoevaluación de ejercicios Unix (PDF pp. 1–3); (2) Intel Core i9-10920X, 12 núcleos, 128 GB, Debian 12, Docker 20.10.24 (PDF p. 4); (3) hasta 200 usuarios virtuales por segundo y configuraciones de 1 a 12 réplicas (PDF pp. 4–5) |
| G3 | Parcial | 0,5 | El protocolo de carga es reproducible para RQ1 y RQ2 (escenario de 10 peticiones, rampa, 10 corridas, pausas, PDF pp. 4–5), pero RQ3 se responde con un vatímetro sin modelo ni procedimiento (qué intervalo cubre cada cifra) (PDF pp. 5, 8) |
| G4 | No | 0 | El cuerpo se contradice en un hallazgo de RQ3: «In terms of memory usage, the MS version outperforms the monolith. They require close memory quantities for a few replicas» (PDF p. 9), pero la Tabla III da 0,99 % (Naked MON) frente a 1,87 % (MSA 1-1) y 1,34 % (MON × 8) frente a 1,38 % (MSA 1-4) (PDF p. 8) |
| G5 | Sí | 1 | §V-D con validez de constructo, externa, interna y de conclusión (PDF p. 9) |
| G6 | Parcial | 0,5 | Las cifras de energía del resumen coinciden con la Tabla III (MSA consume más sin réplicas, 70 frente a 60; menos al escalar, 77 frente a 82 y 80 frente a 86, PDF p. 8), pero «when scaling up, the MSA version is more efficient than the replicated monolith in terms of memory usage» (PDF p. 1) solo se cumple en el par de máxima réplica (1,07 % frente a 1,76 %), no en el intermedio (1,38 % frente a 1,34 %) |
| E1 | Sí | 1 | VI: arquitectura (monolito, MSA) y número de réplicas por componente con niveles (PDF p. 5 §IV-D); VD: RAC, FR, EFR, Apdex, rendimiento, CPU, memoria, energía (PDF p. 5) |
| E2 | Sí | 1 | El monolito original (Naked MON) es la versión de referencia frente a la que se comparan la versión migrada y las réplicas (PDF pp. 3, 5–6) |
| E3 | Sí | 1 | Servidor dedicado y máquina de carga aparte (PDF p. 4); pausas de 30 s entre corridas y arranque solo en estado estable (PDF p. 4); sin procesos extra ni conexiones SSH (PDF p. 9) |
| E4 | Parcial | 0,5 | Aplicación propia justificada por ser un sistema en producción (PDF pp. 1, 9), con el código en `https://github.com/orgs/ShellOnYou/repositories` (PDF p. 3) pero sin versión, etiqueta ni commit |
| M1 | Parcial | 0,5 | «a physical power meter, which instruments the server that runs the application» (PDF p. 5): fuente solo por su clase, sin modelo; alcance (servidor) y tratamiento (medición) sí declarados |
| M2 | Parcial | 0,5 | 10 corridas por prueba (PDF p. 4), pero la Tabla III da un solo valor por configuración y se informan medias («we reported the obtained average values», PDF p. 9) |
| M3 | Sí | 1 | Gatling, escenario R de 10 peticiones, rampa de 1 a 200 usuarios por segundo en 60 s y 60 s sostenidos (PDF p. 4) |
| M4 | Sí | 1 | Aislamiento con más de dos medidas concretas: servidor dedicado (PDF p. 4), «no extra process runs on the server and no SSH (or any kind of) connection was established» (PDF p. 9) |
| M5 | No | 0 | «Energy usage (w/h)» (Tabla III, PDF p. 8) y «82 vs 77 w/h» (PDF p. 9): unidad mal usada, ejemplo literal de No |
| M6 | No | 0 | Las diferencias de energía y memoria del resumen y la conclusión se apoyan solo en medias y porcentajes (PDF pp. 8–10) |
| M7 | Sí | 1 | Código en `https://github.com/orgs/ShellOnYou/repositories` (PDF p. 3) y resultados en `https://github.com/ShellOnYou/SOY loadTests` (PDF p. 5) |

**Rigor (G + tipo):** 0,75 (7,5 / 10)
**Metrología (M):** 0,57 (4,0 / 7)
**Global:** 0,68 (11,5 / 17) → banda media

**Observaciones:**

- G3 (valor menor Parcial; alternativo Sí): global 12,0/17 = 0,71 → media.
- G4 (valor menor No; alternativo Parcial, si la contradicción de memoria se considera de cifra y no de hallazgo): global 12,0/17 = 0,71 → media.
- G6 (valor menor Parcial; alternativo Sí, si «when scaling up» se lee como la configuración de máxima réplica): global 12,0/17 = 0,71 → media.
- Con las tres alternativas a la vez, global 13,0/17 = 0,76 → alta: la banda depende de cómo se concilien G3, G4 y G6 juntas, no de ninguna por separado.
- El resumen dice que MSA-2-4-4 alcanza el óptimo «with fewer replicates than the monolith» (PDF p. 1); suma 10 instancias frente a las 8 de MON × 8, que ya da RAC del 100 % y Apdex 0,98 (PDF p. 6). Depende de qué se llame óptimo; no se puntúa aparte.
