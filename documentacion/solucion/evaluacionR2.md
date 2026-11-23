# Evaluación estacionaria de R2

2026-11-03. Diez repeticiones. Orden inscrito: alternancia AB/BA fija (el bloque impar empieza por original y el par por R2). La semilla `20261028` queda registrada y no determina el orden. Las dos condiciones con Zipkin, Jaeger y Kepler encendidos. Ciento cincuenta pedidos creados en cada ventana. Sesenta ventanas admitidas. El registro está en `evaluacionR2.json`. Ese JSON no guarda la hora de cada ventana.

El censo coincidió con la imagen en las sesenta ventanas admitidas. Original: 450 llamadas de orders a user. R2: 150. carts, payment y shipping quedaron en 150 en las dos. Eso es el cambio de diseño. No es un julio. Ninguna ventana admitida presentó `0,00 J` en orders o user. `jaeger_truncado` fue falso en las sesenta.

Duración de carga: 17,9 s a 201,3 s.

## Desviaciones respecto del protocolo

Diecisiete intentos de calentamiento quedaron bloqueados por la puerta funcional (`motivo: puerta`) tras el arranque del JVM y no entran al análisis.

La campaña se reanudó conservando nueve ventanas admitidas de la primera sesión: original de la repetición 1 (tres niveles) y R2 de las repeticiones 7 y 8 (tres niveles cada una). Eso rompió la alternancia AB/BA inscrita. R2 de las repeticiones 7 y 8 se midió al inicio. El original de las repeticiones 6 a 9 se midió a continuación, sin cambiar de imagen.

La enmienda `15ea85b` dejó de exigir el indicador de truncado de Jaeger como condición de admisión. En las sesenta ventanas retenidas el indicador es falso; la enmienda no altera el censo.

## Energía

Fuente: `kepler_pod_cpu_joules_total`. Clase: estimación. No es un medidor de pared. `package` y `dram` van por separado. No se suman. No se dividen por pedido. No hay un campo de ahorro. Un $p < 0{,}05$ no atribuye ahorro si los rangos se solapan.

Mediana, IQR, mínimo y máximo de las diez ventanas, en julios estimados del pod. $U$ de Mann-Whitney (original frente a R2), $p$ bilateral por aproximación normal con corrección por empates, y $\delta$ de Cliff. Los $p$ exactos coinciden: 0,165; 0,089; 0,190; 0,063; 0,218 (orders `package` a 1, 5 y 10 usuarios; orders `dram` a 5 y 10). Los diez valores están en el JSON.

### orders, package

| Usuarios | Original | R2 | $U$ | $p$ | $\delta$ |
|---|---|---|---|---|---|
| 1 | 57,48 (12,30–279,80) IQR 86,62 | 25,72 (12,71–74,70) IQR 11,96 | 69 | 0,162 | 0,380 mediano |
| 5 | 25,50 (10,23–119,00) IQR 45,03 | 14,28 (8,88–28,06) IQR 6,84 | 73 | 0,089 | 0,460 mediano |
| 10 | 24,07 (9,05–89,41) IQR 40,09 | 16,45 (7,56–41,37) IQR 9,29 | 68 | 0,186 | 0,360 mediano |

### orders, dram

| Usuarios | Original | R2 | $U$ | $p$ | $\delta$ |
|---|---|---|---|---|---|
| 1 | 8,47 (4,19–24,79) IQR 9,18 | 6,32 (1,77–14,63) IQR 5,48 | 68 | 0,186 | 0,360 mediano |
| 5 | 5,70 (2,39–12,41) IQR 3,64 | 3,11 (1,23–7,90) IQR 3,32 | 75 | 0,064 | 0,500 grande |
| 10 | 5,09 (1,79–10,82) IQR 4,07 | 3,80 (1,56–9,27) IQR 3,07 | 67 | 0,212 | 0,340 mediano |

### user, package

| Usuarios | Original | R2 | $U$ | $p$ | $\delta$ |
|---|---|---|---|---|---|
| 1 | 4,47 (3,29–28,94) IQR 20,77 | 6,44 (4,74–11,55) IQR 2,55 | 40 | 0,473 | −0,200 pequeño |
| 5 | 4,06 (2,65–17,05) IQR 8,56 | 5,89 (4,83–9,49) IQR 0,98 | 40 | 0,473 | −0,200 pequeño |
| 10 | 4,37 (2,42–13,71) IQR 5,30 | 6,59 (4,36–10,86) IQR 4,80 | 36 | 0,308 | −0,280 pequeño |

### user, dram

| Usuarios | Original | R2 | $U$ | $p$ | $\delta$ |
|---|---|---|---|---|---|
| 1 | 1,80 (0,20–2,43) IQR 0,57 | 1,33 (0,42–3,03) IQR 1,13 | 55 | 0,734 | 0,100 despreciable |
| 5 | 1,20 (0,34–1,56) IQR 0,66 | 1,38 (0,44–2,66) IQR 1,86 | 41 | 0,521 | −0,180 pequeño |
| 10 | 1,21 (0,44–1,53) IQR 0,83 | 1,53 (0,58–3,33) IQR 1,65 | 33 | 0,212 | −0,340 mediano |

## Efecto de bloque en orders, package

Las medianas agregadas ocultan un corte temporal. En las repeticiones 1–5, original y R2 quedan próximos. En las 6–10, el original sube y R2 no.

| Usuarios | Original 1–5 | R2 1–5 | Original 6–10 | R2 6–10 |
|---|---|---|---|---|
| 1 | 20,07 | 23,07 | 106,69 | 28,37 |
| 5 | 14,76 | 12,97 | 59,79 | 15,59 |
| 10 | 15,12 | 15,95 | 55,21 | 16,84 |

La estimación de Kepler depende más del bloque temporal que del diseño.

## Wilcoxon pareado (no inscrito)

Análisis complementario, posterior al protocolo. Diferencia por repetición: original − R2, en orders `package`. Estadístico de Wilcoxon de rangos con signo, $p$ exacto bilateral.

| Usuarios | Medianas de la diferencia (J) | $T^+$ | $T^-$ | $p$ |
|---|---|---|---|---|
| 1 | 19,48 | 44 | 11 | 0,105 |
| 5 | 10,52 | 47 | 8 | 0,049 |
| 10 | 10,36 | 41 | 14 | 0,193 |

El $p = 0{,}049$ a cinco usuarios no atribuye ahorro. El emparejamiento queda cruzado por el bloque temporal y por la ruptura de la alternancia AB/BA.

## Qué se puede decir

En orders, la mediana de `package` y de `dram` queda más baja con R2 en los tres puntos. Ningún $p$ bilateral de Mann-Whitney baja de 0,05. Los rangos mínimo–máximo se solapan en todas las celdas. El desglose por bloque muestra que esa diferencia de medianas no es un efecto de diseño. En user, las medianas de `package` no descienden. No se elige la ventana que más separa. La ficha de R2 queda cerrada para este caso en `fichasRegla.md`: el efecto de llamadas está observado y el energético no se afirma.

La campaña preliminar (30 pedidos, $N = 5$), recuperada en `evaluacionR2Preliminar.json`, motivó este rediseño y converge en no atribuir energía al diseño.
