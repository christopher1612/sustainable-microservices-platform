# Fila de extracción · `J2CF6BGT`

**Estado:** admitida. Contrastados CCI, la frase de que más eficiencia energética no implica menos carbono, DeathStarBench como carga y el precio de 65 USD. La copia es arXiv. Los microservicios no son el objeto de una regla. Un múltiplo de carbono de este paper no es un resultado de la tesis.

**Paper:** Switzer, Marcano, Kastner y Pannuto. *Junkyard Computing: Repurposing Discarded Smartphones to Minimize Carbon.*  
**PDF local:** `/home/chris/Zotero/storage/7CDUFBEU/J2CF6BGT.pdf` (13 páginas; capa de texto leída con `pdftotext -layout -f N -l N`). Cabecera `arXiv:2110.06870v2 [cs.DC] 25 Oct 2022`. Las páginas citadas son las del PDF (1–13); coinciden con el folio impreso. Las páginas del proceedings ACM (`10.1145/3575693.3575710`) no se pueden verificar en esta copia. Puntos de las Figuras 1–9: no verificables en capa de texto (solo títulos, ejes y pies). No se usó la web. No se infiere lo que el paper no escribe.

Fuente de la fila: `documentacion/slr/protocoloExtraccion.md`.

| Campo | Registro |
|---|---|
| Clave y DOI | `J2CF6BGT`. DOI 10.1145/3575693.3575710 (handoff / Zotero / lista maestra). El PDF no imprime ese DOI. Imprime `arXiv:2110.06870v2` (PDF p. 1). Los DOI de las referencias son de otros trabajos. |
| Atributo verde | El paper nombra *carbon* / *carbon impact* / *carbon emissions* / *carbon footprint* / *carbon efficiency* / *carbon-aware*, *embodied carbon* / *manufacturing carbon*, *operational carbon*, *Computational Carbon Intensity* (CCI) y *smart charging*. Puede anclarse a intensidad de carbono / huella de carbono de cómputo (operacional + embodied). *Energy efficiency* y PUE aparecen para decir que no bastan: «Greater energy efficiency does not always imply a lower carbon footprint» (PDF p. 2). *Greenability*, SCI, agua u otro atributo verde de software: no reportado. Citas: «Minimize Carbon» (título, PDF p. 1); «Computational Carbon Intensity (CCI) measures the lifetime carbon impact of a device versus the lifetime useful compute it performs» (PDF p. 1); «Sustainability has operational and manufacturing facets» (PDF p. 11). |
| Métrica, unidad, fuente | Señal verde principal: CCI = (C𝑀 + C𝐶 + C𝑁) / ops de vida útil (PDF p. 4, eqs. 1–2). Unidades según *benchmark*: `gCO2/flop` o `mgCO2/flop`, `mgCO2/Mpixel`, `mgCO2/MTE` (Fig. 2, PDF p. 5); Table 4: `mgCO2-e/gflop`, `mgCO2-e/Mpixel`, `mgCO2-e/MTE` (PDF p. 9); Fig. 9: `CCI (CO2/request)` (PDF p. 11; prefijo no leíble). C𝑀 de LCA de fabricante; en reuso «C𝑀 = 0» (PDF p. 4). C𝐶 = CIgrid × energía; CIgrid en gCO2-e/kWh (solar 48, gas 602, media California 257) (PDF p. 7). Potencia en W: Table 2, USB power meter (teléfono), *plug-through power meter* (portátil), HPE iLO (ProLiant) (PDF p. 3). Energía: julios («133 kJ» diarios, batería «3 Ah (45 kJ)», PDF p. 7) y, en *smart charging*, % de CO2. El prototipo llama *consumed* / *measure* a la potencia del Pixel 3A (~1,7 W; diez dispositivos «17 W», PDF p. 11). El paper llama *estimate* a CCI de datacenter, PUE, potencia de EC2 y carbono de fabricación de c5.9xlarge (PDF p. 9 y 11). GeekBench (SGEMM, PDF Render, Dijkstra, Memory Copy) y DeathStarBench miden rendimiento, no carbono. Reuse Factor (RF, PDF p. 5, eq. 8) no es métrica energética. Energía por microservicio, contenedor o petición (salvo CCI/request de Fig. 9, no verificable): no reportada. |
| Clase | Mixta. Aporta (1) métrica CCI, (2) arquitectura de *junkyard computer* / *cloudlet* de teléfonos, (3) prototipo de diez Pixel 3A con Docker Swarm y (4) tácticas operacionales (carga inteligente, refrigeración, red, recambio de batería). Experimento y modelo, no catálogo de reglas de MSA ni revisión. |
| Condición de activación | Explícita para *smart charging*: cargar si la intensidad de carbono de la red cae bajo el percentil P del día anterior; «The device is charged if the battery level drops below 25%, regardless of grid conditions» (PDF p. 7). Ausente para una regla de refactorización de microservicios. Vaga para reutilizar frente a fabricar: comparan CCI y vidas útiles; p. ej. el clúster Nexus 4 es más eficiente en carbono que un servidor nuevo en SGEMM «for lifetimes less than 45 months» (PDF p. 9). Carga experimental *light-medium* de Dell (10 % / 35 % / 30 % / 25 %) (PDF p. 3). Latencia hipotética 50 ms / 100 ms (PDF p. 10) no es umbral de código. |
| Táctica y trade-off | Cambio propuesto: reutilizar smartphones de desecho como nodos de cómputo (*junkyard computers* / *cloudlet*) para no fabricar servidores nuevos, con CCI, *smart charging*, Ubuntu Touch, Docker Swarm y DeathStarBench (PDF p. 1 y 10). No es táctica de descomposición, *merge/split* ni patrón de MSA. Costo que el paper reconoce: más latencia de red entre teléfonos (PDF p. 10); batería inutilizable ~2 500 ciclos y recambio cada 1,23–2,3 años, 9–45 h de trabajo (PDF p. 7); WiFi inviable «beyond 30 devices» (PDF p. 7); *throttling* térmico y peor encaje en cómputo sostenido (PDF p. 6); MovieReviewing no escala (PDF p. 10); PUE 1,32 frente a 1,31 por más espacio físico (PDF p. 9); clúster Nexus 4 gasta más energía (456 W) que el PowerEdge (309 W) (PDF p. 9); TCO «not always aligned with carbon costs» (PDF p. 2); RF 0,85 (pantalla y sensores no se reusan) (PDF p. 5–6). Una táctica operacional no se convierte en regla de refactorización. Un % o un múltiplo de CO2 del paper no es un resultado de esta tesis. |
| Evidencia | Prototipo de diez teléfonos, microbenchmarks GeekBench, modelo CCI a escala *cloudlet* y *datacenter*, DeathStarBench frente a EC2 C5. Citas y páginas abajo. Un W, un % o un «× más carbon efficient» de este paper no es un resultado de la tesis. |
| Limitación declarada | Bloque «Assumptions and limitations» (PDF p. 5) y supuestos de las secciones 5–6. No hay sección de amenazas a la validez. Ver bloque. |
| Sirve a | Taxonomía (CCI; carbono operacional vs *embodied*; crítica de PUE / *energy efficiency*). Límite de medición (medidor USB / enchufe frente a iLO, LCA de fabricante, C𝑀 = 0 en reuso, estimación de potencia EC2). Capa operacional (*smart charging*, ventiladores, topología de red, recambio de batería). No a regla. |

