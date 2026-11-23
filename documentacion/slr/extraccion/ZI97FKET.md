# Fila de extracción (ligera, lote 3) · `ZI97FKET`

**Estado:** leída a texto completo el 2026-11-14; elegibilidad: incluido, clase táctica operacional (desplazamiento de réplicas de servicios contenedorizados entre la parte pública y la privada de un mismo clúster según la disponibilidad de energía fotovoltaica; enmienda E4.3 b). Frontera con CI3: el sistema es una plataforma *cloud-native* contenedorizada y el caso de prueba es una aplicación de un servicio sin estado más una base de datos. Inclusión confirmada por los autores el 2026-11-18 (E2.3; `documentacion/slr/elegibilidad/confirmaciones.csv`). Preguntas: P2 (P1 débil).

**Paper:** Pisa, Vilajosana y Martinez, 2025. *Seamless energy-aware hybrid cloud.* Results in Engineering 26, 105239. DOI 10.1016/j.rineng.2025.105239 (PDF p. 1). Received 31 January 2025; revised 28 April 2025; accepted 6 May 2025 (PDF p. 1).  
**PDF:** adjunto de Zotero `R5AQ7669` (`ZI97FKET.pdf`, 10 páginas, md5 `1b7d3873…`), versión del editor (Elsevier, CC BY-NC); el título coincide con el del registro. El adjunto cruzado `GJABETD6` que el informe 03 halló dentro de `X93P82UG` está hoy en la papelera y no se usó. Folio impreso = PDF p. *n*.

| Campo | Registro |
|---|---|
| Qué propone | Una capa intermedia de cuatro módulos de software (*Wake-up*, *Registering*, *Credentials* y *Service Balancer*, PDF p. 4–5) sobre una arquitectura híbrida AWS más nube privada (ECS y ECS Anywhere): enciende o apaga el hardware local según la producción fotovoltaica prevista, registra las máquinas en el clúster y reparte las réplicas. «When new local instances are registered, the Service Balancer shifts tasks from the cloud to the local instances by reducing the ECS target on the cloud side and, at the same time, increasing ECS Anywhere target on the local side» (PDF p. 5). Todos los servicios forman «a common cluster» (PDF p. 3). Despliegue en producción en la UOC (PDF p. 5–6). |
| Subtipo operacional | Desplazamiento por disponibilidad de energía renovable (variante del desplazamiento por carbono) y encendido o apagado de hardware. Granularidad de decisión de 15–30 minutos y una réplica que se queda siempre en la nube pública (PDF p. 5). |
| Fuente de la energía | Medida a nivel de servidor con el BMC: «275 W in idle state, and 700 W when operating at 100% load» para los dos servidores (64 vCPU), normalizado a 4 W/vCPU en reposo y 11 W/vCPU a plena carga (PDF p. 6). Los ahorros son extrapolaciones con datos históricos de producción fotovoltaica del primer trimestre de 2025 (PDF p. 6–7). |
| Comunicación y energía de red | Latencia medida, energía de red no. Servir la página principal desde una instancia local: 1,10 s frente a 0,94 s desde la nube (PDF p. 8); consultas a la base de datos, que solo está en la nube: entre 200 ms (consulta vacía) y 682 ms más (tabla 1, PDF p. 8), porque atraviesan la VPN entre VPC. |
| Unidad funcional | W por vCPU (PDF p. 6) y kWh ahorrados por trimestre en los escenarios extremos (PDF p. 6–7). |
| Resultado principal | Escenario en reposo (4 kW para 964 vCPU): 3295 kWh de ahorro en el primer trimestre de 2025 (PDF p. 6); escenario a plena carga (10,5 kW): 7825 kWh (PDF p. 7). Los autores advierten que ambos se obtienen «under two assumptions that are nonetheless unrealistic» (PDF p. 7) y que «it is not the main objective of this article to quantify the energy savings» (PDF p. 9). |
| ¿Varía la carga? | No experimentalmente. Los ahorros se acotan entre reposo y plena carga (PDF p. 6–7). |
| Artefactos | «No data was used for the research described in the article» (PDF p. 9). Código: no reportado. |
| Preguntas | P2 (táctica operacional con condición explícita: producción fotovoltaica disponible o prevista, PDF p. 4–5). P1 débil: coeficiente W/vCPU medido por servidor, no por servicio. |
| Relación con las reglas y guardas | Ninguna con R1–R5. Condición para G4: el balanceador cambia los objetivos de réplicas de cada lado cada 15–30 minutos (PDF p. 5), así que una ventana de telemetría puede tener réplicas variables y ubicación cambiante por causa energética, no de carga. Coste de comunicación del desplazamiento: las llamadas a componentes que se quedan en la nube suman latencia (tabla 1, PDF p. 8). El coeficiente de 4 y 11 W/vCPU puede servir como orden de magnitud para un factor por vCPU, siempre como estimado y de otro hardware (PDF p. 6). |
| Límites | Ahorros extrapolados con supuestos que los autores califican de irreales (PDF p. 7); medición por placa base del servidor completo, sin atribución por contenedor (PDF p. 6); un solo caso de producción y una aplicación de ejemplo (PDF p. 7); la transparencia («seamless») no se logra del todo por las limitaciones del ALB con ECS Anywhere (PDF p. 7–8). |

## No reportado

Energía medida por contenedor, servicio o petición; energía de red; carga variable controlada; ahorro observado en operación (no extrapolado); código.

Un vatio o un kWh de este paper no es un resultado de la tesis. La táctica es operacional y no se convierte en regla de refactorización.
