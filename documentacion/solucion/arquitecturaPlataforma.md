# Arquitectura de la plataforma

Corte de diseño, no un capítulo y no código. Sigue los módulos que la denuncia ya nombra. No añade un asesor de políticas de Kubernetes.

## Qué hace

Lee métricas de servicios en contenedores, las interpreta con `marcoTaxonomico.md`, y emite una recomendación de `fichasRegla.md` o calla. Cada emisión dice qué métrica disparó, qué parámetro estaba inscrito, qué guarda se evaluó y qué hueco tiene la regla. Eso es la trazabilidad. No es una cifra de un paper.

## Módulos

1. **Integración de métricas.** Entra lo que la tabla taxonómica admite: energía estimada, CPU, tráfico, número de llamadas, latencia y, si la corrida lo trae, la intensidad de carbono estimada. La fuente de la energía se declara en la corrida. Kepler o Prometheus no se tratan como medición de enchufe por estar en el corpus técnico. Fallos de página e instrucciones por ciclo se pueden recolectar. No disparan reglas.
2. **Dependencias.** Reconstruye aristas entre servicios a partir de la traza o del proxy. Sin arista no hay R1–R4. No infiere un protocolo que la traza no traiga. El destino de una span cliente es el anfitrión HTTP o, en gRPC, el servicio de `rpc.service` o de `rpc.method`; las llamadas `TraceService/Export` del exportador se excluyen. Verificado sobre Sock Shop (HTTP) y Online Boutique (gRPC, `segundoSistema.md`).
3. **Motor.** Primero las guardas G1–G4. Después R1–R4, solo con métricas de la tabla. Si dos reglas activas disparan, se muestran como alternativas, no como una fusión. El motor no tiene un segundo catálogo operacional.
4. **Recomendación.** Texto de la transformación A→B, condición observada, trade-off declarado y límite de estimación. Si las guardas cortan, la salida es el silencio y el motivo. El registro está en `recomendacion.md`. El punto de entrada que junta los cuatro módulos es `python -m plataforma informe`, descrito en `puntoDeEntrada.md`. No hay módulo que aconseje KEDA, placement ni autoscaling.

## Lo que no es un módulo

El conocimiento operacional de los 41 papers no se articula como un asesor cloud-native. Se articula como G4: el motor reconoce la política, la etiqueta y no la recomienda. Un segundo módulo ampliaría la denuncia. La plataforma pide recomendaciones de refactorización arquitectónica, no de operación del clúster.

## Parámetros

`p`, `q` y `r` quedan inscritos en `protocoloEnsayo.md`. No son umbrales en joules ni un valor de fábrica calibrado. Un corte en joules no viaja de una máquina a otra y haría circular la regla: dispararía por energía alta y luego reclamaría haberla bajado.

## Experimento

El sistema de referencia es el que nombra la denuncia. El recorrido y la carga del ensayo previo están en `protocoloEnsayo.md`. No se traza el grafo en este corte: lo produce ese ensayo. El tratamiento no se elige a mano: es la regla que el motor emita bajo la carga ya inscrita. Se mide antes y después, con la misma carga, la misma fuente de energía y la misma ventana de intensidad de red.

La corrida de control del 2026-10-28 está en `controlObservacion.md` y no es evidencia. El protocolo que la sustituye, sin ejecutar, está en `protocoloEvaluacion.md`. No es una regla y no autoriza apagar la observación en la recomendación.

Si el motor calla, el resultado se informa. No se relaja el parámetro a la vista de los joules. La generalización más allá de ese sistema queda como amenaza, no como hallazgo.
