# Calidad · `AXWA9GHB` · primera evaluación

**Estudio:** Haddad, Kumarapeli, de Lusignan, Barman y Khaddaj (2025), *A Sustainable Future in Digital Health: Leveraging Environmentally Friendly Architectural Tactics for Sustainable Data Processing*, en Andrikopoulou et al. (eds.), *Intelligent Health Systems – From Technology to Data and Knowledge*, IOS Press, pp. 713–717.
**PDF leído:** adjunto `4U3BI6WF` (`AXWA9GHB.pdf`), PDF pp. 1–5, versión publicada (IOS Press, acceso abierto, doi:10.3233/SHTI250441, PDF p. 1).
**Tipo:** P, porque el aporte principal es un marco arquitectónico propio con una implantación piloto (autoescalador sostenible en Kubernetes).
**Bloque M:** aplica: afirma que el escalado dinámico «managed energy consumption effectively» (PDF p. 4) sin informar ninguna cifra propia, por lo que M1–M6 puntúan 0.

| Ítem | Respuesta | Valor | Evidencia (PDF p. N) |
|---|---|---:|---|
| G1 | Parcial | 0,5 | PDF p. 1: «This paper proposes a pilot architectural framework to evaluate the sustainability of a Big Healthcare Data (BHD) system… The goal is to enhance MSA's architectural tactics by incorporating environmentally friendly metrics». Objetivo genérico, sin pregunta ni hipótesis. |
| G2 | No | 0 | (1) Procesamiento de grandes datos sanitarios (PDF p. 1). (2) Entorno: solo «Kubernetes», «KEPLER and Kube-green» (PDF pp. 4–5), sin versiones ni hardware. (3) Escala: no se informa. Faltan dos elementos. |
| G3 | No | 0 | PDF p. 4: «A pilot implementation is conducted…»; «High-level performance testing demonstrated…», sin procedimiento, carga ni comparación. Diseño no descrito. |
| G4 | No | 0 | PDF pp. 4–5: «the dynamic scaling mechanism managed energy consumption effectively, particularly during the scaling-in process» y «Our solution enables scalable and environmentally sustainable healthcare data processing» sin ningún dato propio. |
| G5 | No | 0 | PDF pp. 4–5: se mencionan barreras de adopción de la TI verde en general (formación, costes) y trabajo futuro, no limitaciones del estudio. |
| G6 | No | 0 | Resumen (PDF p. 1): «This approach demonstrates how sustainability-driven metrics can be applied at different abstraction levels to estimate environmental impact». El cuerpo no muestra ninguna estimación (PDF pp. 3–5). |
| P1 | Parcial | 0,5 | PDF pp. 2–4: Figs. 1–4 y descripción del autoescalador a alto nivel; sin entradas, salidas, umbrales ni supuestos. |
| P2 | Parcial | 0,5 | PDF p. 4: implantación piloto con «high-level performance testing», sin resultados medibles. |
| P3 | No | 0 | PDF p. 4: sin comparación. |
| P4 | No | 0 | PDF p. 4: piloto sin hardware ni sistema identificado. |
| P5 | NA | — | No hay experimento comparativo. |
| M1 | No | 0 | PDF pp. 4–5: KEPLER se nombra como fuente de métricas para el escalado, pero no hay ninguna cifra propia de energía. |
| M2 | No | 0 | Sin cifra propia de energía. |
| M3 | No | 0 | Sin cifra propia de energía. |
| M4 | No | 0 | Sin cifra propia de energía. |
| M5 | No | 0 | Sin cifra propia de energía. |
| M6 | No | 0 | Sin cifra propia de energía. |
| M7 | No | 0 | PDF pp. 1–5: no hay enlace a código ni a datos. |

**Rigor (G + tipo):** 0,15 (1,5 / 10)
**Metrología (M):** 0,00 (0,0 / 7)
**Global:** 0,09 (1,5 / 17) → banda baja

**Observaciones:**
- Elegibilidad: señalado como posible exclusión por CI4 (dudoso). Se propone incluir: aporta una táctica operacional ligada a un atributo verde (autoescalado con métricas energéticas de KEPLER, PDF pp. 4–5). No cae en CE3: el objeto es la táctica de la arquitectura de microservicios, no una infraestructura de dominio. La falta de método y datos se recoge aquí.
- G6: duda entre No y Parcial (el resumen no da cifras; su «demonstrates how» puede leerse como descripción del marco); se elige No (regla 3). Con Parcial, global 0,12, banda baja.
