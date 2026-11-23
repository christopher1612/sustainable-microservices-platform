# Parches de saneamiento del clúster compartido

Parches estratégicos para servicios compartidos del clúster `kind-tesis` que no son parte de ninguna copia
medida. Ninguno se aplica solo: cada uno lleva en su cabecera la orden de aplicar y la de revertir.

| Archivo | Servicio | Estado |
|---|---|---|
| `rabbitmq-descriptores.yaml` | `sock-shop/rabbitmq` | aplicado (`protocoloE0.md` §2) |
| `jaeger-max-trazas.yaml` | `jaeger/jaeger` | preparado, **sin aplicar** |

## Tope de trazas de Jaeger (`jaeger-max-trazas.yaml`)

**Por qué.** El Jaeger compartido (`jaegertracing/all-in-one:1.22.0`, almacenamiento en memoria, límite de
512 MiB) se había reiniciado 20 veces por memoria al preparar V1 (`documentacion/solucion/protocoloV1.md` §9 y
§10). Sin tope, el almacenamiento en memoria no descarta nada y cada censo suma trazas hasta el límite. El parche
añade `--memory.max-traces=10000`: al llegar a 10 000 trazas se descartan las más antiguas.

**El valor.** Elegido para que quepan con holgura las trazas de un censo, que se consulta en cuanto termina
(150 viajes de Sock Shop dan del orden de miles de trazas), y quede lejos del límite de memoria. No se ha medido
la memoria por traza: tras aplicarlo conviene comprobar que el consumo se estabiliza por debajo de 512 MiB
(`kubectl -n jaeger top pod`, con `prometheus-adapter` en marcha, o `memory.current` del cgroup del pod) y,
si no, bajar el tope. Un tope demasiado bajo truncaría un censo: el arnés lo detectaría como consulta
incompleta o traza rota, no en silencio, pero la celda se perdería.

**Cuándo.** Entre capturas, nunca durante una: aplicar el parche reinicia el pod, se pierden las trazas en
memoria y el contador de reinicios vuelve a 0 (el arnés de V1 compara reinicios de Jaeger antes y después de
cada censo). Si se aplica antes de una campaña inscrita, se declara como cambio del entorno.

**Aplicar.**

```bash
kubectl -n jaeger patch deploy jaeger --type strategic \
  --patch-file plataforma/entorno/saneamiento/jaeger-max-trazas.yaml
kubectl -n jaeger rollout status deploy/jaeger
```

**Comprobar.**

```bash
kubectl -n jaeger get deploy jaeger -o jsonpath='{.spec.template.spec.containers[0].args}'
# ["--memory.max-traces=10000"]
```

**Revertir.**

```bash
kubectl -n jaeger rollout undo deploy/jaeger
```

o, si ha habido otro despliegue después, quitar el argumento:

```bash
kubectl -n jaeger patch deploy jaeger --type json \
  -p '[{"op":"remove","path":"/spec/template/spec/containers/0/args"}]'
```

El manifiesto versionado `plataforma/entorno/jaeger-zipkin.yaml` no cambia: el parche se aplica sobre lo
desplegado.
