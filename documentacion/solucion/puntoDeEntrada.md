# Punto de entrada

El prototipo se ejecuta desde la raíz del repositorio. No abre el clúster.

```text
python -m plataforma informe --ejemplo silencio
python -m plataforma informe --ejemplo alternativa
python -m plataforma informe --jaeger traza.json --front front.log --json
```

`--ejemplo silencio` lee archivos de `plataforma/ejemplos/silencio`. Las dos fuentes quedan separadas y el grafo no se declara completo. La salida es silencio, con motivo y hueco. La energía del ejemplo acompaña el informe y no dispara.

`--ejemplo alternativa` es un fixture. No es una corrida del sistema de referencia. Muestra R1 y R2 como alternativas, con el cambio, el trade-off y el límite. El efecto queda no medido. Ningún k queda elegido. R3 y R4 siguen en silencio porque no hay ventana de silencio ni bytes de arista.

`--completo` es una declaración de quien corre el comando. No es una detección. No se acepta si falta el archivo de Jaeger o el del front-end. Un archivo que no se lee no es una medición vacía: la sección dice que no fue suministrada.

La salida de texto es para leer. `--json` es el mismo informe, para guardarlo. El silencio sale con código 0. Un archivo ausente o un JSON inválido sale con código 2. Eso no es un silencio del motor.

## Declaraciones de guardas

Las guardas G1, G3 y G4 leen declaraciones de quien corre el comando. No son detecciones. Solo se aceptan con `--jaeger` y `--front`, no con `--ejemplo`.

```text
python -m plataforma informe --jaeger traza.json --front front.log --completo --senal-principal cpu_millicores
python -m plataforma informe --jaeger traza.json --front front.log --completo --factor-red-cambio
python -m plataforma informe --jaeger traza.json --front front.log --completo --operacional keda
```

- `--senal-principal cpu_millicores` o `--senal-principal joules` activa G1: CPU o energía no parten ni unen servicios.
- `--factor-red-cambio` activa G3, salvo que también se declare `--cambio-de-diseno`.
- `--operacional ETIQUETA` activa G4 y la etiqueta aparece en el informe.

Una guarda activa sale con código 0: no se emite regla y el informe nombra la guarda y su motivo. G2 no tiene opción porque se cumple por construcción del catálogo.

## Balance de recursos del par

```text
python -m plataforma informe --jaeger traza.json --front front.log --completo --metricas-pods ventana.json --arista orders user
python -m plataforma informe --jaeger traza.json --front front.log --completo --antes plataforma/ejemplos/balance/antes.json --despues plataforma/ejemplos/balance/despues.json --arista orders user
```

Cada registro es un JSON de una ventana con `namespace`, `magnitud` (por ejemplo `cpu_ms`, `cpu_s` o los joules de una zona), `unidad_funcional`, `unidades` (unidades completadas en la ventana, mayor que cero), `servicios` (total de la ventana por servicio) y, de forma opcional, `total` del namespace; sin `total`, se suman los servicios. `plataforma/ejemplos/balance` trae un fixture con las medianas por pedido de `orders` y `user` de la campaña 2, antes y después de R2 por proxy.

Con `--metricas-pods`, el informe reporta el peso del par en el namespace y los valores por unidad para cada arista con una regla emitida y para la arista declarada con `--arista`. Una arista con regla cuyos servicios no están en el registro se nombra como sin datos. Con `--antes` y `--despues`, `--arista U V` es obligatoria y el informe agrega el cambio por unidad del consumidor, del proveedor y del par, con su veredicto (ver `motor.md`). `--tolerancia` fija el cambio relativo que cuenta como sin cambio; por defecto, 0.01.

El balance no entra al disparo: con o sin registros, las reglas son las mismas. Sin estas opciones, el informe no cambia. Un registro incompleto, una arista que falta en el registro o una combinación inválida de opciones sale con código 2.

`python -m plataforma visor` abre el caso cerrado en el navegador, en `127.0.0.1`. No contacta el clúster y no recalcula la mediana.

El comando no elige k, no suma Jaeger con el registro, no suma zonas y no convierte un contador en una reducción atribuible al diseño.
