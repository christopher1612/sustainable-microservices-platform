# Marco de referencia taxonómico

Primer corte del artefacto que pide la denuncia, no un capítulo de la memoria. Vincula los atributos de Green Computing que este trabajo puede sostener con las métricas que la plataforma podrá observar. No es el catálogo de reglas. Una cifra de un paper no es un resultado de la tesis.

La base es la denuncia y las 41 fichas admitidas. Nueve informes sin PDF quedan como no recuperados. El lote 3 no se abre para escribir este corte.

## Atributos que el marco usa

Solo entran atributos que la denuncia ya compromete y que el corpus puede anclar, aunque sea como nombre.

| Atributo | Qué significa aquí | Qué no es |
|---|---|---|
| Consumo energético | Energía o potencia del sistema, del servidor o del contenedor, con la fuente declarada. | No es *greenability*. Casi ninguna ficha la define. |
| Eficiencia energética | Relación entre ese consumo y un trabajo útil: peticiones atendidas, latencia o throughput. | No es «gastar menos» a cualquier costo. El corpus muestra trade-offs con latencia, mantenibilidad y disponibilidad. |
| Intensidad de carbono estimada | `E × I` de la especificación SCI, en gCO₂e por petición, como pide la evaluación. `I` es un factor de red, no una medición del contenedor. | No es un kg CO₂ publicado por un paper. Más eficiencia energética no implica menos carbono. |

Quedan fuera, como atributos de este marco: agua, PUE, *greenability* y cualquier taxonomía de calidad que el paper nombre sin correspondencia. Se pueden citar en el estado del arte. No disparan una recomendación.

No hay una capa intermedia de sub-atributos. La Green Software Foundation organiza principios y patrones —eficiencia energética, eficiencia de carbono, eficiencia de hardware, optimización de recursos, eficiencia de datos— que este marco no puede observar como señales distintas. La eficiencia de hardware y el carbono incorporado no están en la tabla. La eficiencia de carbono ya es la intensidad estimada. La eficiencia de datos ya es el tráfico y el número de llamadas. Una capa intermedia repetiría la tabla y parecería más rigurosa que la evidencia. El vínculo intermedio vive en cada ficha de regla: dimensión del cambio, métrica que dispara y atributo de esta tabla. Una etiqueta de la fundación, si aparece, es cita. No es un detector.

## Métricas

La denuncia ya fija las señales de la evaluación. Esta tabla dice qué puede indicar cada una y qué no puede afirmar. La clase de fuente se declara en cada corrida. No se hereda del paper.

| Métrica | Unidad | Clase de fuente admitida | Ineficiencia que puede señalar | Límite |
|---|---|---|---|---|
| Energía estimada | J | Estimación por software (RAPL, Kepler, Scaphandre, PowerStat) o medidor físico del servidor. El informe dice cuál. | El sistema, bajo una carga, gasta más después de un cambio de diseño que antes. | Un joule de CPU y DRAM no es el servicio completo. La red y el disco, si entran, son otra estimación. El medidor físico incluye el idle de la máquina. Un modelo o un simulador no es esta métrica. |
| CPU | millicores | Métrica operacional del orquestador. | Un servicio o un proxy concentra cómputo. No basta para recomendar partir o unir. | El porcentaje de CPU no es energía. |
| Tráfico de red | bytes/s | Métrica operacional. | Comunicación excesiva o un *sidecar* que mueve bytes que el servicio no necesita. | Los bytes no se convierten en joules con una intensidad de literatura. Esa conversión queda etiquetada como estimación. |
| Número de llamadas | conteo | Traza o *proxy*. | Servicios habladores, polling o una malla síncrona densa. | El conteo no es energía. Es la condición operacional más honesta que el corpus deja para una regla de comunicación. |
| Latencia entre servicios | ms | Métrica operacional. | El costo de un cambio que ahorra llamadas o las agrupa. | No es atributo verde. Entra solo como trade-off. |
| Fallos de página | conteo | Métrica operacional, comprometida por la denuncia. | Presión de memoria. | El corpus extraído no la usa como señal de una refactorización. No se inventa ese vínculo. |
| Instrucciones por ciclo | CPI | Métrica de procesador, comprometida por la denuncia. | Eficiencia del cómputo, no de la arquitectura de servicios. | Igual que la anterior: comprometida, no evidenciada como disparador arquitectónico. |
| Intensidad de carbono estimada | gCO₂e/petición | `E × I`. `E` sale de la fila de energía. `I` es un factor externo. | Comparar dos diseños en la misma red y la misma ventana. | Cambiar de región o de hora es operación, no refactorización. No se presenta como medición. |

## Cómo se identifica una ineficiencia

Una ineficiencia arquitectónica, en este marco, es un patrón de las métricas de arriba bajo una carga declarada. No es un joule aislado ni un porcentaje de un paper.

Patrones que las fichas permiten nombrar, todavía sin regla:

- Muchas llamadas síncronas para un trabajo pequeño. Lo señalan el conteo de llamadas y la latencia. La energía solo entra si la corrida la estima con el límite de la tabla.
- Partir servicios y subir el consumo de la máquina. La granularidad es un factor, no un corte. El abstract y el cuerpo de un mismo estudio no siempre cuentan la misma historia.
- Una malla síncrona densa bajo carga de CPU. Es un factor de topología, no un smell de código.
- El propio sistema de observación gasta. El monitor, el *tracing* y el *sidecar* no son gratis.
- Migrar un monolito no es, por sí solo, una ineficiencia ni una mejora.

## Qué no entra al marco

Placement, autoscaling, KEDA, *scale-to-zero*, DVFS y *carbon shifting* pueden cambiar las cifras. No son atributos ni métricas de diseño. No se convierten en reglas porque un PDF del lote 3 ya esté en Zotero.

## Estado de este corte

Sirve para no recomendar a ciegas. No sirve todavía como motor. El catálogo provisional y las guardas del motor están en `fichasRegla.md`. La arquitectura que los usa está en `arquitecturaPlataforma.md`. Las reglas activas solo disparan con una métrica de esta tabla. Cinco a siete es un techo, no una cuota.