## Evidencia (citas breves, páginas del PDF)

1. Objeto. «This project studies the ability to reuse smartphones as “junkyard computers.”» «We propose Computational Carbon Intensity—a performance metric that balances the continued service of older devices with the superlinear runtime improvements of newer machines.» «We develop a cloudlet of reused Pixel 3A phones. We analyze the carbon benefits of deploying large, end-to-end microservice-based applications on these smartphones.» (PDF p. 1)

2. Motivación de carbono. «manufacturing accounts for 70 − 85% of the lifetime carbon footprint of a smartphone» (PDF p. 1). «Greater energy efficiency does not always imply a lower carbon footprint, especially when efficiency is achieved via fast device turnover.» (PDF p. 2). «these economic costs are not always aligned with carbon costs.» (PDF p. 2)

3. Sujeto del prototipo. «a cloudlet of Pixel 3A smartphones. These smartphones were purchased on eBay for $65 USD.» «DeathStarBench, a benchmarking suite for cloud microservices» (PDF p. 1). «ten Google Pixel 3A and Pixel 3A XL phones» (PDF p. 10). Más adelante: «the initial $70 USD cost per Pixel 3A» (PDF p. 11). Esas dos cifras no se reconcilian; se registran.

4. Medición de potencia (método). «The phone’s power draw is measured via a USB power meter, which sits between the device and the power source. The laptop measurements use a plug-through power meter. We query the HPE iLO interface for the ProLiant servers.» (PDF p. 3). Table 2, 𝑃𝑎𝑣𝑔 *light-medium*: PowerEdge 308.7 W; ProLiant 199.1 W; Thinkpad 11.47 W; Pixel 3A 1.54 W; Nexus 4 1.78 W (PDF p. 4).

