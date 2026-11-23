"""Recolección: de las capturas de un sistema a una observación congelada en archivos (05 §5.0).

- ``trazas``: lectores de volcados de la API de Jaeger, Zipkin v2 JSON y OTLP JSON, con descartes por
  motivo, detección de truncado y normalización de las convenciones semánticas de OpenTelemetry
  (anteriores y posteriores a 1.21) y de los atributos propios del trazado del *front-end*;
- ``metricas``: el registro de ventanas del arnés (``entorno/campana.py``), ``cpu.stat`` y memoria por
  pod, contadores, RAPL, conteo externo de la unidad funcional y Prometheus;
- ``manifiestos``: volcados de ``kubectl get … -o json`` con réplicas y asignación de pods a nodos;
- ``declaraciones``: el archivo de declaraciones de un sistema, versionado junto al plan de campaña;
- ``construir``: arma la observación 1.1.0 y la escribe de forma determinista con las huellas de todas
  sus fuentes;
- ``vivo``: consultas a Jaeger y Prometheus que guardan cada respuesta cruda antes de leerla.

El subcomando ``plataforma recolectar`` (``cli.py``) expone los tres modos: archivos ya capturados,
registro del arnés y en vivo.
"""
