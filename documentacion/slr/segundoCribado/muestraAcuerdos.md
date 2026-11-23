# Muestra de acuerdos para revisión de los autores

Generado por `kappa.py`. Muestra aleatoria simple del 10 % de los acuerdos en la variable principal, redondeado hacia arriba: 26 de 254. Los acuerdos se ordenan por clave y se extraen con `random.Random(20261114).sample`.

Revisada por los autores el 2026-11-18: 24 confirmados y 2 en que discrepan (`QWHKM7JW` y `RPULKEBA`, que pasaron en los dos cribados y debieron excluirse en título y resumen). Los dos ya están excluidos a texto completo con el mismo criterio, así que en el escenario de las decisiones propuestas no cambia ningún incluido (`RPULKEBA` es uno de los que volverían en el escenario sin exclusiones de los 46 previos). La revisión de la muestra no reabre decisiones: los dos se dejan en la caja de excluidos a texto completo (`../sintesis/contabilidadPrisma.md` §4). En dos acuerdos de exclusión el código que corresponde es otro (`UJNHCQDA`: no-CI4; `JSP7B23R`: CE6), sin efecto en la decisión.

| Id | Clave | Paquete | Decisión común | Criterio primero | Criterio segundo | Revisión de los autores | Motivo |
|---|---|---|---|---|---|---|---|
| C25 | `UJNHCQDA` | calibracion | no pasa | CE3 | no-CI4 | confirmado | No pasa. La energía solo es propiedad del canal LoRa; el código que corresponde es no-CI4, no CE3: la arquitectura edge/fog es genérica y ningún dominio domina. |
| WA07 | `2VLF64YC` | ola1-A | no pasa | no registrado | no-CI3 | confirmado | No pasa, no-CI3. El resumen trata del aprovisionamiento predictivo de máquinas virtuales; los microservicios solo están en el título. |
| WA16 | `3J75RDXS` | ola1-A | pasa | no aplica | CI1–CI5 | confirmado | Pasa. Compara en energía medida (Powerstat) monolito y microservicios: decisión de arquitectura evaluada. |
| WA30 | `5SVHHHTC` | ola1-A | no pasa | no registrado | CE3 | confirmado | No pasa, CE3. Domina la manufactura automotriz; el análisis de consumo es una función de la plataforma. |
| WA35 | `72D7PPTR` | ola1-A | no pasa | no registrado | CE3 | confirmado | No pasa, CE3. Edificio inteligente; la energía es la de las instalaciones, no la del software. |
| WB01 | `GMAVJ4JT` | ola1-B | no pasa | no registrado | CE3 | confirmado | No pasa, CE3. Domina la red de UAV y la energía queda para trabajo futuro. |
| WB02 | `GSMNRP77` | ola1-B | no pasa | no registrado | CE3 | confirmado | No pasa, CE3. Consumo de iluminación y climatización de oficinas. |
| WB13 | `J2CF6BGT` | ola1-B | pasa | no aplica | CI1–CI5 / no-CI3 | confirmado | Pasa como frontera: métrica de carbono con aplicaciones de microservicios desplegadas. Que el texto completo lo excluya por no-CI3 no hace errónea la decisión de título y resumen. |
| WB16 | `JSP7B23R` | ola1-B | no pasa | no registrado | CI4 | confirmado | No pasa. «Sustainable» es mantenibilidad y el resumen no nombra energía ni carbono, así que el código que corresponde es CE6, no el CI4 que anota el segundo cribado. |
| WB24 | `KJ2WJL46` | ola1-B | pasa | no aplica | CI1–CI5 | confirmado | Pasa. Modelo de energía y planificación de la actualización de microservicios en Kubernetes. |
| WB31 | `LMZZLYG5` | ola1-B | pasa | no aplica | CI1–CI5 / CE4 | confirmado | Pasa. Reprogramación en una red edge con la energía como restricción y métrica. |
| W2A16 | `9E5UI9BK` | ola2-A | pasa | no aplica | CI1–CI5 | confirmado | Pasa. Modelo GSPN que cuantifica el consumo eléctrico de microservicios. |
| W2A18 | `9NQPJE64` | ola2-A | pasa | no aplica | CI1–CI5 | confirmado | Pasa. Estrategias de reducción de energía por arquitectura, con los microservicios como una de cinco. |
| W2B01 | `MWAE6KKH` | ola2-B | pasa | no aplica | CI1–CI5 | confirmado | Pasa. Orquestación de microservicios en edge con la energía como objetivo y número mínimo de instancias. |
| W2B22 | `QWHKM7JW` | ola2-B | pasa | no aplica | CI1–CI5 | discrepa | Debió excluirse por CE4 en título y resumen: orden de aprovisionamiento en el continuo edge-nube, con la potencia solo como resultado (6 %), igual que 9EPN65BA en la adjudicación. Sin efecto en los incluidos: ya está excluido por CE4 a texto completo. |
| W2B26 | `RPULKEBA` | ola2-B | pasa | no aplica | CI1–CI5 / no-CI4 | discrepa | Debió excluirse por no-CI3 en título y resumen: el objeto son frameworks REST y entornos de ejecución, y los microservicios solo se nombran como ejemplo de lo que permite REST (regla 3 de la calibración). Ya está excluido por no-CI3 a texto completo. |
| W2B28 | `RVE7T2JD` | ola2-B | no pasa | no registrado | no-CI4 | confirmado | No pasa, no-CI4. La eficiencia energética solo figura entre los desafíos; validado en agricultura. |
| W2B30 | `SH73UQ4Z` | ola2-B | pasa | no aplica | CI1–CI5 / no-CI4 | confirmado | Pasa como frontera: el título declara un aprovisionamiento consciente de la energía verde y el resumen incluye precio y suministro de energía en el problema, aunque los resultados solo den costo. |
| W3A24 | `ELY9YAAQ` | ola3-A | pasa | no aplica | CI1–CI5 | confirmado | Pasa. Herramienta y modelos validados para estimar energía y emisiones de aplicaciones de microservicios. |
| W3A27 | `F7QU7NSA` | ola3-A | pasa | no aplica | CI1–CI5 | confirmado | Pasa. Aprovisionamiento de microservicios con la potencia como objetivo, en DeathStarBench. |
| W3A29 | `FAVG79I3` | ola3-A | no pasa | no registrado | no-CI3 | confirmado | No pasa, no-CI3. Plataforma IoT de bombas; el resumen no nombra microservicios. |
| W3A39 | `G6924WJS` | ola3-A | no pasa | no registrado | CE3 | confirmado | No pasa, CE3. Domina el control de la energía distribuida (red eléctrica). |
| W3B04 | `U6I7ZPXR` | ola3-B | no pasa | no registrado | no-CI3 | confirmado | No pasa, no-CI3. Planificación de tráfico edge-nube; el resumen no nombra microservicios. |
| W3B07 | `UEGZCAUF` | ola3-B | pasa | no aplica | CI1–CI5 | confirmado | Pasa. Detección de anomalías y causa raíz de la energía en sistemas de microservicios. |
| W3B27 | `Y2HZD6TC` | ola3-B | pasa | no aplica | CI1–CI5 | confirmado | Pasa. Predicción de la potencia de las decisiones de planificación en Kubernetes a partir de métricas por contenedor. |
| W3B33 | `YKQZEVWK` | ola3-B | pasa | no aplica | CI1–CI5 | confirmado | Pasa. Elasticidad proactiva de microservicios con la energía como objetivo. |
