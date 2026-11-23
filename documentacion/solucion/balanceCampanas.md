# Balance de recursos en lazo cerrado sobre las campañas 2 y 3

Se aplica la comprobación de balance de la plataforma (`plataforma/motor/balance.py`, función `comparar`, sin cambios y con la tolerancia por defecto de 1 %) a los registros crudos de la campaña 2 (R2 mediante un proxy en el pod `user`, `campana2.json`) y de la campaña 3 (R2 nativo en el binario `user`, `campana3.json`). No se usa el clúster. El resultado completo está en `balanceCampanas.json`. Lo genera `plataforma/entorno/balance_campanas.py`; con `--check` recalcula y sale con 1 si el registro o los archivos de entrada de la CLI difieren del recálculo.

## Qué se calculó

- Ventanas: el intento final de cada ventana medida (`analisis_campana2.windows_of`), solo las válidas y solo de los bloques completos (dos ventanas válidas de A y dos de B, `analisis_campana3.incomplete_blocks`). Son las mismas ventanas del contraste pareado inscrito.
- Un registro por brazo y nivel: por servicio, la suma de los segundos de CPU de `cpu.stat` en el namespace que ejecutó cada ventana (la copia en espera no se suma); el total del namespace; y la suma de los pedidos completados (`orders_in_window`). `magnitud = cpu_s`, `unidad_funcional = pedido completado`.
- A es el registro de antes (referencia) y B el de después (R2). `comparar(A, B, "orders", "user")` clasifica el cambio por pedido del consumidor (`orders`), del proveedor (`user`) y del par.

## Comandos

```text
python3 plataforma/entorno/balance_campanas.py              # resumen por campaña y nivel
python3 plataforma/entorno/balance_campanas.py --escribir   # escribe balanceCampanas.json y las entradas de la CLI
python3 plataforma/entorno/balance_campanas.py --check      # recalcula y compara; sale con 0 si coincide
```

## Resultados

CPU por pedido en ms (cociente agrupado: CPU total sobre pedidos totales del brazo).

### Campaña 2 (R2 con proxy)

| Nivel | Bloques (ventanas A/B) | `orders` | `user` | Par | Veredicto |
|---|---|---|---|---|---|
| 10 usuarios | 8 (16/16) | 5,80 → 4,65 (−19,8 %) | 4,99 → 7,86 (+57,6 %) | 10,78 → 12,51 (+16,0 %) | desplazamiento hacia el proveedor |
| 20 usuarios | 5 (10/10) | 6,55 → 4,91 (−25,1 %) | 5,08 → 7,95 (+56,6 %) | 11,63 → 12,85 (+10,5 %) | desplazamiento hacia el proveedor |

### Campaña 3 (R2 nativo)

| Nivel | Bloques (ventanas A/B) | `orders` | `user` | Par | Veredicto |
|---|---|---|---|---|---|
| 10 usuarios | 7 (14/14) | 5,85 → 4,51 (−23,0 %) | 4,97 → 4,26 (−14,3 %) | 10,83 → 8,77 (−19,0 %) | optimización neta |
| 20 usuarios | 7 (14/14) | 6,02 → 4,67 (−22,4 %) | 5,07 → 4,35 (−14,2 %) | 11,09 → 9,02 (−18,7 %) | optimización neta |

En las dos campañas el consumidor baja en la misma proporción. Lo que cambia es el proveedor: con el proxy, `user` absorbe el trabajo que deja `orders` y el par sube; en la realización nativa `user` también baja y el par baja. La comprobación distingue los dos casos sin intervención manual.

## Salida de la CLI a 10 usuarios

`--escribir` deja los registros de 10 usuarios en `plataforma/ejemplos/balance/campana2/` y `plataforma/ejemplos/balance/campana3/` (`antes.json` y `despues.json`, con una `nota` de procedencia), y `--check` los verifica. La CLI exige `--jaeger` y `--front`; se usan las trazas de ejemplo `alternativa`, que no intervienen en el balance (el balance no entra al disparo).

```text
python -m plataforma informe --jaeger plataforma/ejemplos/alternativa/jaeger.json --front plataforma/ejemplos/alternativa/front.log --completo --antes plataforma/ejemplos/balance/campana2/antes.json --despues plataforma/ejemplos/balance/campana2/despues.json --arista orders user
```

```text
Balance antes/después de la intervención en orders -> user (cpu_s). Comprobación en lazo cerrado. No entra al disparo.
Antes: por pedido completado consumidor 0.005797, proveedor 0.004986, par 0.01078; peso del par 20.5 %
Después: por pedido completado consumidor 0.004651, proveedor 0.007861, par 0.01251; peso del par 22.7 %
Cambio por unidad: consumidor -19.8 %, proveedor +57.6 %, par +16.0 % (tolerancia 1.0 %)
Veredicto: desplazamiento hacia el proveedor
```

Con `campana3` en lugar de `campana2`:

```text
Balance antes/después de la intervención en orders -> user (cpu_s). Comprobación en lazo cerrado. No entra al disparo.
Antes: por pedido completado consumidor 0.005854, proveedor 0.004972, par 0.01083; peso del par 20.7 %
Después: por pedido completado consumidor 0.004508, proveedor 0.004261, par 0.008769; peso del par 17.7 %
Cambio por unidad: consumidor -23.0 %, proveedor -14.3 %, par -19.0 % (tolerancia 1.0 %)
Veredicto: optimización neta
```

## Cociente agrupado y estimación inscrita

El balance usa un cociente agrupado: la CPU de todas las ventanas de un brazo sobre todos sus pedidos. La estimación inscrita es otra: la mediana de Hodges–Lehmann de las diferencias B − A por bloque, dividida por la mediana de A. Ambas leen las mismas ventanas, pero el cociente agrupado pondera cada ventana por sus pedidos y no usa el emparejamiento por bloque, así que no da intervalo ni prueba. El registro guarda el efecto inscrito del par a su lado (`efecto_inscrito_par`): +16,1 % y +13,8 % en la campaña 2; −19,1 % y −18,8 % en la campaña 3. A 10 usuarios y en la campaña 3 a 20 usuarios la diferencia es de 0,1 puntos; en la campaña 2 a 20 usuarios es de 3,3 puntos (+10,5 % frente a +13,8 %), con solo 5 bloques completos y sin prueba confirmatoria inscrita. El veredicto no cambia con el estimador: los signos de `orders`, `user` y el par en la estimación inscrita (`campana2Resultados.json`, `campana3Resultados.json`) coinciden con los del cociente agrupado en los cuatro casos.
