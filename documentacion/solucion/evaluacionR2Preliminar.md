# Evaluación preliminar de R2

Recuperada del corte `fe079e5`. Campaña de treinta pedidos y cinco repeticiones. No es la matriz estacionaria de la Fase 1 (`evaluacionR2.json`).


2026-10-31. Cinco repeticiones, orden inscrito, semilla `20261028`. Las dos condiciones con Zipkin y Jaeger encendidos. Treinta pedidos creados en cada ventana. Ninguna quedó bloqueada. El registro está en `evaluacionR2Preliminar.json`.

El censo coincidió con la imagen en las treinta ventanas. Original: 90 llamadas de orders a user. R2: 30. carts, payment y shipping quedaron en 30 en las dos. Eso es el cambio de diseño. No es un joule.

## Energía

Fuente: `kepler_pod_cpu_joules_total`. Clase: estimación. No es un medidor de pared. `package` y `dram` van por separado. No se suman. No se dividen por pedido. No hay un campo de ahorro. Un cero es un contador que no avanzó en esa ventana, no un consumo medido en cero.

Mediana, mínimo y máximo de las cinco ventanas, en joules estimados del pod. Los cinco valores están en el JSON.

### orders, package

| Usuarios | Original | R2 |
|---|---|---|
| 1 | 10,84 (5,70–47,53) | 8,05 (2,49–40,85) |
| 5 | 6,77 (1,48–18,63) | 3,86 (1,54–14,29) |
| 10 | 3,43 (1,06–14,09) | 1,19 (0,00–2,43) |

### orders, dram

| Usuarios | Original | R2 |
|---|---|---|
| 1 | 0,58 (0,30–2,52) | 0,43 (0,13–2,19) |
| 5 | 0,38 (0,08–1,06) | 0,22 (0,09–0,82) |
| 10 | 0,21 (0,06–0,77) | 0,07 (0,00–0,14) |

### user, package

| Usuarios | Original | R2 |
|---|---|---|
| 1 | 2,88 (0,39–3,20) | 1,08 (0,62–5,04) |
| 5 | 0,88 (0,57–1,90) | 0,86 (0,37–2,73) |
| 10 | 0,73 (0,09–1,39) | 0,43 (0,00–0,75) |

### user, dram

| Usuarios | Original | R2 |
|---|---|---|
| 1 | 0,15 (0,02–0,17) | 0,09 (0,03–0,27) |
| 5 | 0,05 (0,03–0,11) | 0,05 (0,02–0,15) |
| 10 | 0,04 (0,01–0,08) | 0,02 (0,00–0,04) |

## Qué se puede decir

En orders, la mediana de `package` y de `dram` queda más baja con R2 en los tres puntos. Los rangos se solapan, sobre todo a un usuario: una ventana de R2 llega a 40,85 y una de la imagen original baja a 5,70. A cinco usuarios, user no se separa. A diez, una ventana de R2 no movió el contador.

Eso no es una reducción atribuible al diseño. No se elige la ventana que más separa. No hay valor p. La ficha de R2 queda cerrada para este caso en `fichasRegla.md`: el efecto de llamadas está observado y el energético no se afirma.
