# Cribado de la ola 2, mitad A

**Paquete:** `documentacion/slr/ola2-A.md`  
**Etapa:** título y abstract. Estas decisiones no entran todavía a la matriz de extracción.

El cribado entregó 15 inclusiones, 25 exclusiones y 0 fronteras. La dirección corrige tres decisiones y un intercambio de claves.

## Intercambio de claves

El cribado cruzó W2A05 y W2A06. La frase del 40 % de carbono está en `7SX6VS3I`, no en `7WGI8UKV`.

| Clave | Título real | Decisión corregida |
|---|---|---|
| `7SX6VS3I` | Intelligent Automation of Ontology Validation | excluir no-CI4 |
| `7WGI8UKV` | Campus Electrical Energy Consumption Online Monitoring System | excluir CE3 |

El campus mide el ahorro eléctrico del campus, no del software. La ontología nombra un scheduling consciente del carbono como síntesis de otros despliegues. No es el aporte.

## Correcciones de decisión

| Id | Clave | Entregado | Corregido | Por qué |
|---|---|---|---|---|
| W2A22 | `A6UDCVFI` | excluir CE3 | incluir, arquitectónica | BMDD compara gRPC con MQTT y afirma menor consumo del protocolo dentro de una arquitectura de microservicios. No es la energía de un dominio. |
| W2A35 | `BPSZQHJ9` | excluir CE3 | incluir, revisión | La survey de scheduling serverless incluye una clase energy-aware. No hay un dominio que domine. |
| W2A40 | `CAUG45P5` | incluir, operacional | excluir CE6 | GeoScale optimiza tiempo de respuesta bajo un presupuesto de costo. El abstract no nombra energía ni carbono. |

## Lo que se sostiene

`7FIVZKAA` entra como mixta: marco de medición, antipatrones y refactorización verde de microservicios. `BQVSGLUX` entra como medición: evalúa la atribución de energía de Kepler sobre una aplicación de microservicios. `9CR54DF7` entra como operacional: el aporte es descargar picos de microservicios a SmartNIC ya existentes, no diseñar un procesador. `AN449ZNF` queda en CE3: la calidad del aire es el objeto y la potencia del pod es telemetría secundaria. `ADS6R3UM` queda en CE3, igual que el otro DOI del mismo título.

## Balance corregido

| Resultado | Registros |
|---|---:|
| Inclusión, pasa a texto completo | 16 |
| Exclusión en título y abstract | 24 |
| Frontera | 0 |
| Total | 40 |
