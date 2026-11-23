# Calidad · `ZI97FKET` · primera evaluación

**Estudio:** Pisa, Vilajosana y Martinez, 2025, *Seamless energy-aware hybrid cloud*
**PDF leído:** adjunto `R5AQ7669` (`ZI97FKET.pdf`), PDF pp. 1–9 (referencias omitidas, PDF pp. 9–10), versión publicada (Results in Engineering 26, 105239, doi:10.1016/j.rineng.2025.105239 y aviso de Elsevier, PDF p. 1)
**Tipo:** P, porque el aporte es un artefacto propio: una capa intermedia de cuatro módulos de software (Wake-up, Registering, Credentials y Service Balancer) que reparte réplicas entre la nube pública y la privada según la producción fotovoltaica
**Bloque M:** aplica (potencia medida de los servidores con el BMC y ahorros de energía extrapolados en kWh)

| Ítem | Respuesta | Valor | Evidencia (PDF p. N) |
|---|---|---:|---|
| G1 | Parcial | 0,5 | «The main goal is to assess the feasibility of our proposal through a specific implementation deployed in a real production environment» y la pregunta de si la gestión «can be transparent» para los implicados (PDF p. 1): objetivo y pregunta explícitos, pero sin criterio de viabilidad ni de transparencia que la validación deba demostrar |
| G2 | Parcial | 0,5 | (1) Campus Virtual de la UOC y aplicación Nomencla (PDF pp. 6–7); (3) más de 65 servicios, 205 instancias EC2 y 964 vCPU, 9 VM en Proxmox (PDF p. 6). (2) incompleto: hardware identificado (dos Xeon Silver 4210R y un Ryzen 9 7900X, PDF p. 6), pero Proxmox, ECS y ECS Anywhere sin versión (PDF pp. 3–6) |
| G3 | Parcial | 0,5 | Despliegue en producción, medición de potencia (PDF p. 6) y de latencia («10 simultaneous queries have been launched 100 times», PDF p. 8): adecuado para la viabilidad técnica. La lógica de pronóstico y los umbrales de los módulos no se describen (PDF pp. 4–5), las perspectivas de operaciones e institucional no tienen método (PDF pp. 8–9) y no hay código: no se puede repetir |
| G4 | Parcial | 0,5 | La latencia (Tabla 1, PDF p. 8) y los W/vCPU (PDF p. 6) se apoyan en datos propios; «the technical staff shows a good acceptance» (PDF p. 9) y la aceptación institucional (PDF pp. 8–9) se apoyan solo en el relato de los autores |
| G5 | Parcial | 0,5 | No hay sección de amenazas. Limitaciones dispersas sobre la estimación de ahorros: «these results are obtained under two assumptions that are nonetheless unrealistic» y «Results will change under other weather conditions and season» (PDF p. 7); «the seamless feature has not yet been fully achieved» (PDF p. 8) |
| G6 | Parcial | 0,5 | El resumen da «a mapping of 11 W per virtual instance» (PDF p. 1); el cuerpo da 11 W/vCPU a plena carga y 4 W/vCPU en reposo (PDF p. 6; pie de la Fig. 5: «11 W per vCPU»). Mismo valor con otra unidad de normalización (vCPU frente a instancia), sin cambiar la conclusión |
| P1 | Sí | 1 | Arquitectura en tres capas y capa intermedia (Figs. 2–4, PDF pp. 3–5); cada módulo con sus entradas (producción fotovoltaica y su previsión, registro de instancias, credenciales) y salidas (encendido y apagado, objetivos de réplicas), y las políticas de operación y supuestos (granularidad de 15–30 min, una réplica siempre en la nube) (PDF pp. 4–5) |
| P2 | Sí | 1 | Despliegue en el entorno de producción de la UOC con resultados medidos: potencia de los servidores (PDF p. 6) y latencias de la página y de la base de datos (Tabla 1, PDF p. 8) |
| P3 | Parcial | 0,5 | Compara instancias locales con instancias en la nube (1,10 s frente a 0,94 s; Tabla 1, PDF p. 8), es decir, con la condición sin la propuesta, sin justificarla como línea base; no se compara con ninguna alternativa publicada (PDF pp. 2, 6–9) |
| P4 | Sí | 1 | Sistema real: plataforma en producción con más de 87 000 estudiantes, servidores propios y AWS (PDF p. 6) |
| P5 | No | 0 | R1: hay ejecución de dos configuraciones (instancias en la nube y locales) con las mismas consultas (PDF p. 8); §3 y §4 (PDF pp. 5–8): ningún control de E3 informado |
| M1 | Parcial | 0,5 | «We obtain the instantaneous power through the Baseboard Management Controller (BMC) by periodically querying its API», alcance «at motherboard level, including CPU, memory and other elements such as disks», tratado como medición («physically measured») y los ahorros como estimación («make estimates») (PDF p. 6); el BMC se nombra solo por su clase, sin modelo |
| M2 | No | 0 | «From the resulting log, we determined that the two servers combined ... require 275 W in idle state, and 700 W when operating at 100% load» (PDF p. 6): un valor por estado, sin repeticiones ni dispersión |
| M3 | No | 0 | No se describe cómo se llevó a los servidores al 100 % de carga: ni generador, ni perfil, ni duración (PDF p. 6) |
| M4 | Sí | 1 | Reposo medido con cifra: 275 W para los dos servidores, 4 W/vCPU (PDF p. 6) |
| M5 | Sí | 1 | W, W/vCPU y kWh usados correctamente, con la unidad de trabajo escrita: por vCPU y por el primer trimestre de 2025 (PDF pp. 6–7) |
| M6 | NA | — | R4: el resumen y la conclusión no afirman ninguna diferencia de energía entre condiciones (PDF pp. 1, 9); los ahorros en kWh solo están en §3.2 (PDF pp. 6–7) |
| M7 | No | 0 | «No data was used for the research described in the article» (PDF p. 9); no hay enlace al código |

