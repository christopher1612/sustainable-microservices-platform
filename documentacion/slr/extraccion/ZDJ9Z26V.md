# Fila de extracción (ligera, lote 3) · `ZDJ9Z26V`

**Estado:** leída a texto completo el 2026-11-14; elegibilidad: incluido, clase táctica operacional (colocación de los microservicios de un SaaS en los servidores de un único centro de datos, con energía de servidores y de dispositivos de red como objetivo; enmienda E4.3 b). Inclusión confirmada por los autores el 2026-11-18 (E2.3; `documentacion/slr/elegibilidad/confirmaciones.csv`). Preguntas: P2 (P1 débil).

**Paper:** Alzahrani y Tang, 2024. *Energy-Aware Microservice-Based SaaS Deployment in a Cloud Data Center Using Hybrid Particle Swarm Optimization.* IEEE Access 12, 140884–140899. DOI 10.1109/ACCESS.2024.3462894 (PDF p. 1). Received 6 August 2024, accepted 10 September 2024 (PDF p. 1).  
**PDF:** adjunto de Zotero `7WCEQUB5` (`ZDJ9Z26V.pdf`, 16 páginas, md5 `e8def447…`), versión del editor (IEEE Access, acceso abierto); el título coincide con el del registro. Folio impreso = PDF p. *n* + 140883. La tabla 6 se leyó sobre la imagen de la PDF p. 12; la tabla 8 (PDF p. 14) no se leyó como cifra.

| Campo | Registro |
|---|---|
| Qué propone | Trasladar al proveedor de nube la decisión de en qué servidor físico va cada microservicio de un SaaS nuevo, y resolverla con un PSO híbrido (HPSO) con optimizador local. «This paper investigates the problem of deploying microservice-based SaaS with the aim of minimizing the increase in energy consumption across compute servers and network devices caused by the deployment» (PDF p. 5). El sistema es un centro de datos centralizado, no el continuo (PDF p. 5). |
| Subtipo operacional | Scheduling en clúster (colocación con energía como objetivo dentro de un centro de datos). |
| Fuente de la energía | Modelo lineal, evaluado por simulación en CloudSim 3.3.3 (PDF p. 13). Servidor: `E_p(w) = e_min + (e_max − e_min) · w · o` y su incremento `ΔE = (e_max − e_min) · Δw · o` (ec. 1–2, PDF p. 6; ec. 13, PDF p. 9). Dispositivo de red: incremento proporcional al tráfico, `ΔE_n = (e_max − e_min) · Δl · p` (ec. 3–4, PDF p. 6); la parte estática (chasis, tarjeta de línea, puertos) se excluye porque no cambia con el despliegue (PDF p. 6). |
| Comunicación y energía de red | Sí. Cada dependencia entre microservicios tiene una demanda de ancho de banda `B(e_ij)` (PDF p. 6), que es restricción (PDF p. 7) y genera energía en los dispositivos de red que atraviesa. Topología *fat tree* de 1 Gbps con 16 pods; dependencias aleatorias de 30–100 Mbps (PDF p. 12–13). |
| Unidad funcional | Incremento total de energía del centro de datos causado por un despliegue (ec. 5, PDF p. 6). La tabla 6 lo rotula «Energy Increase (w)» (PDF p. 12): la unidad es de potencia aunque el texto dice energía. |
| Resultado principal | HPSO frente a GA: «total energy reductions ranging from 0.78% to 3.68%» con 5–50 microservicios y 500 servidores (PDF p. 13); 0,73 %–3,59 % con 100–1000 servidores y 25 microservicios (PDF p. 14). 30 repeticiones y t de Student pareada con p < 0,05 en todos los problemas (PDF p. 13–14). En la tabla 6, el incremento en dispositivos de red es una fracción pequeña del total: 0,902 de 395,512 en el problema 1 y 293,076 de 5309,424 en el problema 10, para HPSO (PDF p. 12); es decir, del 0,2 % al 5,5 % (cálculo nuestro sobre la tabla, no del paper). |
| ¿Varía la carga? | No. Varían el número de microservicios y de servidores; los requisitos de CPU, memoria, disco y ancho de banda son aleatorios y estáticos (PDF p. 12–13). |
| Artefactos | No reportados. |
| Preguntas | P2 (táctica operacional: colocación con energía de servidor y de red como objetivo). P1 débil: modelo de incremento energético por despliegue, no métrica por servicio. |
| Relación con las reglas y guardas | Condición de aplicabilidad y magnitud para R1 (y, por extensión, R2 y R4 en su lectura energética): en este modelo, colocar juntos los microservicios dependientes evita energía de red sin tocar el código, que es la vía alternativa a R1 que señala el informe 03 (I1). Pero el término de red solo recoge la parte dinámica proporcional al tráfico, excluye explícitamente la estática (PDF p. 6), y en la tabla 6 pesa entre el 0,2 % y el 5,5 % del incremento total (PDF p. 12, cálculo nuestro). Es un resultado de modelo con parámetros elegidos por los autores; no sostiene ni refuta que reducir llamadas ahorre energía medida. |
| Límites | Simulación con un modelo lineal y parámetros de las tablas 3 y 4 (PDF p. 11); dependencias y demandas aleatorias (PDF p. 13); unidad inconsistente (W rotulado como energía, PDF p. 12). Trabajo futuro: seguridad, privacidad, calidad de servicio y rendimiento (PDF p. 15). No hay sección de amenazas a la validez. |

## No reportado

Medición física; latencia o calidad de servicio del despliegue; carga variable; procedencia de los parámetros de energía de las tablas 3 y 4 más allá de la cita; código y datos.

Un porcentaje de este paper no es un resultado de la tesis. La táctica es operacional y no se convierte en regla de refactorización.
