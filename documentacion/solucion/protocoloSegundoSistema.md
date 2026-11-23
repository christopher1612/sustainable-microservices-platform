# Protocolo del diagnóstico en un segundo sistema

Inscrito el 2026-11-07, antes de cualquier captura del ensayo. Sin energía. La sonda de factibilidad (`factibilidadSegundoSistema.md`) no forma parte del ensayo y sus cuentas no se reutilizan.

## Propósito

Ejecutar el motor, sin cambios en sus parámetros, sobre un grafo de dependencias de mayor tamaño que el de Sock Shop y comprobar qué aristas superan cada k/n. No se aplica ningún tratamiento. No se elige ningún k.

## Sistema

- Google Online Boutique `v0.10.7`, manifiesto `release/kubernetes-manifests.yaml` del tag, SHA-256 `ae3c20181c051048e6a5cae51fa530681affa4043ba60ae95d4f39e1262f2744`. Si el archivo descargado no coincide, la ejecución se detiene.
- Trazado: variables `ENABLE_TRACING=1` y `COLLECTOR_SERVICE_ADDR` del componente `google-cloud-operations` del mismo tag, hacia un colector otelcol-contrib 0.160.0 (digest fijado en la receta) que exporta Zipkin al Jaeger 1.22 existente. Receta: `plataforma/entorno/segundo_sistema/boutique/`.
- Namespace `boutique`, una réplica por servicio, clúster kind `tesis`. Sock Shop sigue desplegado y no se toca.

## Fuente única y grafo

- E son las aristas de spans cliente leídas por el mismo lector de la plataforma: destino por etiquetas HTTP o, en spans gRPC, por `rpc.service` o `rpc.method`. Se excluyen las llamadas del exportador (`TraceService/Export`) y las bases de datos y cachés.
- El registro de salida del front-end no se usa: el front-end de Boutique emite trazas.
- n es el número de aristas con al menos una llamada en la meseta de cada celda. No se fija de antemano.

## Carga y ventanas

- Generador: el `loadgenerator` del propio tag (Locust), con `USERS` ∈ {1, 5, 10} y `RATE=1`.
- Por celda: arranque de 60 s con carga, meseta de 300 s con carga, drenaje de 10 s tras detener el generador y silencio de 60 s sin carga.
- Dos repeticiones por nivel: seis celdas. La mezcla de Locust es aleatoria y no admite semilla; las repeticiones informan esa variación.
- Una sola lectura de Jaeger por celda, partida por la hora de inicio de cada span, como en el diagnóstico de cobertura. El drenaje no entra en ningún cociente.

## Completitud

El operador declara la celda completa si se cumplen las tres condiciones; si falla una, la celda se informa como incompleta y el motor se abstiene:

1. Todos los Deployment de `boutique`, salvo el generador durante el silencio, están disponibles durante la meseta.
2. Ninguna span servidor del `frontend` en la meseta tiene código HTTP ≥ 500.
3. La lectura de Jaeger no se trunca: el número de trazas devueltas es menor que el límite pedido.

## Parámetros del motor

- k ∈ {2, 4, 8} sobre p(e) ≥ k/n y r(e) ≥ k/n; q ∈ {0,25, 0,5, 1} sobre λsilencio/λmeseta ≥ q, con al menos dos llamadas en el silencio.
- Sin bytes por arista, R4 se abstiene. Es el resultado esperado y se informa como tal.
- Las guardas no reciben campos declarados: no hay energía ni señal de CPU en la observación.

## Salidas

- `segundoSistema.json`: por celda, nivel, repetición, tramos, duración de meseta y silencio, completitud y su motivo, aristas con llamadas y p(e), silencio por arista y salida completa del motor.
- `segundoSistemaSpans.jsonl.gz`: una fila por span cliente con tramo, traza, servicio, operación y etiquetas, para recalcular sin el clúster.
- `segundoSistema.md`: tabla por arista y celda, k superados por regla, R3 y R4, y desviaciones si las hubo.

## Qué no se afirma

No se mide energía ni se aplica una refactorización en Boutique. Una arista que supera k/n es una prescripción del motor, no una ineficiencia demostrada. Las cuentas dependen del perfil de Locust; el resultado se lee como comportamiento del motor sobre un grafo de n > 4, no como caracterización de Boutique.