5. CCI. «Computational Carbon Intensity (CCI) is the CO2-equivalent released per unit of computation work.» (PDF p. 4). «when reusing a device, the carbon cost of manufacturing is considered already paid, i.e., C𝑀 = 0» (PDF p. 4). C𝐶 usa CIgrid y 𝐸 en julios (PDF p. 4, eq. 3). En un solo dispositivo no incluyen C𝑁 (PDF p. 4).

6. *Smart charging* y red. Umbral: percentil P del día anterior; recarga si batería < 25 % (PDF p. 7). Pixel 3A: «median carbon reduction of 7.22%»; ThinkPad: «median 4.03% reduction» (PDF p. 7). Pie de Fig. 4: un día de abril 2021, 7.98 % y 4.28 %; en el mes, medianas 7.22 % (DE 5.93 %) y 4.03 % (DE 2.2 %) (PDF p. 8). CIgrid California: solar 48, gas 602, media 257 gCO2-e/kWh (PDF p. 7). Na et al.: WiFi «not feasible […] beyond 30 devices» (PDF p. 7).

7. Escala *cloudlet* / *datacenter* (prosa; Fig. 5 no verificable). Equivalentes a un PowerEdge R740: 1 servidor nuevo; 17 ThinkPad + 17 *smartplugs* (~4 % ahorro); 20 ProLiant; 54 Pixel 3A (20 % red/gestión) + 54 *smartplugs* (~7 %) + 1 ventilador 500 W TDP; 256 Nexus 4 + 270 *smartplugs* + 2 ventiladores (PDF p. 8–9). «the Nexus 4 smartphone cluster, despite consuming more energy (456 W) than the new PowerEdge (309 W), is nonetheless still more carbon efficient for both the PDF Rendering and Dijkstra benchmarks.» SGEMM: Nexus 4 gana si la vida del servidor es «less than 45 months» (PDF p. 9). Datacenter 50 MW, 170 000 unidades; PUE 1.32 (teléfonos) vs 1.31 (servidores) (PDF p. 9). Table 4, tres años, mix de California: PowerEdge 0.598 / 0.394 / 15.4 frente a smartphone 0.292 / 0.021 / 0.691 en mgCO2-e por gflop / Mpixel / MTE (PDF p. 9).

8. DeathStarBench (rendimiento, no verde). Ubuntu Touch + kernel con BTRFS para Docker; Swarm; WiFi local (PDF p. 10). HotelReservation (Go/gRPC) y SocialNetwork (C++/Thrift). MovieReviewing: «did not scale well to multiple devices» (PDF p. 10). «The smartphone cloudlet has a higher tail and median latency across all throughputs» (PDF p. 10). Coste citado: cloudlet 1 027.60 USD / 3 años frente a c5.9xlarge 40 404 USD (PDF p. 11). Celdas de Fig. 7: no verificables.