**Rigor (G + tipo):** 0,59 (6,5 / 11)
**Metrología (M):** 0,42 (2,5 / 6)
**Global:** 0,53 (9,0 / 17) → banda media

**Observaciones:**

- G1 (valor menor Parcial; alternativo Sí, si la viabilidad en producción y la transparencia se aceptan como propiedades comprobables): global 9,5/17 = 0,56 → media.
- G5 (valor menor Parcial; alternativo Sí, si el párrafo de la PDF p. 7 se lee como limitaciones de dos tipos, de constructo y externa): global 9,5/17 = 0,56 → media.
- G6 (valor menor Parcial; alternativo Sí, si «virtual instance» se lee como vCPU): global 9,5/17 = 0,56 → media.
- P3 (valor menor Parcial; alternativo Sí, si la arquitectura previa solo en la nube cuenta como línea base justificada): global 9,5/17 = 0,56 → media.
- M1 (valor menor Parcial; alternativo Sí, si el BMC consultado por su API cuenta como software nombrado): global 9,5/17 = 0,56 → media.
- M3 (valor menor No; alternativo Parcial, si el nivel de carga «100% load» cuenta como perfil): global 9,5/17 = 0,56 → media. La banda no cambia con ninguna alternativa, ni con todas a la vez (12,0/17 = 0,71).
- La potencia se mide (BMC, servidor completo), pero los ahorros de energía son extrapolaciones con datos fotovoltaicos históricos y dos supuestos que los autores llaman irreales (PDF p. 7). Los autores dicen que «it is not the main objective of this article to quantify the energy savings» (PDF p. 9).
- Elegibilidad: la extracción ya señala la frontera con CI3 (plataforma contenedorizada; el caso de prueba es un servicio sin estado más una base de datos, PDF p. 7). Se evalúa sin cambiar la inclusión.
- No se ve relación de autoría ni de línea con otro estudio de la revisión.
