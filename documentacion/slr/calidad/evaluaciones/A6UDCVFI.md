# Calidad · `A6UDCVFI` · primera evaluación

**Estudio:** Nguyen L. T. T., Ha, Le, Luong, Vo, Nguyen K. H. T., Nguyen A. T., Dao y Nguyen H. V. K. (2022), *BMDD: a novel approach for IoT platform (broker-less and microservice architecture, decentralized identity, and dynamic transmission messages)*, PeerJ Computer Science 8:e950.
**PDF leído:** adjunto `DMA4VANV` (`Nguyen et al. - 2022 - BMDD….pdf`), PDF pp. 1–53 (cuerpo pp. 1–47), versión publicada (PeerJ, DOI 10.7717/peerj-cs.950, CC BY 4.0, PDF p. 1).
**Tipo:** P, porque el aporte principal es una plataforma IoT propia (BMDD) validada con escenarios de prueba que la comparan con una arquitectura con broker MQTT.
**Bloque M:** aplica: afirma que gRPC con Kafka «reduces power consumption in comparison with MQTT protocol» (PDF p. 1) y «low power consumption» (PDF p. 46) sin informar ninguna cifra propia, por lo que M1–M6 puntúan 0.

| Ítem | Respuesta | Valor | Evidencia (PDF p. N) |
|---|---|---:|---|
| G1 | Sí | 1 | PDF p. 1: cinco contribuciones con propiedades comprobables frente a MQTT («enhances transmission rates, transmission reliability, and reduces power consumption in comparison with MQTT protocol»; «reduce single failure point… improve failover»). |
| G2 | Sí | 1 | (1) Plataforma IoT por capas (PDF pp. 21–34). (2) Entorno: EC2 de 1 vCPU, 1 GB, Ubuntu 16.04 (Tabla 2) y Raspberry Pi 3 modelo B (Tabla 3) (PDF p. 36). (3) Escala: de 500 a 700 usuarios concurrentes y hasta 100 000 mensajes (PDF pp. 37–40). |
| G3 | Parcial | 0,5 | PDF pp. 35–45: seis escenarios responden a carga, velocidad, autenticación, disponibilidad, mensajes dinámicos y seguridad; ninguno a la contribución (iv) sobre consumo de energía. Adecuado para parte de los objetivos. |
| G4 | Parcial | 0,5 | La conclusión «BMDD have an excellent performance as well as low power consumption» (PDF p. 46) no tiene datos de energía. El cuerpo se contradice en una cifra que no cambia la conclusión: 700 frente a 500 usuarios concurrentes (PDF p. 37), 600 frente a 400 (PDF p. 46) y «can be executed in 500 CCU» (PDF p. 46). |
| G5 | Parcial | 0,5 | PDF p. 35: «in this paper, we only use Amazon EC2 for implementing the proof-of-concept of the BMDD platform»; producción «beyond the scope». Mención de pasada, de un solo tipo. |
| G6 | No | 0 | Resumen (PDF p. 1): «reduces power consumption in comparison with MQTT protocol». El cuerpo solo mide CPU y RAM con htop (Tabla 4, PDF p. 40), no potencia ni energía. |
| P1 | Sí | 1 | PDF pp. 21–34: arquitectura por capas, servicios, protocolos, flujos de autenticación y autorización, entradas y salidas de cada servicio, con código fuente enlazado. |
| P2 | Sí | 1 | PDF pp. 35–45: seis escenarios con resultados (usuarios concurrentes sin error, rendimiento, RTT, tiempos de token, disponibilidad). |
| P3 | Sí | 1 | PDF pp. 37–42: comparación con la arquitectura con broker MQTT y con autenticación centralizada SSO (CAS), alternativas establecidas. |
| P4 | Sí | 1 | PDF p. 36: servicios en máquinas EC2 y pasarela en Raspberry Pi física. |
| P5 | No | 0 | PDF pp. 35–45: experimento comparativo sin ninguna medida de control de factores de confusión (orden, calentamiento, enfriamiento, aislamiento, máquina dedicada). |
| M1 | No | 0 | PDF pp. 35–45: sin cifra propia de energía o potencia. |
| M2 | No | 0 | Sin cifra propia de energía. |
| M3 | No | 0 | Sin cifra propia de energía. |
| M4 | No | 0 | Sin cifra propia de energía. |
| M5 | No | 0 | Sin cifra propia de energía. |
| M6 | No | 0 | Sin cifra propia de energía. |
| M7 | Sí | 1 | PDF pp. 29 y 48: enlaces impresos a los repositorios de código (`github.com/thanhlam2110/dynamic-message-server`, `…/bmdd-rbac-service`, `…/bmdd-collection-service`, entre otros). |

**Rigor (G + tipo):** 0,68 (7,5 / 11)
**Metrología (M):** 0,14 (1,0 / 7)
**Global:** 0,47 (8,5 / 18) → banda baja

**Observaciones:**
- Elegibilidad: se propone excluir (no-CI4). La energía aparece como beneficio lateral de la elección de protocolo, tomado de la literatura (Toldinas et al. para QoS-0 frente a QoS-2, PDF p. 3; multiplexación de HTTP/2, PDF p. 12), sin métrica, táctica evaluada ni herramienta; el propio texto fija el propósito de la evaluación en «prove BMDD can be implemented, microservices can communicate with each other, and test performance» (PDF p. 35). La ficha se completa por si los autores no confirman la exclusión.
- La puntuación de rigor (0,68) es alta para lo que el estudio sí evalúa (rendimiento, disponibilidad); la banda baja la produce el bloque M, que se aplica por la afirmación energética del resumen.
- El registro tenía en la papelera de Zotero un adjunto vacío; se leyó el PDF vigente (`DMA4VANV`).
