# Verificación del mecanismo de R3

2026-11-07. Verificación de mecanismo, no el caso de estudio. Sin energía. Protocolo: `protocoloCoberturaR1R4.md`, sección «Sensibilidad de R3».

## Por qué hace falta

En Sock Shop, R3 no dispara: ninguna arista de E llama durante el silencio (`coberturaR1R4.md`). Además, E solo contiene aristas trazadas desde `orders`. El front-end Node no emite trazas, así que un sondeo originado en él no sería visible para R3.

## Componente

`plataforma/refactor/r3/sondeo.py` (imagen `tesis-sondeo:1.0`, namespace `tesis-r3`, manifiesto `despliegue.yaml`) es un par mínimo instrumentado con Zipkin, que reporta al mismo colector que Sock Shop (`zipkin.jaeger:9411`):

- `estado`: servicio de aplicación. `GET /estado` devuelve el estado; `POST /cambios` registra una unidad de trabajo útil.
- `tablero`: consumidor del estado.
  - **sondeo:** `GET /estado` cada 1 s, haya trabajo o no.
  - **aviso:** sin temporizador. `estado` envía `POST /aviso` por cada cambio y `tablero` hace un `GET /estado` por aviso.

Cada llamada saliente es una span CLIENT con `http.url`, `http.request.size` y `http.response.size`, que el mismo lector de aristas convierte en E.

Script: `python plataforma/entorno/verificacion_r3.py ambos`. Por modo: arranque de 15 s, meseta de 60 s con un `POST /cambios` cada 0,5 s (120 cambios, desde fuera del clúster y sin traza), drenaje de 10 s y silencio de 60 s. Una sola lectura de Jaeger se parte por la hora de inicio de cada span. Celda completa: los 120 cambios en HTTP 201 y E no vacío. Spans crudas en `verificacionR3Spans.jsonl`; resultado en `verificacionR3.json`.

## Resultado

| Modo | Arista | Meseta | Silencio | Cociente | R3 |
|---|---|---|---|---|---|
| sondeo | tablero→estado | 60 | 60 | 1,00 | q = 0,25; 0,5; 1 |
| aviso | estado→tablero | 120 | 0 | 0 | no dispara |
| aviso | tablero→estado | 120 | 0 | 0 | no dispara |

- **Etiquetas:** el 100 % de las spans cliente traen ambas.
- **Drenaje:** el sondeo registró 10 llamadas, que no entran en ningún cociente; el aviso, ninguna.
- **R3:** el motor informa los tres q sin elegir uno.
- **Otras reglas:** R1, R2 y R4 no aplican en este grafo. Con el sondeo n = 1; con el aviso n = 2, pero ninguna arista supera k/n.

El aviso no reduce el tráfico bajo carga: pasa de 60 a 240 llamadas en la meseta. Lo que elimina es la actividad sin trabajo útil, que es exactamente la condición que R3 detecta.

## Desviación

La primera captura del modo aviso registró 134 llamadas `tablero→estado` en la meseta, no 120. Las 14 sobrantes eran sondeos a 1/s durante los primeros 14 s de la meseta, y ninguna pertenecía a un aviso. Las hizo el pod anterior de `tablero`, todavía en modo sondeo. Como PID 1, Python ignora SIGTERM, y Kubernetes lo mató recién al vencer el periodo de gracia de 30 s. Esa captura ya mostraba 0 llamadas en silencio, pero se descartó por contaminada. Se corrigieron dos cosas antes de recapturar ambos modos:

1. `sondeo.py` termina al recibir SIGTERM.
2. El script espera a que no quede ningún pod en terminación antes del arranque.

La tabla corresponde a la recaptura.
