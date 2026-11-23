# Fila de extracción (ligera, lote 3) · `SENWCA8L`

**Estado:** leída a texto completo el 2026-11-14; elegibilidad: incluido, clase táctica operacional (despliegue y enrutamiento de instancias en un conjunto de servidores edge, más DVFS como política; enmienda E4.3 b). Inclusión confirmada por los autores el 2026-11-18 (E2.3; `documentacion/slr/elegibilidad/confirmaciones.csv`). Preguntas: P2.

**Paper:** Wang, Liu, Ding, Hu, Peng y Hu, 2025. *Energy-Delay-Aware Joint Microservice Deployment and Request Routing With DVFS in Edge: A Reinforcement Learning Approach.* IEEE Transactions on Computers 74(5), 1589–1604. DOI 10.1109/TC.2025.3535826 (PDF p. 1). Received 19 April 2024; revised 5 December 2024; accepted 18 January 2025 (PDF p. 1).  
**PDF:** adjunto de Zotero `FC8MDJ2H` (`SENWCA8L.pdf`, 16 páginas, md5 `6ebb1639…`), versión del editor descargada de IEEE Xplore; el título del PDF coincide con el del registro. Folio impreso = PDF p. *n* + 1588. Las páginas citadas son las del PDF. Interiores de las figuras 5–13 no leídos como cifra: solo se usa lo que imprime el cuerpo.

| Campo | Registro |
|---|---|
| Qué propone | Optimización conjunta del despliegue de instancias de microservicios y del enrutamiento probabilístico de peticiones en servidores edge, con un modelo de redes de colas de Jackson multiinstancia (cola, cómputo y comunicación) y un algoritmo PPO (DA-RSPPO) para la decisión estática de pico (PDF p. 2). En valle, un segundo algoritmo (EA-DFS) baja la frecuencia de CPU de cada servidor y reajusta el enrutamiento sin redesplegar: «We leverage the DVFS technique to design a dynamic energy saving algorithm, referred to as Energy-Aware Dynamic Frequency Scaling (EA-DFS)» (PDF p. 2; algoritmo 2, PDF p. 10). |
| Subtipo operacional | DVFS como política y scheduling en clúster (colocación de instancias y enrutamiento dentro de un conjunto de servidores edge, `G = (V, E)`, PDF p. 4). No hay niveles del continuo: los servidores son pares de un mismo nivel (PDF p. 4–5). |
| Fuente de la energía | Modelo, evaluado por simulación dirigida por trazas. Energía por servidor = energía básica `W_b` + energía de procesamiento `W_p(f_i, U_v) = β_v · U_v · f_i²` (ec. 22); `W_b` se fija «as 85/M J» (PDF p. 9). Total `W_total = Σ (W_p + W_b)` (ec. 23, PDF p. 9). Sin medición física. «extensive trace-driven simulations» con las trazas de Alibaba `cluster-trace-microservices-v2021` y `v2022` (PDF p. 10). |
| Comunicación y energía de red | La comunicación entra como **retardo** entre servidores `e(v_i, v_j)`; «the intra-server communication delay is not considered in this model» (PDF p. 4). La energía de red no se modela: `W_total` solo suma servidores (PDF p. 9). |
| Unidad funcional | Energía total de la red edge en el escenario (ec. 23). No hay energía por petición ni por operación. |
| Resultado principal | Con 8–20 servidores en pico, «energy consumption gains of 12.6% (Holu), 14.6% (RSDQL), and 21.8% (AP)» (Fig. 11(b), PDF p. 13); retardo medio un 22,8 %, 32,5 % y 51,6 % menor frente a los mismos tres en el barrido de longitud de cadena (PDF p. 12). Condiciones: 10 servidores de 20 núcleos por defecto, 40 cadenas de longitud 4–6, tasa de pico 10 y de valle en [4, 8] en 5 franjas (PDF p. 10–11); 200 experimentos independientes (PDF p. 11). En valle el coste de despliegue (núcleos usados) es mayor que el de las líneas base porque se mantiene la decisión de pico (PDF p. 11–12). |
| ¿Varía la carga? | Sí: pico frente a valle, con variación diaria de peticiones (Fig. 2, PDF p. 5; PDF p. 10–11). |
| Artefactos | Trazas públicas de Alibaba (PDF p. 10). Código: no reportado. |
| Preguntas | P2 (táctica operacional: DVFS y colocación con energía como objetivo). P1 solo como modelo de energía de servidor, sin métrica por servicio. |
| Relación con las reglas y guardas | Ninguna regla de la tesis aparece ni se evalúa. Condición de aplicabilidad para la lectura energética de las reglas (G4 y la interacción I2 del informe 03): con el despliegue fijo de pico y DVFS en valle, la energía básica `W_b` de cada servidor se mantiene y el ahorro procede de la parte dinámica dependiente de `U_v` y `f_i` (PDF p. 9, 11–12). El estudio no reduce peticiones ni llamadas; cualquier traslado a R2 sería inferencia y no se hace. |
| Límites | Energía modelada, no medida; `W_b` constante «for simplicity» (PDF p. 9). Comunicación intraservidor ignorada (PDF p. 4). Un núcleo por instancia (PDF p. 4). Sin energía de red. Trabajo futuro declarado: ráfagas de servicio y despliegue dinámico (PDF p. 14). No hay sección de amenazas a la validez. |

## No reportado

Medición física de potencia o energía; energía por petición o por servicio; energía de red; código de la implementación; amenazas a la validez.

Un porcentaje de este paper no es un resultado de la tesis. La táctica es operacional y no se convierte en regla de refactorización.
