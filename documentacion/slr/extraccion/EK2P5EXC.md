# Fila de extracción · `EK2P5EXC`

**Estado:** admitida. El 99 % es de estructuras de datos, no de microservicios. La Tabla 12 y la página 10 no se reconcilian. No es una regla. Contrastados DOI `10.1016/j.procs.2025.09.461`, CodeCarbon + Intel Power Gadget, kg CO2 de las Tablas 2–12, Table 12 −29,05 %, y §4 *Limitations of the study*. No se reabre el cribado. Un porcentaje del paper no es un resultado de esta tesis.

**Paper:** Olariu, Haivas y Alboaie. *Sustainable Cloud Migration: An Analysis of Environmental Impacts and Strategic Optimizations.* 29th International Conference on Knowledge-Based and Intelligent Information & Engineering Systems (KES 2025).  
**PDF local:** `/home/chris/Zotero/storage/ZXZUUTDU/EK2P5EXC.pdf` (10 páginas; capa de texto leída con `pdftotext -f N -l N -layout`). Las citas usan la página del PDF (1–10). Cabecera Procedia: *Procedia Computer Science 270 (2025) 3362–3371*. Folios 3363–3371 impresos en PDF p. 2–10. El folio suelto 3362 no aparece como número de página en PDF p. 1 (sí el rango 3362–3371). Figuras 1–6: diagramas; valores internos no leíbles en capa de texto. No se usó la web. No se infiere lo que el paper no escribe.

Fuente de la fila: `documentacion/slr/protocoloExtraccion.md`.

| Campo | Registro |
|---|---|
| Clave y DOI | `EK2P5EXC`. DOI 10.1016/j.procs.2025.09.461, impreso al pie de PDF p. 1. |
| Atributo verde | El paper nombra *environmental sustainability*, *energy consumption*, *resource utilization*, *carbon emissions*, *green footprint*, *carbon footprint*, *carbon output*, *carbon neutrality* y *CO2 emissions*. Puede anclarse a emisiones / huella de carbono. *Energy consumption* es lente del abstract, no la unidad de las tablas. No define un atributo de calidad verde ni lo mapea a una taxonomía. *Greenability*, SCI: no reportado. Agua: solo metas de proveedor y la cita de 700.000 litros de GPT-3 (PDF p. 2), no medida. Citas: «energy consumption, resource utilization, and carbon emissions, uncovering the "green footprint"» (PDF p. 1); Keywords: «Carbon Neutrality; … CodeCarbon; … Microservices; Monolith» (PDF p. 2). |
| Métrica, unidad, fuente | Señal de los experimentos: «CO2 emissions, execution times, and resource utilization» (PDF p. 2). Unidad impresa: `Duration (sec)`, `Emissions (kg CO2)`, `Emissions Rate (kg/s)` (Tablas 2–12, PDF p. 4–9). Herramienta: CodeCarbon [8]; «calculates energy usage and CO2 emissions using the carbon intensity of electricity per cloud region or country or a mix of energy types … by position on the globe» (PDF p. 2). Banco: «Intel Core i7-4720HQ CPU with 2.60GHz (8 CPUs) and 12GB RAM DDR3»; «47 TDP was added to the library»; «Intel(R) Power Gadget [9] was installed to measure CPU usage and properties. Codecarbon uses the tool to analyse energy usage and properties» (PDF p. 3). El paper dice *measure* del efecto/emisiones y de Power Gadget, y *calculates* de CodeCarbon. Intensidad de carbono (región, país o mix) usada: no reportada. Unidad de la energía que CodeCarbon calcula (J, kWh): no reportada. CPU/memoria cuantificada: no reportada (solo cualitativa en archivos mapeados). Scaphandre, RAPL, joules, SCI, energía por microservicio/contenedor/petición: no reportado. |
| Clase | Mixta. Ocho montajes experimentales de código, datos, BD, caché, frameworks y un contraste *monolith vs microservices* (Tabla 1, PDF p. 3; §3, PDF p. 4–9). No entrega plataforma. No es revisión. No es solo medición: compara tácticas. |
| Condición de activación | Vaga. No hay umbral numérico, smell ni métrica estática que dispare un cambio. Condiciones que el paper escribe: arquitectura «depending on the context of their deployment» (PDF p. 1); SQL frente a ORM «especially when there are more complex queries» (PDF p. 6); índices «mainly on some specific fields that are part of some more complex queries» (PDF p. 6); NoSQL «especially when denormalization is applicable» (PDF p. 7); caché «storing frequently requested outputs» (PDF p. 7). Carga del *load test* de §3.7–3.8 (usuarios, req/s): no reportada. |
| Táctica y trade-off | Cambios que el paper ensaya: (1) versión nueva de Pandas; (2) HashSet frente a lista; (3) *memory-mapped files* frente a `readlines`; (4) SQL directo frente a ORM; (5) índices; (6) MongoDB/denormalización frente a SQL; (7) caché Redis; (8) Flask frente a Django; (9) microservicios frente a monolito (Tablas 2–12). Costo que el paper reconoce: *memory-mapped* «increased CPU and memory usage» (Tabla 1, PDF p. 3) / «utilizes more significant hardware resources» (PDF p. 5); microservicios «can become too complex, requiring extensive research on specific architectures» (PDF p. 9); cierre: «While microservices offer flexibility, they may not always be more efficient than monolithic architectures» (PDF p. 10). Una táctica operacional o de código no se convierte en regla de refactorización. Un porcentaje del paper no es un resultado de esta tesis. |
| Evidencia | Experimentos locales con CodeCarbon, Tablas 2–12. Citas y páginas abajo. Páginas PDF 1–10 verificadas. Valores internos de Fig. 1–6: no verificables en capa de texto. |
| Limitación declarada | §4 *Limitations of the study* (PDF p. 9): hay que aplicar los hallazgos a un proyecto real. No hay sección de amenazas. Ver bloque. |
| Sirve a | Taxonomía (emisiones/huella de carbono; CodeCarbon; monolito vs microservicios como decisión de estilo). Límite de medición (CodeCarbon *calculates* desde intensidad de carbono; Power Gadget *measure*; kg CO2; región no reportada; banco i7 portátil). No a regla. Capa operacional de un sistema en ejecución: no reportada como aporte evaluado (*right-sizing* y *limiting test environments* solo en el abstract, PDF p. 1). |

