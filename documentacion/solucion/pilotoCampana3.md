# Piloto de la Campaña 3

2026-11-10, de 02:20 a 03:38 UTC. Es exploratorio: sus datos (`pilotoCampana3.json` y `pilotoCampana3Muestras.jsonl.gz`) no entran en el análisis confirmatorio. Plan: `plataforma/entorno/campana3/piloto.json`, solo con 10 usuarios: un bloque antes del intercambio y otro después.

## Incidencias y correcciones

1. **`orders` recompilado no abría el puerto 80.**
   - **Síntoma:** a los ~2 min fallaba con «The Tomcat connector configured to listen on port 80 failed to start», con salida 1. Todos los viajes del calentamiento fallaron y el primer censo admitió 0 pedidos.
   - **Causa:** la imagen corre como usuario sin privilegios.
   - **Corrección:** `orders` escucha en el 8080 en las dos copias y en las dos fases, con el `targetPort` del Service en 8080. Es el mismo ajuste que usó la copia R2 de la campaña 2.
   - **Después:** las copias quedan simétricas (`kubectl kustomize` difiere solo en namespace, NodePort e imágenes) y las dos admiten pedidos.
2. **La equivalencia corría con las JVM frías.**
   - **Síntoma:** justo después de apagar el trazado, `orders` respondió 500 («Unable to create order due to unspecified IO error»).
   - **Corrección:** la equivalencia pasa después del calentamiento, y el pedido se reintenta hasta 5 veces sin cambiarlo; el número de intentos queda registrado. En el piloto bastó 1 intento en los cuatro casos.
3. **Calentamiento insuficiente para el JIT.** El CPU de `orders` por pedido siguió bajando durante los primeros ~15 min de carga:
   - referencia: 8,85 → 6,00 → 5,89 ms;
   - R2 nativo: 7,79 → 4,54 ms.

   Con 120 s, los primeros bloques quedarían sesgados según el orden de las ventanas. La captura calienta 900 s por copia antes de los bloques y otros 900 s tras el intercambio.

## Resultados del piloto

| Paso | Resultado |
|---|---|
| Censo A (`ss-a`) | 150 admitidos; `orders` → `user` 450, `carts`/`payment`/`shipping` 150 |
| Censo B (`ss-b`) | 150 admitidos; `orders` → `user` 150, los demás 150 |
| Equivalencia, fase inicial | A en `ss-a` y B en `ss-b`: el pedido guarda «Calle 2» y la tarjeta …003 (la segunda dirección y la tercera tarjeta), no las primeras |
| Equivalencia tras el intercambio | A en `ss-b` y B en `ss-a`: igual |
| Intercambio | se aplica en ~3 min; calentamientos de 180 s sin errores (4 878 y 5 800 viajes) |
| Ventanas | 3 válidas y 3 inválidas, todas por la regla de intercambio de memoria |

El piloto se detuvo tras el primer intento del bloque 2, porque ya había validado lo que debía validar. Luego se volvió a la fase inicial con el paso `swap-back`.

Valores de las ventanas válidas, solo como orientación (el JIT seguía estabilizándose): el par `orders` + `user` gastó 12,02 y 8,82 ms por pedido en B frente a 13,84 ms en A. En `user-db`, B gastó 1,69–1,70 ms y A 1,95–1,97 ms.

## Memoria

El intercambio invalida ventanas igual que en la campaña 2 (swappiness 60, zram de 4 GiB). Se evaluó bajar a una réplica el stack de monitoreo (2 Prometheus y 3 Alertmanager), pero no se aplicó y la captura corre con el entorno de monitoreo sin cambios.
