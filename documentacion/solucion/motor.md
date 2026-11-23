# Motor

El motor evalúa las guardas antes de R1–R4. G1, G3 y G4 leen campos que el operador declara en la observación: G1 cuando `senal_principal` es `cpu_millicores` o se declaran `joules`; G3 cuando se declara `factor_red_cambio` sin `cambio_de_diseno`; G4 cuando se declara `operacional`. No se detectan desde la telemetría. Si una guarda se activa, queda registrada con su motivo y no sale ninguna regla. G2 no tiene comprobación en ejecución: se cumple por construcción, porque el catálogo no tiene ninguna regla de cambio de estilo. La línea de comandos los llena solo si quien la corre los declara con `--senal-principal`, `--factor-red-cambio`, `--cambio-de-diseno` y `--operacional` (ver `puntoDeEntrada.md`). Sin esas opciones, las guardas no se activan.

Si falta una pieza, calla y escribe el motivo. No elige un k.

No calcula la parte igual 1/n si el grafo está marcado como incompleto, ni si las filas mezclan Jaeger y el registro del front-end. No dispara R4 con bytes del pod. No parte ni une por CPU ni por un contador de Kepler. Una etiqueta operacional declarada se nombra y bloquea toda regla.

R1 y R2, cuando una arista supera alguno de los k inscritos, salen como alternativas. El efecto queda `no_medido`. Ningún k queda elegido.

La lectura de `lecturaCorrida.md`, pasada así, calla: el grafo no está completo y las fuentes son distintas. Eso no es un fallo del ensayo. Es el motor haciendo lo que las fichas piden.

## Balance de recursos del par

`motor/balance.py` calcula el balance de recursos de un par `(u, v)`: `u` es el consumidor y `v` el proveedor de la arista `u -> v`. Lee registros por servicio de una ventana: el total de una magnitud (CPU o los joules de una sola zona de Kepler, sin sumar zonas) y el número de unidades funcionales completadas, por ejemplo pedidos. Con una ventana, reporta el peso de `u`, de `v` y del par `u + v` en el total del namespace, y los valores por unidad. Con dos registros, antes y después de una intervención sobre `u -> v`, calcula el cambio relativo por unidad de `u`, de `v` y de `u + v`, y emite un veredicto:

- `optimización neta`: el par baja más que la tolerancia.
- `desplazamiento hacia el proveedor`: el par no baja, `u` baja y `v` sube.
- `desplazamiento hacia el consumidor`: el par no baja, `u` sube y `v` baja.
- `empeoramiento neto`: el par sube y no hay desplazamiento.
- `sin cambio`: el par queda dentro de la tolerancia y no hay desplazamiento.
- `indeterminado`: algún valor de antes es cero y el cambio relativo no se calcula.

La tolerancia por defecto es 1 %: un cambio relativo dentro de ±1 % cuenta como sin cambio. El caso del proxy de la campaña 2 a 10 usuarios (orders de 5,81 a 4,65 ms de CPU por pedido, user de 4,98 a 7,85 ms y el par de 10,79 a 12,50 ms) sale como `desplazamiento hacia el proveedor`, no como optimización neta.

El balance no entra al disparo. Se calcula después de las reglas y no cambia cuál dispara: es contexto con una ventana y comprobación en lazo cerrado después de un tratamiento. Así, CPU y energía siguen fuera de los predicados de R1–R4 y no hay circularidad.
