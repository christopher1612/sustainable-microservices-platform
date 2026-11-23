# Medición estacionaria de R2

Inscrito antes de leer un julio de esta corrida. Sustituye, para la Fase 1, el tamaño de ventana y el calentamiento de `protocoloMedicionR2.md`. No cambia la imagen, el puerto, la semilla ni la regla de que la admisión es funcional y de censo.

La pila Zipkin/Jaeger y Kepler permanece encendida en `original` y en `r2`. El contraste del costo de observar no se mezcla con esta matriz.

## Condiciones

Original: `weaveworksdemos/orders:0.4.7` y `weaveworksdemos/user:0.4.7`, puerto 80.

R2: `tesis-orders-r2:0.4.7` y `tesis-user-r2:0.4.7`, puerto 8080. Imagen y puerto cambian juntos. Si uno no queda listo, no hay ventana.

## Orden

Semilla `20261028`. Diez repeticiones. El bloque impar empieza por `original`; el par, por `r2`. No se cambia después de ver un contador.

| Repetición | Orden |
|---|---|
| 1 | original, r2 |
| 2 | r2, original |
| 3 | original, r2 |
| 4 | r2, original |
| 5 | original, r2 |
| 6 | r2, original |
| 7 | original, r2 |
| 8 | r2, original |
| 9 | original, r2 |
| 10 | r2, original |

Cada repetición recorre los tres niveles de concurrencia (1, 5 y 10 usuarios) en cada condición. Total: 10 × 2 × 3 = 60 ventanas.

## Calentamiento tras cada cambio de imagen

1. Puerta funcional: 10 pedidos consecutivos en HTTP 201, 1 usuario.
2. Estabilización JVM: 50 pedidos completados en HTTP 201, 5 usuarios.

Si la puerta o el calentamiento fallan, no se abre ventana de energía para esa imagen. Hasta tres reintentos de la puerta; al cuarto fallo el punto queda bloqueado. No se imputa.

## Ventana

Unidad funcional: 150 pedidos creados (HTTP 201 con `id`), cuentas aisladas `carga-01` … `carga-10`. Un usuario en vuelo por cuenta.

Censo exacto en Jaeger, grafo Java de `orders` hacia `carts`, `payment`, `shipping` y `user`:

| Condición | user | carts | payment | shipping |
|---|---|---|---|---|
| original | 450 | 150 | 150 | 150 |
| r2 | 150 | 150 | 150 | 150 |

Si el censo no corresponde a la imagen, la ventana de energía no existe. Hasta tres reintentos; al cuarto el punto queda bloqueado. Un indicador de truncado en la consulta Jaeger no anula una ventana cuyo censo de llamadas coincide exactamente con la imagen.

Se registra `duracion_s` de cada ventana (cierre de la carga menos apertura, en segundos). Un tick `0,00 J` se guarda y no descarta la ventana.

## Energía y estadísticos inscritos

Kepler, `kepler_pod_cpu_joules_total`, zonas `package` y `dram`, por separado. No se suman. Una serie ausente no es cero. Un contador que baja es un reinicio, no un ahorro. No se divide por pedido.

Sobre las diez ventanas admitidas de cada celda (servicio, zona, usuarios, condición) se calculan, y solo estos:

- mediana, $Q_1$, $Q_3$, IQR, mínimo y máximo
- estadístico $U$ de Mann-Whitney y $p$ bilateral al comparar `original` con `r2`
- $\delta$ de Cliff, con umbrales de Romano et al. ($|\delta| < 0{,}147$ despreciable, $< 0{,}33$ pequeño, $< 0{,}474$ mediano, $\ge 0{,}474$ grande)

Un $p < 0{,}05$ no atribuye ahorro si los rangos o el IQR se solapan. Kepler es estimación, no medidor de pared.

## Qué no es esta corrida

No elige $k$. No aplica R1. No abre silencio de R3. No lee bytes por arista. No apaga la observabilidad.