## Evidencia (citas breves, páginas del PDF)

1. Objeto. «This paper explores the sustainability implications of transitioning from on-premises infrastructure to cloud-based solutions.» (PDF p. 1). «Using the CodeCarbon tool, we focused on illustrating that design and architectural optimizations at the application level can lead to up to 99% emission reductions.» (PDF p. 1). El abstract llama *thesis* a la contribución (PDF p. 1).

2. Identificadores. Título *Sustainable Cloud Migration: An Analysis of Environmental Impacts and Strategic Optimizations*; autores Florin Olariu, Daniel Haivas, Lenuța Alboaie; KES 2025 (PDF p. 1). DOI `10.1016/j.procs.2025.09.461` (PDF p. 1). Keywords: «Cloud Computing; Carbon Neutrality; SQL; NoSQL; CodeCarbon; Cloud Migration; Microservices; Monolith.» (PDF p. 2).

3. Método. «environmental impacts measured by CO2 emissions, execution times, and resource utilization. To be able to measure the effect and emissions, we configured the CodeCarbon tool [8].» (PDF p. 2). «Codecarbon calculates energy usage and CO2 emissions using the carbon intensity of electricity per cloud region or country» (PDF p. 2). Banco y sonda: i7-4720HQ, 12 GB DDR3; «47 TDP was added to the library»; Power Gadget «to measure CPU usage»; «Codecarbon uses the tool to analyse energy usage and properties» (PDF p. 3).

4. Tabla 1 (PDF p. 3), resultados que el paper resume: Pandas «−99.40%» emisiones y «−72.64%» tiempo; HashSet «over 99.98%» emisiones; *memory-mapped* «emissions by 48.13%» «although they increased CPU and memory usage»; SQL vs ORM «−68.88%»; índices «over 30%»; NoSQL «−95.04%» emisiones y «−92.97%» duración; Redis «emissions by 52.33%»; Flask/Django «minimal differences»; «Microservices execute faster with 15% and emit 29% less emissions.» El encabezado habla de «seven studies»; la Tabla 1 tiene siete filas (la de BD agrupa tres subestudios).

5. Código y datos (PDF p. 4). Tabla 2, Pandas: 0,93 s / 0,0000007190 kg CO2 frente a 0,26 s / 0,0000000290; «−99.40%». Tabla 3, Duplicate Problem, 25.000 elementos: array 14,64 s / 0,0000136845 kg; HashSet 0,01 s / 0,0000000026 kg; «−99.98%».

