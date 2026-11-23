# Fila de extracción · `NWDYEGS9`

**Estado:** ficha ligera (enmienda E4.1), extraída a texto completo el 2026-11-14; elegibilidad: incluido (táctica operacional, regla E4.3(b): número de instancias, colocación y enrutamiento de peticiones dentro de una red MEC de diez nodos edge de un solo nivel). Caso de frontera con CE4, ver «Límites». Inclusión confirmada por los autores el 2026-11-18 (E2.3; `documentacion/slr/elegibilidad/confirmaciones.csv`). Preguntas: P1, P2.

**Armonización E4.3-bis (2026-11-14):** se mantiene incluido. La aclaración E4.3-bis del protocolo resuelve la frontera anotada en «Límites»: red MEC de un solo nivel (PDF p. 10) con la energía como objetivo conjunto (PDF p. 1), E4.3(b).

**Paper:** Liangyuan Wang, Zetong Wen, Hanfang Ge, Menglan Hu, Jiaxiang Xu, Kai Peng, Chao Cai y Zehui Xiong, 2025. *Energy–Latency-Aware Microservice Orchestration in Edge Computing via Node Ranking Matrix and Proportional Routing.* IEEE Internet of Things Journal 12(23), 1 de diciembre de 2025, pp. 51597 y ss. Huazhong University of Science and Technology y otros (PDF p. 1).  
**PDF:** adjunto de Zotero `QA9VFUV2` (`NWDYEGS9.pdf`), hijo de `NWDYEGS9` en la biblioteca de grupo; corresponde al título del registro. 14 páginas, versión del editor descargada de IEEE Xplore. Folio impreso = PDF p. N + 51596. Capa de texto; interiores de las figuras 3–8 no leídos como cifra salvo lo que imprime el cuerpo. No se usó la web. No se infiere lo que el paper no escribe.

| Campo | Registro |
|---|---|
| Clave y DOI | `NWDYEGS9` · 10.1109/JIOT.2025.3615211 (PDF p. 1). Recibido 20-08-2025, aceptado 22-09-2025 (PDF p. 1). |
| Qué propone o mide | NRMA: heurística que despliega instancias de microservicios en los nodos de mayor rango según una matriz de centralidad y métricas de energía, y enruta las peticiones de forma proporcional al número de instancias desplegadas; el modelo de latencia usa redes de colas con varias instancias por microservicio (PDF p. 1–3). |
| Subtipo operacional | Réplicas (número de instancias por microservicio) más scheduling y enrutamiento en el clúster edge (PDF p. 2–3). |
| Fuente de la energía | **Simulación con modelo.** Energía de reposo por servidor encendido más una energía de propagación constante por enlace, W_sta = ΣW_server + ΣW_port (ec. 14, PDF p. 6), y energía de proceso lineal en la utilización de CPU entre W_p,idle y W_p,max (ec. 15–17, PDF p. 6); W = W_sta + W_pro (PDF p. 6). Parámetros tomados de las trazas públicas de microservicios de Alibaba 2021 y 2022 (PDF p. 10). Sin instrumento de energía. |
| Comunicación y energía de red | La comunicación entre nodos entra en la latencia (propagación) y en el enrutamiento (PDF p. 1, 12). La energía de red es un término **constante** por enlace (W_port, ec. 14, PDF p. 6): no depende del número de llamadas ni de los bytes. Los autores dejan como trabajo futuro separar la energía de la interfaz de red, la memoria y el hardware IoT (PDF p. 12). |
| Unidad funcional | No hay por petición: energía total de la red edge (ec. 18, PDF p. 6 y 10). |
| Resultado principal | Frente a DRS, BFD y Greedy: latencia 81,5 %, 81,3 % y 81,0 % menor al variar el número de peticiones (PDF p. 10); con tasa de llegada de 6 a 7, energía 36,5 %, 36,5 % y 36,9 % menor (PDF p. 11). Al aumentar los nodos, la energía total sube por el consumo en reposo (PDF p. 11). Promedio de más de 200 ejecuciones independientes (PDF p. 10); dispersión y pruebas estadísticas: no reportadas. |
| Varía la carga | Sí: peticiones de 20 a 100, tasa de llegada de 3 a 7 (Poisson), longitud de la cadena de 3 a 7 y nodos de 8 a 16 (PDF p. 10–11). |
| Sistema y banco | Red MEC simulada de diez nodos edge, un servidor de 20 núcleos por nodo, 40 peticiones por defecto que recorren de tres a cinco instancias (PDF p. 10). Sin sistema de microservicios desplegado. |
| Artefactos | Código: no reportado. Trazas de Alibaba citadas (PDF p. 10, 12). |
| Preguntas que informa | P2 (táctica operacional; condición de activación ausente, la decide la heurística). P1 solo como energía modelada de la red edge. |
| Relación con las reglas y guardas | Ninguna regla R1–R5 ni guarda. Interesa como límite de modelo: al tratar la energía de enlace como constante (ec. 14, PDF p. 6), el volumen de comunicación no cambia la energía y solo cuenta a través de la CPU; con ese modelo no se puede evaluar R2 ni R4, y los propios autores señalan la energía de la interfaz de red como pendiente (PDF p. 12). |
| Límites | Simulación con parámetros extraídos de trazas, sin despliegue; energía de modelo lineal, no medida. Frontera con CE4: los nodos son sitios MEC conectados por interfaces de estación base (PDF p. 6) y el problema es dónde se ejecutan las instancias; entra porque E4.3(a) restringe CE4 a la colocación «entre niveles» y aquí hay un solo nivel. Si los autores leen «edge genérico» como un clúster y no como una red de sitios, pasa a CE4. Limitaciones declaradas: modelo de energía centrado en CPU y reposo (PDF p. 12). Mismo grupo que `R3BKH983`, con objeto y método distintos: no es duplicado. |

## Evidencia (citas breves, páginas del PDF)

1. Objeto. «this article proposes an energy–latency balanced microservice orchestration method to jointly minimize service latency and energy usage» (PDF p. 1).
2. Energía de enlace. «service nodes communicate with surrounding nodes through base station interfaces, resulting in a defined propagation energy consumption Wport between nodes» (PDF p. 6).
3. Montaje. «This study considers a connected service mesh to simulate an MEC network consisting of ten edge nodes» (PDF p. 10).
4. Resultado. «at an arrival rate interval of [6–7], our proposed algorithm achieves energy savings of 36.5%, 36.5%, and 36.9% compared to DRS, BFD, and greedy algorithms, respectively» (PDF p. 11).
5. Trabajo futuro. «In future work, we will refine the energy model to separately capture network interface, memory, and IoT-specific hardware energy in addition to the current CPU-focused and standby categories» (PDF p. 12).
