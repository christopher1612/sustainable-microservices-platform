# Calidad · `SGGNRE7P` · segunda evaluación

**Estudio:** Alvarez Valera, Dalmau, Roose, Larracoechea y Herzog, 2020, «DRACeo: A smart simulator to deploy energy saving methods in microservices based networks»
**PDF leído:** adjunto `U4A5CFIU` (SGGNRE7P.pdf), pp. 1–6, versión no determinable (sin aviso editorial, DOI ni cabecera de repositorio)
**Tipo:** P, porque el aporte es un simulador propio (resumen, p. 1)
**Bloque M:** aplica, porque el simulador calcula potencia y energía con fórmulas (ecs. 5–6, p. 4)

| Ítem | Respuesta | Valor | Evidencia (PDF p. N) |
|---|---|---:|---|
| G1 | Parcial | 0,5 | Resumen (p. 1): «we present DRACeo: A simulator that allows facing this challenge»; p. 4: «The objective here, is to validate that we can deploy any type of energy saving scheduling approach». Objetivo del tipo «presentar una herramienta que permite X» |
| G2 | Parcial | 0,5 | (1) despliegue y planificación de microservicios en redes heterogéneas (pp. 1–2); (2) DRACeo sin versión y configuración simulada parcial: capacidades de dispositivos en las figs. 1 y 3 y demandas de los microservicios (pp. 4–5), sin valores de los parámetros de energía; (3) 5 dispositivos y 4 microservicios por escenario (pp. 4–5) |
| G3 | Parcial | 0,5 | §IV (pp. 4–6): dos algoritmos «naive» ejecutados como demostración; adecuado para mostrar que el simulador ejecuta algoritmos, no para su «effectiveness»; umbrales «arbitrary» y parámetros de energía no informados, no repetible |
| G4 | Parcial | 0,5 | Las cifras cuadran entre sí (64,3 − 43,8 = 20,5 s; 7400 − 3500 = 3900 MB; 0,0036 − 0,00018207 = 0,00341793 kWh; pp. 5–6), pero la generalización «with a greater number of nodes and microservices, the former will offer more stable computational behavior … the latter will offer greater diversity of solutions» (p. 6) es interpolación desde dos ejemplos, y el texto da 97,8 W y 159,8 W para los mejores despliegues (p. 5) mientras las figs. 2 y 4 marcan ≈978 y ≈1598 |
| G5 | No | 0 | pp. 1–6: sin amenazas ni limitaciones del estudio; «quite naive» se refiere al algoritmo de ejemplo (p. 5) y el trabajo futuro (p. 6) no cuenta |
| G6 | Parcial | 0,5 | Resumen (p. 1): «We tested some ideas … to demonstrate the effectiveness of DRACeo» (afirmación de eficacia); el cuerpo muestra que el simulador ejecuta dos algoritmos y produce métricas (pp. 4–6), sin contrastar su exactitud. No encaja en ninguna columna: Parcial por la regla 4 |
| P1 | Sí | 1 | Entidades (§III-A, pp. 2–3), operaciones (§III-B, pp. 3–4), fórmulas de QoS (ecs. 1–4) y de energía (ecs. 5–6) con supuestos (RAM independiente de la carga; M como único proceso), entradas (dispositivos, microservicios) y salidas (métricas, p. 4) |
| P2 | Parcial | 0,5 | Herramienta de evaluación ejecutada (pp. 4–6) sin contrastar sus salidas con una referencia independiente |
| P3 | No | 0 | No se compara con otro simulador; los simuladores relacionados (p. 2) solo se discuten |
| P4 | No | 0 | Simulación que da las demandas de los microservicios (pp. 4–5) pero no los valores de C, V, Wu ni Wi del modelo de energía; solo se citan las ecuaciones y las fuentes de su forma (p. 4) |
| P5 | NA | — | La validación no compara la propuesta con una alternativa; los dos algoritmos son ejemplos de uso del simulador |
| M1 | Parcial | 0,5 | Modelo nombrado con su forma (ecs. 5–6, p. 4) y alcance (por dispositivo y escenario, NIC, HDD y CPU), pero sin valores de parámetros; además llama medición a la salida del modelo («CPU energy measurement», p. 4) |
| M2 | No | 0 | El simulador incluye eventos aleatorios (p. 3) y no se declara determinista; cada algoritmo se ejecuta una vez (pp. 4–6) |
| M3 | Parcial | 0,5 | Carga simulada: demandas de CPU, RAM, red, disco y tamaño de cada microservicio (pp. 4–5) y duración de la corrida (43,8 y 64,3 s); sin tasa de peticiones |
| M4 | Parcial | 0,5 | Consumo en reposo de NIC y HDD declarado en el modelo (Wi, p. 4) y apoyado en la forma de trabajos citados, sin valor ni justificación de su magnitud |
| M5 | No | 0 | «lowest possible consumption (i.e. 97,8 watts)» y «the lowest possible energy use (159,8 watts)» (p. 5): W por energía; ejes de las figs. 2 y 4 sin unidad |
| M6 | No | 0 | Diferencias entre enfoques (20,5 s, 0,00341793 kWh ahorrados; pp. 5–6) con un valor por enfoque |
| M7 | No | 0 | pp. 1–6: sin enlace al simulador ni a los escenarios |

**Rigor (G + tipo):** 0,40 (4 / 10)
**Metrología (M):** 0,21 (1,5 / 7)
**Global:** 0,32 (5,5 / 17) → banda baja

**Observaciones:**
- G6: dudé entre Sí (los autores definen la eficacia como capacidad de desplegar algoritmos, y eso se muestra) y No (la eficacia de un simulador no se demuestra sin contrastarlo); se aplicó la regla 4. Con Sí, global 6/17 = 0,35, banda baja.
- G4: la discrepancia de un factor 10 entre texto y figuras (97,8 frente a ≈978) no cambia las conclusiones cualitativas.

## Normalización del 2026-11-14

Sección añadida el 2026-11-18, al adoptar los autores las reglas de aplicación (`../reglasDeAplicacion.md`, §5). La tabla de ítems de arriba y su puntuación son el resultado de la segunda evaluación tal como se escribió, sobre el que se calculó el acuerdo (`../acuerdo.md`), y no se modifican; aquí se da el resultado normalizado. Se informan siempre los dos.

| Ítem | Original | Normalizado | Regla | Evidencia o motivo |
|---|---|---|---|---|
| G6 | Parcial | No | R5 | «to demonstrate the effectiveness of DRACeo» (PDF p. 1) es una afirmación de eficacia de un simulador; el cuerpo muestra que ejecuta dos algoritmos y produce métricas, sin contrastar sus salidas con una referencia (PDF pp. 4–6) |

**Rigor normalizado:** 0,35 (3,5 / 10)
**Metrología normalizada:** 0,21 (1,5 / 7)
**Global normalizado:** 0,29 (5,0 / 17) → banda baja (original: 0,32, banda baja)