6. Archivos (PDF p. 4–5). Cuerpo: tiempo «over 50%»; «the emission rate was reduced by merely 24%». Tabla 4: `readlines` 3,09 s / 0,0000042562 kg; mmap 1,42 s / 0,0000022078 kg; mejoras −54,20 % / −48,13 % / −24,07 % (rate). Se registran cuerpo y tabla; no se reconcilian.

7. ORM vs SQL e índices (PDF p. 5–6). PostgreSQL; 1.000 usuarios, 100 productos, 100 pedidos/usuario, 10 productos/pedido (PDF p. 5). Tabla 6: ORM 4,94 s / 0,0000075214 kg; SQL 1,70 s / 0,0000023404 kg; «−68.88%» emisiones. Cuerpo: «faster (over 60%) and emitted fewer emissions (over 40%)» (PDF p. 6). Tabla 8: sin índice 0,44 s / 0,0000004986 kg; con índice 0,31 s / 0,0000003030 kg; «−39.23%» emisiones.

8. NoSQL y caché (PDF p. 7–8). Tabla 9 etiqueta «SQL query (with index)» con 1,70 s / 0,0000023404 kg (los números de Tabla 6, no los de Tabla 8) frente a NoSQL 0,12 s / 0,0000001161 kg; «−95.04%». Redis, Tabla 10: SQL con índice 0,31 s / 0,0000003030 kg; caché 0,16 s / 0,0000001444 kg; «−52.33%». «a cache layer for the database may enhance carbon emissions» (PDF p. 8).

9. Frameworks (PDF p. 8). Fibonacci; Waitress; «bash script … or … Apache JMeter». Tabla 11: Flask 133,71 s / 0,0001509771 kg; Django 133,65 s / 0,0001491450 kg; «−1.21%». «choosing a web framework doesn't significantly improve communication» (PDF p. 8).

10. Monolito vs microservicios (PDF p. 9). «All three APIs and Identity Providers were merged into one API, and the gateway was removed. The monolith still depends on the Redis cache, Mongo, and PostgreSQL databases.» Título de Tabla 12: «same number of ingress worker threads». Filas: Monolith «20 worker threads» 23,61 s / 0,0000472373 kg; Microservices «35 worker threads» 19,83 s / 0,0000335135 kg; «−29.05%» emisiones. Cuerpo: «20 worker threads on the gateway and 3 APIs»; «The monolith has 20 worker threads, equivalent to the gateway entry point»; «microservices execute faster with 15% and emit 29% less emissions.» «The choice of working threads is crucial.» Título, etiquetas 20 vs 35 y prosa no se reconcilian.

11. Cierre. «Despite the complexity of the split, microservices are more efficient and environmentally friendly» (PDF p. 9). Conclusiones: «While microservices offer flexibility, they may not always be more efficient than monolithic architectures» (PDF p. 10). Se registran ambas frases.

## Limitación declarada (el paper)

- «Applying these findings to a real-world project is essential to achieving more accurate and actionable results.» (PDF p. 9)
- «This real-world application will validate our research» (PDF p. 9)
- Amenazas a la validez, repeticiones, región de intensidad de carbono, verificación de CodeCarbon con otra herramienta: no reportado.

## Campos o subcampos no reportados

- *Greenability*, SCI, intensidad de carbono usada (región/país/mix) y uso de agua medido (solo cita [7] de GPT-3, PDF p. 2).
- Unidad de energía (J, kWh) en resultados; energía por microservicio, contenedor o petición.
- Scaphandre, RAPL u otra sonda distinta de CodeCarbon / Power Gadget.
- Condición de activación explícita (umbral, smell, carga en req/s).
- Número de repeticiones, calentamiento y plan de carga de §3.8.
- CPU % o memoria cuantificados (el paper afirma *resource utilization* y un aumento cualitativo en mmap).
- Sección de amenazas a la validez.
- Folio suelto 3362 como número de página en PDF p. 1.
- Valores internos de las Figuras 1–6.
- Reconciliación de: Tabla 12 «same number» frente a 20 vs 35 hilos; Tabla 9 «with index» con cifras de Tabla 6; −68,88 % de Tabla 6 frente a «over 40%» del cuerpo; «up to 99%» del abstract (optimización de aplicación) frente al −29 % de arquitectura; PDF p. 9 (microservicios más eficientes) frente a PDF p. 10 (pueden no serlo).

Un kg CO2 o un porcentaje de las Tablas 2–12 no es un resultado de esta tesis. El contraste monolito/microservicios no se copia como regla de refactorización.
