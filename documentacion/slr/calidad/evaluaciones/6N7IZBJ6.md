# Calidad · `6N7IZBJ6` · primera evaluación

**Estudio:** Ratra, Seth y Uppuluri (2025), *Energy-Efficient Microservices Architecture for Large-Scale E-Commerce Platforms*, IEEE Conference on Technologies for Sustainability (SusTech).
**PDF leído:** adjunto `4WM9CK47` (`6N7IZBJ6.pdf`), PDF pp. 1–8, versión publicada (pie de IEEE con DOI 10.1109/SusTech63138.2025.11025688, PDF p. 1).
**Tipo:** P, porque el aporte principal es una arquitectura propuesta (híbrida edge-nube con gestión por IA); es un artículo de visión sin validación propia, que el instrumento clasifica como P con P2–P4 en 0.
**Bloque M:** aplica: afirma ahorro de energía («Testing on the ground has proven the architecture to save energy consumption», PDF p. 1) sin informar ninguna cifra propia, por lo que M1–M6 puntúan 0.

| Ítem | Respuesta | Valor | Evidencia (PDF p. N) |
|---|---|---:|---|
| G1 | Parcial | 0,5 | PDF p. 1: «This paper addresses these problems by recommending an innovative energy-efficient microservices architecture for large-scale e-commerce platforms». Objetivo genérico, sin pregunta ni hipótesis. |
| G2 | No | 0 | (1) Comercio electrónico a gran escala (PDF p. 1). (2) Entorno y (3) escala: no se informan en ninguna sección (PDF pp. 1–7). Faltan dos elementos. |
| G3 | No | 0 | PDF pp. 2–7: no hay método propio; la sección «Simulation and Results» (PDF pp. 4–5) resume resultados de otros artículos (Zheng et al.; EPOS Fog; IOMVT). Se afirma ahorro de energía sin comparación propia. |
| G4 | No | 0 | PDF pp. 4–7: los hallazgos se apoyan en datos ajenos o en argumentación; el propio texto marca pasajes como «[not from sources, analogy]» y «[not from sources, inference]» (PDF p. 5). |
| G5 | Parcial | 0,5 | PDF p. 6, sección VIII «Challenges and Limitations»: complejidad de implantación, escalabilidad de los nodos edge y seguridad de los datos; son limitaciones de aplicabilidad de la arquitectura, de un solo tipo, no de la validez del estudio. |
| G6 | No | 0 | Resumen (PDF p. 1): «Testing on the ground has proven the architecture to save energy consumption at high-demand times such as Black Friday». El cuerpo no contiene ninguna prueba propia (PDF pp. 4–7). |
| P1 | Parcial | 0,5 | PDF pp. 2–4: arquitectura de cuatro capas (Fig. 1) y componentes descritos en alto nivel, sin entradas, salidas ni supuestos. |
| P2 | No | 0 | PDF pp. 4–5: no hay validación propia; solo resultados de otros trabajos. |
| P3 | No | 0 | Sin validación, no hay comparación. |
| P4 | No | 0 | Sin validación. |
| P5 | NA | — | No hay experimento comparativo. |
| M1 | No | 0 | PDF pp. 1–7: sin cifra propia de energía. |
| M2 | No | 0 | Sin cifra propia de energía. |
| M3 | No | 0 | Sin cifra propia de energía. |
| M4 | No | 0 | Sin cifra propia de energía. |
| M5 | No | 0 | Sin cifra propia de energía. |
| M6 | No | 0 | Sin cifra propia de energía. |
| M7 | No | 0 | PDF pp. 1–8: no hay enlace a código ni a datos. |

**Rigor (G + tipo):** 0,15 (1,5 / 10)
**Metrología (M):** 0,00 (0,0 / 7)
**Global:** 0,09 (1,5 / 17) → banda baja

**Observaciones:**
- Elegibilidad: señalado como posible exclusión por CI4 o CE1. Se propone incluir: es un artículo completo (no editorial, nota ni resumen), y aporta tácticas para el atributo verde (diseño de microservicios consciente de la energía, escalado predictivo, enrutamiento consciente del contexto; PDF pp. 3–4). La ausencia de validación propia se recoge aquí.
- Las marcas «[not from sources, analogy]» y «[not from sources, inference]» impresas en el PDF (p. 5) indican que parte del texto de resultados no procede de las fuentes citadas; se anota como hecho del texto, sin inferir su origen.
- G5: duda entre Parcial y No (limitaciones de la propuesta, no del estudio); se queda en Parcial porque el ítem admite limitaciones «de un solo tipo». Con No, global 0,06, banda baja.