9. Carbono del prototipo. «A Pixel 3A consumed approximately 1.7 W while hosting the hotel reservation system. Therefore, we assume that the ten-device system running at 17 W requires, at most, a single server fan.» Recargas «3.4 times a day»; baterías «every 2.1 years» (PDF p. 11). EC2: «It is impossible to know the actual power consumption of the EC2 instances»; dataset público: c5.9xlarge «140.7 W at 10% utilization, and 239 W at 50%»; usan 140.7 W; *manufacturing carbon* «1344 kg CO2-equivalent» (PDF p. 11). Tras tres años, el clúster vs c5.9xlarge: «18.9x more carbon efficient t for SocialNetwork-Write, 9.8x more carbon efficient for SocialNetwork-Read, and 12.6x more carbon efficient for HotelReservation» (PDF p. 11; la *t* suelta está en el PDF). Puntos de Fig. 9: no verificables.

10. Conclusión. «(1) For specific workloads, clusters of repurposed phones are cheaper and more carbon efficient than traditional servers.» «(3) Sustainability has operational and manufacturing facets; manufacturing dominates as operating trends towards zero with cleaner energy mixes.» «(4) Accurate LCA information is essential for carbon-based analyses» (PDF p. 11). «the energy efficiency of a device may be the least significant component of its environmental and human impact.» (PDF p. 11–12)

## Limitación declarada (el paper)

- CCI «does not account for the carbon footprint of human labor and transportation beyond initial manufacture» (PDF p. 5).
- Reuso con C𝑀 = 0; la fórmula alternativa (eq. 7) exige la primera vida, «we are working with used devices from eBay and have no visibility into their first lives» (PDF p. 5).
- CCI «does not capture other types of reuse» (cámara, micrófono, red) (PDF p. 5).
- Fracciones de Table 3: «It is difficult to find accurate numbers for the fractional contributions of each smartphone subcomponent»; ACT «only has estimates for ICs» (PDF p. 5).
- Microbenchmarks: «we assume that throughput scales linearly with CPU usage»; en la sección 6 «we no longer make this assumption» (PDF p. 5).
- GeekBench frente a SPEC: «unavailability and inaccessibility for mobile platforms» (nota 1, PDF p. 3).
- PUE: «simplifying assumptions of no personnel or windows» (PDF p. 9).
- Red de *cloudlet*: «We assume 0.1 Gbps for each cloudlet» (PDF p. 9).
- Solar 100 % y fuente 100 % libre de carbono: regímenes teóricos; la segunda «does not currently exist» (PDF p. 7).
- Potencia y carbono de EC2: «impossible to know»; «rough estimates based on benchmarking very similar hardware» (PDF p. 11).
- MovieReviewing no desplegado: «a limitation of […] the benchmark itself» (PDF p. 10).
- Recambio de batería: «this upkeep may become prohibitive for larger systems» (PDF p. 7).
- No hay sección *Threats to Validity*.

## Campos o subcampos no reportados

- DOI ACM `10.1145/3575693.3575710`, sede, año de proceedings y folios ACM en el cuerpo del PDF.
- Puntos numéricos de las Figuras 1–9 (capa de texto incompleta / corrupta en gráficos).
- *Greenability*, SCI, uso de agua, intensidad de carbono de *software* (SCI) o atributo de calidad verde de código.
- Energía o carbono por microservicio, por contenedor o por petición (salvo el eje `CO2/request` de Fig. 9, no verificable).
- RAPL, Scaphandre, PowerStat, Joular u otra sonda de software en el método.
- Condición de activación de una regla de refactorización (smell, umbral de código, granularidad).
- Táctica o patrón de MSA con nombre propio (BFF, *caching*, *merge/split*, etc.).
- Plataforma que una observación en ejecución con una recomendación de diseño de servicios.
- Sección de amenazas a la validez.
- Cómo se pasa de las lecturas del medidor USB a los 1,7 W / 17 W del prototipo (intervalo, agregación: no reportados).
- Reconciliación de 65 USD (PDF p. 1) con 70 USD (PDF p. 11) por Pixel 3A.

Los microservicios son la carga (DeathStarBench), no el objeto de una regla de diseño. Un W, un %, un kgCO2 o un «× carbon efficient» de este paper no es un resultado de la tesis.
