# Métricas de pod

Prometheus responde en este clúster. El lector toma dos series instantáneas y no las reparte en aristas.

- CPU: `rate(container_cpu_usage_seconds_total{container!="POD"}[2m])`, en núcleos por segundo. El lector lo pasa a milinúcleos. El contenedor `POD` se descarta.
- Red: suma de `rate` de bytes recibidos y enviados del pod, en bytes por segundo.

Una serie ausente queda vacía. No se escribe cero. El resultado no tiene destino ni arista. No es `r`. No es energía. Kepler no entra aquí.

Una consulta de comprobación, el 2026-10-25, devolvió 14 pods de `sock-shop` en las dos series. Esos valores no se copian. No evalúan una regla.
