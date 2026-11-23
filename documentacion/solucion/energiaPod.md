# Energía estimada del pod

Kepler está en este clúster. La serie que el lector acepta es `kepler_pod_cpu_joules_total`. Es un contador, no una medición de enchufe. El informe debe decir estimación.

En esta instalación la serie se parte por zona: `core`, `dram`, `package` y `uncore`. `package` ya incluye `core` y `uncore`. El lector no las suma. Sumarlas contaría esa energía dos veces. Tampoco las atribuye a una arista.

La etiqueta del namespace del pod es `pod_namespace`, no `namespace`. `namespace` es el del exportador. Una consulta que filtre por la etiqueta equivocada devuelve vacío. Eso no es cero.

Una comprobación vio la serie para pods de `sock-shop`, con las cuatro zonas, en el nodo donde corre el pod. Esos julios no se copian y no evalúan una regla.

El joule de la ventana, cuando haga falta, es el incremento del contador en esa ventana, por zona y por pod. No es el joule de una llamada.
