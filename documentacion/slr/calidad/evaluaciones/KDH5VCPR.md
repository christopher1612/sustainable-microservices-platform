# Calidad · `KDH5VCPR` · primera evaluación

**Estudio:** du Plessis y Correia, 2021. *A Comparative Study of Software Architectures in Constrained Device IoT Deployments.* IEEE IoTaIS 2021.
**PDF leído:** adjunto `X48WWNK9` (`KDH5VCPR.pdf`), PDF pp. 1–7, versión publicada (cabecera IEEE con DOI 10.1109/IoTaIS53735.2021.9628703, PDF p. 1; copia descargada de IEEE Xplore)
**Tipo:** E, porque compara dos arquitecturas (microservicios y monolito) en tres lenguajes en el mismo dispositivo, con diez repeticiones y reinicio previo (PDF pp. 3–4); las seis aplicaciones son variantes construidas como tratamiento, no un artefacto propio.
**Bloque M:** aplica: informa potencia propia medida en W (Tablas I–II, PDF pp. 4–5).

| Ítem | Respuesta | Valor | Evidencia (PDF p. N) |
|---|---|---:|---|
| G1 | Sí | 1 | «This study aimed to compare the power consumption, runtime performance and memory consumption of two software architectures: microservices and monolithic» (PDF p. 1). |
| G2 | Parcial | 0,5 | Sistema: aplicación IoT con LED, sensor de temperatura y humedad y PIR; cuatro microservicios sobre MQTT (PDF p. 3). Escala: cuatro servicios (PDF p. 3). Entorno: «Raspberry Pi 4 with 4GB RAM», MacBook Pro con el broker Mosquitto (PDF p. 3), sin sistema operativo ni versiones de los lenguajes o del broker. Elemento (2) incompleto. |
| G3 | Parcial | 0,5 | El diseño 2 × 3 con diez repeticiones (PDF pp. 3–4) responde al objetivo. No es repetible con el texto: no describe qué hace cada programa ni durante cuánto (lecturas, frecuencia, fin de la ejecución), no da versiones ni enlaza el código, y la descripción de las repeticiones es ambigua («collected six times, twice for each of the three languages. Additionally, each dataset was collected 10 times», PDF p. 3). |
| G4 | Parcial | 0,5 | Las diferencias por arquitectura se apoyan en las Tablas I–VI (PDF pp. 4–6; el 14,9 %, el 3,0 % y el 37,1 % salen como media de las diferencias relativas a microservicios). La afirmación de que «It is quite likely, however, that the microservices architecture could outperform the monolithic architecture with larger-scale applications» (PDF p. 7) se apoya solo en argumentación. |
| G5 | Parcial | 0,5 | Limitaciones de pasada: la potencia incluye la del dispositivo en reposo (PDF p. 4); la diferencia de Python «further research would be needed to make any conclusions» (PDF p. 5); solo aplicaciones pequeñas (PDF p. 7). Sin sección ni párrafo de amenazas. |
| G6 | Sí | 1 | «for small-scale applications, the monolithic architecture performed better across most metrics» (PDF p. 1) coincide con la conclusión y las tablas (PDF pp. 4–7). |
| E1 | Sí | 1 | Factores con niveles: arquitectura (microservicios, monolito) y lenguaje (Go, Python, C++); dependientes: potencia máxima, potencia total, tiempo, RSS máximo y total, CPU (PDF pp. 3–4). |
| E2 | Parcial | 0,5 | Se comparan las dos arquitecturas entre sí; el monolito se describe como «the traditional approach» (PDF p. 2), pero no se declara como condición de referencia del experimento (PDF pp. 3–6). |
| E3 | Sí | 1 | «all background processes were shut off» (PDF p. 1); «The Raspberry Pi was rebooted and then allowed 1 minute to reach stable condition» (PDF p. 4). |
| E4 | No | 0 | Seis aplicaciones propias sin nombre, versión ni justificación de su representatividad (PDF p. 3). |
| M1 | Parcial | 0,5 | Fuente por su clase: «Type C USB Tester DC Digital Voltmeter and Ammeter» (PDF p. 3), sin modelo; alcance: el dispositivo entero («include the power required to operate the device», PDF p. 4); medición («taken using hardware to ensure accuracy», PDF p. 3). |
| M2 | Parcial | 0,5 | Diez repeticiones por condición (PDF p. 4); se informan media y mediana (Tablas I–II, PDF pp. 4–5), sin desviación, cuartiles ni barras de error (Figs. 4–5). |
| M3 | No | 0 | §III (PDF pp. 3–4): los programas se ejecutan hasta terminar, pero no se describe la carga (número de lecturas, frecuencia, mensajes MQTT ni duración prevista). |
| M4 | Parcial | 0,5 | Reposo observado sin cifra propia: «the idle power consumption of a Raspberry Pi 4 is typically just over 3 Watts. However, the idle power consumption was near-identical for each run» (PDF p. 4). Aislamiento: procesos de fondo detenidos (PDF p. 1). |
| M5 | Parcial | 0,5 | W para la potencia máxima y para la potencia media calculada a partir de la carga en mAh y el tiempo (PDF pp. 3–4; Tablas I–II). La unidad funcional (una ejecución del programa) solo se infiere. |
| M6 | No | 0 | Las diferencias del resumen y la conclusión (14,9 %, 3,0 %; PDF pp. 1, 6–7) son porcentajes entre medias. |
| M7 | No | 0 | PDF pp. 1–7: no enlaza código ni datos. |

**Rigor (G + tipo):** 0,65 (6,5 / 10)
**Metrología (M):** 0,29 (2,0 / 7)
**Global:** 0,50 (8,5 / 17) → banda media

**Observaciones:**

Valores menores elegidos por duda (regla 3):

- G2: hardware nombrado sin sistema operativo ni versiones de lenguajes o broker; el elemento (2) se trata como ausente. Valor alternativo Sí: global 9,0/17 = 0,53, banda media.
- E2: el monolito como «traditional approach» (PDF p. 2) podría leerse como referencia declarada. Valor alternativo Sí: global 9,0/17 = 0,53, banda media.

Lecturas anotadas (no son dudas de valor):

- M5: el estudio llama «total power consumption (over the entire runtime)» a una potencia media en W (PDF pp. 3–4). Se juzga la unidad respecto de lo que se calcula, como en otras fichas del lote, y la unidad es correcta. Con la lectura estricta (W para una magnitud llamada total, No): global 8,0/17 = 0,47, **banda baja**. La banda media de este estudio depende de esta lectura y queda en el umbral; conviene llevarlo al análisis de sensibilidad.
- Para la síntesis: comparar potencia media sin tiempo de ejecución oculta la energía; con los valores impresos, el monolito de Python gasta más energía que su versión en microservicios (3,49 W × 621,47 s frente a 3,74 W × 380,77 s, Tablas II–III, PDF p. 5), cosa que el estudio no calcula.
