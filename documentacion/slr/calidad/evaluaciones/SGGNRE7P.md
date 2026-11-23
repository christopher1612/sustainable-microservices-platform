# Calidad · `SGGNRE7P` · primera evaluación

**Estudio:** Alvarez Valera, Dalmau, Roose, Larracoechea y Herzog, 2020, *DRACeo: A smart simulator to deploy energy saving methods in microservices based networks*
**PDF leído:** adjunto `U4A5CFIU` (`SGGNRE7P.pdf`), PDF pp. 1–6 completas, versión no determinable (sin cabecera de repositorio, aviso editorial ni DOI en el PDF)
**Tipo:** P, porque el aporte es un simulador propio
**Bloque M:** aplica (el simulador calcula potencia y energía con modelos por componente)

| Ítem | Respuesta | Valor | Evidencia (PDF p. N) |
|---|---|---:|---|
| G1 | Parcial | 0,5 | «we present DRACeo: A simulator that allows facing this challenge» (PDF p. 1); «The objective here, is to validate that we can deploy any type of energy saving scheduling approach» (PDF p. 4): herramienta que permite X, sin propiedad comprobable de la validación |
| G2 | Parcial | 0,5 | (1) Despliegue de microservicios en dispositivos heterogéneos (PDF pp. 1–2); (3) 5 dispositivos y 4 microservicios con sus requisitos (PDF pp. 4–5). Falta (2): la configuración simulada está, pero no la versión del simulador ni su plataforma (PDF pp. 2–5) |
| G3 | Parcial | 0,5 | Demostración con dos algoritmos «naive», una ejecución cada uno (PDF pp. 4–5); no se puede repetir: los parámetros C, V, F, Wu y Wi no se dan y el umbral es «arbitrarily» (PDF p. 4) |
| G4 | Parcial | 0,5 | Las comparaciones entre los dos enfoques salen de cifras impresas (20,5 s = 64,3 − 43,8; 3900 MB = 7400 − 3500; 0,00341793 kWh = 0,0036 − 0,00018207, PDF pp. 5–6), pero la generalización «with a greater number of nodes and microservices, the former will offer more stable computational behavior» (PDF p. 6) se apoya solo en argumentación |
| G5 | No | 0 | Secciones III–V revisadas (PDF pp. 2–6): no hay limitaciones ni amenazas; solo trabajo futuro sobre escalabilidad (PDF p. 6) |
| G6 | Sí | 1 | El resumen afirma «to demonstrate the effectiveness of DRACeo» (PDF p. 1); el cuerpo define esa eficacia como «validate that we can deploy any type of energy saving scheduling approach and then, perform its analysis» y la muestra con dos enfoques (PDF pp. 4–6). Las cifras de la p. 5 no aparecen en el resumen |
| P1 | Sí | 1 | Entidades, operaciones, heurísticas de QoS (Ecs. 1–4) y modelos de energía (Ecs. 5–6) con entradas (capacidades de dispositivo, requisitos de microservicio), salidas (tiempo, operaciones, datos, energía, carga) y supuestos («assuming that M is the only current process in the device») (PDF pp. 2–4) |
| P2 | Parcial | 0,5 | Herramienta de evaluación ejecutada sin contrastar sus salidas con una referencia independiente (PDF pp. 4–6) |
| P3 | No | 0 | No compara con otro simulador; la comparación es entre dos algoritmos dentro de DRACeo (PDF pp. 5–6) |
| P4 | No | 0 | Simulación sin los valores de los parámetros del modelo de energía: «the user must specify C, V and F» (PDF p. 4); Wu y Wi sin valores |
| P5 | NA | — | La validación es una demostración: los dos enfoques corren sobre redes y aplicaciones distintas (Figs. 1 y 3, PDF pp. 4–5), sin control experimental |
| M1 | Parcial | 0,5 | Modelo nombrado (P = CV²F; modelo lineal de NIC y disco) y alcance (dispositivo, microservicio, red) (PDF p. 4), sin valores de parámetros; además llama «measurement» a un cálculo (PDF p. 4) |
| M2 | No | 0 | Una sola ejecución por enfoque; no se declara determinista ni se informan semillas (PDF pp. 4–6) |
| M3 | Parcial | 0,5 | Carga simulada con requisitos de cada microservicio y duración de la ejecución (43,8 s y 64,3 s) (PDF pp. 4–5), sin perfil temporal de peticiones |
| M4 | Parcial | 0,5 | El modelo declara un consumo en reposo (Wi) para NIC y disco (PDF p. 4), sin valores ni justificación de esos valores |
| M5 | No | 0 | «lowest possible consumption (i.e. 97,8 watts)» y «the lowest possible energy use (159,8 watts)» (PDF p. 5): vatios por energía |
| M6 | No | 0 | Las diferencias entre enfoques (PDF pp. 5–6) son solo diferencias de cifras de una ejecución |
| M7 | No | 0 | Sin enlace a código, datos ni simulador (PDF pp. 1–6) |

**Rigor (G + tipo):** 0,45 (4,5 / 10)
**Metrología (M):** 0,21 (1,5 / 7)
**Global:** 0,35 (6,0 / 17) → banda baja

**Observaciones:**

- G6: se lee la afirmación de eficacia en el sentido que el propio cuerpo le da (p. 4); que el simulador no contraste sus salidas se juzga en P2 (regla 5). Con la lectura estricta («effectiveness» de un simulador exige contraste), G6 = No y global 5,0/17 = 0,29 → baja. El mismo criterio se aplica a `WYX84M93`.
- G2: la versión del simulador se exige como parte del entorno en un simulador (sección 5.1); se cuenta como elemento faltante.
- P5: se trata como NA porque la comparación entre enfoques no cumple la definición de control experimental (misma carga, mismo entorno, repeticiones). Con P5 = 0, global 6,0/18 = 0,33 → baja.
- CE7 con `2ELB7TYN` (PISCO, 2022): ver la nota en `documentacion/slr/elegibilidad/incluidos-loteC.csv`. Este informe es el más completo de los dos.

## Normalización del 2026-11-14

Sección añadida después de la evaluación, al normalizar la aplicación del instrumento entre lotes (`../reglasDeAplicacion.md`). La tabla de ítems de arriba y su puntuación son el resultado original y no se modifican; aquí se da el resultado normalizado. Se informan siempre los dos.

| Ítem | Original | Normalizado | Regla | Evidencia o motivo |
|---|---|---|---|---|
| G6 | Sí | No | R5 | «to demonstrate the effectiveness of DRACeo» (PDF p. 1) es una afirmación de eficacia de un simulador; el cuerpo muestra que ejecuta dos enfoques, sin contrastar sus salidas con una referencia (PDF pp. 4–6) |

**Rigor normalizado:** 0,35 (3,5 / 10)
**Metrología normalizada:** 0,21 (1,5 / 7)
**Global normalizado:** 0,29 (5,0 / 17) → banda baja (original: 0,35, banda baja)
