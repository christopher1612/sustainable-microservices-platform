# Método de síntesis y asignación de los estudios a P1–P3

**Declarado el 2026-11-14** (enmienda E6 del protocolo de revisión). Se declara después de la extracción
de las 41 fichas y antes de la evaluación de calidad y de la elegibilidad a texto completo de los
estudios pendientes; así se informa en las amenazas a la validez de la revisión.

## 1. Tipo de síntesis

Síntesis **temática** con presentación **narrativa estructurada y tabular**, sin combinación estadística
de efectos (PRISMA 2020, ítem 12: no aplica). Se sigue la secuencia de pasos de la síntesis temática en
ingeniería de software de Cruzes y Dybå (2011, *Recommended Steps for Thematic Synthesis in Software
Engineering*, ESEM 2011; referencia no contrastada en esta etapa), adaptada a un conjunto de fichas ya
extraídas con un formulario cerrado.

La combinación de efectos no es posible: los estudios miden cosas distintas (julios de máquina, vatios
de servidor, potencia de contenedor estimada, kilogramos de CO₂ por factor de red, corriente en mA), con
instrumentos distintos y sobre sistemas distintos. Las cifras de los estudios se citan como lo que dicen
sus autores, nunca se suman ni se promedian, y ninguna es un resultado de la tesis.

## 2. Pasos

1. **Datos de partida.** Las fichas de `documentacion/slr/extraccion/` de los estudios con destino
   `incluido` en `documentacion/slr/elegibilidad/registro.csv` (48 tras la confirmación del 2026-11-18) y, en bloque aparte,
   las fichas de los 7 estudios incluidos por otros métodos (`documentacion/slr/bolaDeNieve/fichas/` y
   `documentacion/slr/busquedaSuplementaria/fichas/`). Las fichas de los estudios con exclusión propuesta
   se conservan hasta que los autores la confirmen (sección 5.2).
2. **Codificación por pregunta.** Cada ficha se asigna a P1, P2 y P3 según la regla de la sección 3. La
   asignación inicial está en la sección 5; se revisa cuando cambie el conjunto incluido.
3. **Codificación por línea temática.** Cada estudio se asigna a una de cinco líneas: las cuatro que ya
   organiza el capítulo 2 y una quinta para la capa operacional y las revisiones (sección 4). La regla
   es la clase de aporte y el objeto de la táctica, no la sede ni el título.
4. **Tabulación completa.** Una tabla de características con todos los incluidos: año, tipo de estudio,
   clase de aporte, sistema, métrica y fuente, medición o estimación (tal como lo llama el estudio),
   versión leída (publicada o preprint), banda de calidad y preguntas. La materia prima es
   `extraccion/matrizAtributoTactica.md` más la evaluación de calidad.
5. **Síntesis por pregunta.** Para cada pregunta, recuento de estudios por línea y por clase, y una
   síntesis narrativa de lo que los estudios dicen y de lo que no dicen. Las contradicciones que las
   fichas ya registran («Contradicciones que no se alisan») se presentan como tales.
6. **Selección para la tabla de síntesis del capítulo.** Regla explícita (sección 6), no una elección
   caso a caso.
7. **Sensibilidad.** Cada hallazgo se vuelve a enunciar sin los estudios de banda de calidad baja y sin
   los leídos en preprint (`calidad/instrumento.md` §7). Si el hallazgo cambia, se dice.
8. **Confianza por hallazgo.** Alta, media o baja según el número de estudios independientes, su calidad
   y su coherencia (`calidad/instrumento.md` §7.3).
9. **Revisiones e informes del mismo grupo.** Las revisiones incluidas aportan contexto y candidatos
   para la bola de nieve; no suman como evidencia independiente a un hallazgo que sostienen sus propios
   primarios. Dos informes de la misma línea (p. ej., DRACeo y PISCO) cuentan como un estudio.
10. **Fuentes fuera del corpus.** Lo que se cite en la síntesis sin pertenecer a los estudios incluidos
    (corpus normativo, estudios hallados por otros métodos) se identifica como tal, con su caja propia en
    el diagrama PRISMA. No se presenta como estudio de la revisión.

## 3. Regla de asignación a P1–P3

Las preguntas son las del protocolo (§3), RQ1–RQ3, que el manuscrito numera P1–P3.

| Pregunta | Se asigna cuando el estudio… | Marca |
|---|---|---|
| **P1** (atributos y métricas) | define o nombra un atributo verde **y** informa una métrica energética o de carbono con su fuente, o estudia cómo se mide o estima (instrumento, modelo, atribución) | ● si es su aporte principal; ○ si informa una métrica como variable de resultado sin estudiarla |
| **P2** (tácticas y condiciones) | propone, evalúa o cataloga una táctica, patrón, refactorización o decisión (de diseño u operacional), con o sin condición de aplicabilidad | ● si la táctica es el objeto evaluado; ○ si solo la nombra o la usa como tratamiento secundario |
| **P3** (herramientas y eslabón vacante) | propone o evalúa una herramienta o plataforma que usa observaciones (en ejecución o de diseño) para informar una decisión, o mide el costo de las herramientas de observación | ● si la herramienta es el aporte; ○ si es un instrumento auxiliar del experimento |

Un estudio puede tener varias marcas. Una ficha cuyo campo «Sirve a» dice «capa operacional» sigue
marcándose en P2: P2 pide precisamente distinguir la táctica de diseño de la operacional. La columna
«Diseño u operación» registra esa distinción para P2.

## 4. Líneas temáticas

| Línea | Contenido |
|---|---|
| L1 | Tácticas arquitectónicas y patrones de comunicación |
| L2 | Evaluaciones empíricas de granularidad, topología y migración entre monolito y microservicios |
| L3 | Observabilidad, atribución energética y sobrecarga de monitoreo en contenedores |
| L4 | Plataformas de integración continua, simuladores y modelos de estimación |
| L5 | Capa operacional (placement, autoscaling, réplicas, scheduling, carbono) y revisiones o encuestas |

## 5. Asignación vigente

**Actualizada el 2026-11-14** con el estado consolidado de la elegibilidad (`../elegibilidad/README.md`
§4) y de la calidad (`../calidad/resultados.csv`, puntuación definitiva: normalizada y, en la muestra, conciliada el
2026-11-18). La asignación inicial de las 41
fichas y su ampliación a 46 están en el historial del repositorio; las filas de los estudios que siguen
incluidos no cambian, salvo la columna de banda, que se añade.

Fuente de cada fila: la ficha de extracción (campo «Preguntas» o «Preguntas que informa» en las fichas
ligeras y en las de otras vías) y su fila en `extraccion/matrizAtributoTactica.md`. D = táctica de
diseño; O = táctica operacional; — = no aplica. Banda: banda de calidad con la puntuación global y la
versión leída (pub. = publicada; prep. = preprint o manuscrito; n. d. = no determinable, que se trata como
preprint). Las decisiones de elegibilidad las confirmaron los autores el 2026-11-18 (E2.3,
`../elegibilidad/confirmaciones.csv`); al confirmar, `DUEP8RSF` pasó a excluido (CI3). La columna de banda de los 10 estudios de la muestra de segunda evaluación es la
conciliada (`../calidad/conciliacion.md`, 2026-11-18).

### 5.1. Incluidos del corpus de Scopus (48)

Ordenados por línea y clave.

| Clave | Clase (ficha) | P1 | P2 | P3 | Diseño u operación (P2) | Línea | Banda (global; versión) | Motivo de la asignación |
|---|---|:-:|:-:|:-:|---|---|---|---|
| `4ILWDXXW` | Arquitectónica |  | ○ |  | D y O | L1 | baja (0,24; pub.) | Adopción de microservicios serverless; energía afirmada, no informada |
| `6N7IZBJ6` | Arquitectónica |  | ○ |  | O | L1 | baja (0,09; pub.) | Arquitectura híbrida edge-cloud; cifras de energía de terceros |
| `CMBRXCGG` | Mixta | ○ | ● |  | D | L1 | baja (0,33; pub.) | Descomponer un controlador SDN en microservicios; pico en W con Scaphandre |
| `DC4ZMY4T` | Mixta | ○ | ● |  | D | L1 | baja (0,44; n. d.) | MSA edge-friendly evaluada en vatios con enchufes que estiman |
| `KGNC2NVS` | Mixta | ○ | ● | ○ | D y O | L1 | alta (0,81; pub.) | Refactorizaciones (MOVE) y despliegue buscados con potencia estimada como objetivo; herramienta de apoyo al diseño desde modelos UML/LQN |
| `PADJYJWH` | Mixta | ○ | ● |  | D y O | L1 | alta (0,79; prep.) | Mide julios (Scaphandre/RAPL) de tres patrones y tres tácticas; T1 y T3 operacionales |
| `QTP7YREF` | Arquitectónica | ○ | ● | ○ | D | L1 | baja (0,15; pub.) | Visión: antipatrones (servicios habladores, polling, REST→gRPC) y una reconstrucción asistida; métricas solo planeadas |
| `SMADXT43` | Mixta | ● | ● |  | D | L1 | alta (0,85; prep.) | Degradación funcional de nivel de aplicación; Kepler frente a vatímetros; energía por petición frente a total (rebote) |
| `EK2P5EXC` | Mixta | ○ | ● |  | D | L2 | baja (0,38; pub.) | Ensayos de código y monolito frente a microservicios; CodeCarbon calcula |
| `KDH5VCPR` | Medición | ● | ○ |  | D | L2 | media (0,50; pub.) | Monolito frente a microservicios en un embebido; W con tester USB |
| `LPH2JHA6` | Medición | ● | ○ |  | D | L2 | media (0,74; prep.) | Granularidad como factor experimental; RAPL/PowerStat reclasificado como estimación |
| `PXXW2JPD` | Medición | ● | ○ |  | D | L2 | media (0,74; prep.) | Topología de comunicación como factor; RAPL con EnergiBridge |
| `VYPWIQ5W` | Mixta | ● | ● |  | D y O | L2 | media (0,68; n. d.) | Migración monolito→MSA y réplicas; medidor físico frente a RAPL |
| `6IH2RRGU` | Mixta | ● | ○ | ● | O | L3 | media (0,64; prep.) | MAPE-K con tracing; perfiles aislados no predicen la ejecución conjunta |
| `BQVSGLUX` | Medición | ● |  |  | — | L3 | media (0,62; pub.) | Atribución de Kepler por contenedor y nodo |
| `G8UK2MG7` | Mixta | ● |  | ● | — | L3 | alta (0,81; prep.) | Spanergy: trazas con energía atribuida a spans (estimación) |
| `LUA9TF6L` | Medición | ● |  | ● | — | L3 | alta (0,94; pub.) | Sobrecarga energética de cuatro herramientas de monitoreo; Watts Up Pro |
| `NS7ULEKG` | Mixta | ● | ● | ○ | D | L3 | media (0,53; pub.) | Energía por contenedor con Kepler; caché y compresión evaluadas; cadena observación → causa raíz → optimización manual |
| `Q6K44ERE` | Medición | ● |  | ○ | — | L3 | alta (0,81; pub.) | Detección de anomalías y causa raíz de consumo; RAPL estimado |
| `T7P48XJA` | Medición | ● |  | ○ | — | L3 | media (0,74; pub.) | Potencia por contenedor y pod atribuida desde RAPL con eBPF; la decisión que informa es de rendimiento |
| `UEGZCAUF` | Medición | ● |  | ○ | — | L3 | media (0,66; pub.) | Potencia por servicio con Scaphandre; detección de anomalías y causa raíz |
| `WYX84M93` | Mixta | ● | ○ | ● | O | L3 | media (0,67; prep.) | Modelo de energía por servicio y herramienta GOXN; Kepler más intensidades |
| `Y2HZD6TC` | Medición | ● | ○ |  | O | L3 | alta (0,79; pub.) | ΔPower de placement con iLO; predicción con XGBoost |
| `44ALZ2L7` | Mixta | ● | ○ |  | O | L4 | baja (0,29; prep.) | Modelo de disponibilidad y potencia del continuo cloud-fog |
| `9E5UI9BK` | Medición | ● | ○ |  | O | L4 | baja (0,29; pub.) | Modelo GSPN de potencia y recuperación en Kubernetes |
| `AJBUF7FZ` | Mixta | ○ | ○ | ● | O | L4 | media (0,67; pub.) | EnCoMSAS: medición y adaptación en ejecución del recomendador |
| `DHXHSJRB` | Plataforma | ○ |  | ● | — | L4 | media (0,53; prep.) | PPTAMη: pipeline CI/CD que mide energía (PowerJoular) |
| `ELY9YAAQ` | Mixta | ● | ○ |  | O | L4 | media (0,62; prep.) | Simuladores de fog; energía y GEI estimados con SimGrid |
| `LDK3MY44` | Plataforma |  | ○ | ○ | O | L4 | baja (0,24; pub.) | Marco conceptual de agentes de orquestación; evaluación en milisegundos |
| `SGGNRE7P` | Plataforma | ○ | ○ | ● | O | L4 | baja (0,29; n. d.) | DRACeo: simulador con `P = CV²F` (misma línea que PISCO) |
| `2PLYRDJJ` | Mixta | ● | ○ |  | O | L5 | alta (0,91; prep.) | Energía global frente a marginal por petición; la colocación es el instrumento, no el aporte |
| `3E8M7XQT` | Táctica operacional |  | ● | ○ | O | L5 | media (0,61; pub.) | ARAPO: migración proactiva entre nodos edge por umbrales de CPU predicha; potencia por modelo escalonado |
| `44ZIKGIP` | Táctica operacional |  | ● |  | O | L5 | baja (0,41; pub.) | Migración de microservicios entre servidores edge de un nivel y frecuencia de cómputo (TD3); energía de modelo |
| `57AIHYEQ` | Mixta | ○ | ○ |  | O | L5 | baja (0,22; pub.) | Modelo SCALE: orquestación carbon-aware y offloading; herramienta no informada |
| `9NQPJE64` | Revisión (encuesta) |  | ○ |  | D y O | L5 | media (0,65; pub.) | Prácticas verdes declaradas por la industria; no mide |
| `BDEJJIN8` | Táctica operacional |  | ● |  | O | L5 | baja (0,47; pub.) | MOTION: autoscaling horizontal y vertical y consolidación con RL multiobjetivo; potencia lineal en CPU, simulación |
| `ETCED4GD` | Táctica operacional |  | ● | ○ | O | L5 | media (0,50; n. d.) | OptiFog: colocación y apagado de nodos fog con perfilador, sonda y emulador; energía lineal en la utilización |
| `F7QU7NSA` | Táctica operacional | ○ | ● |  | O | L5 | baja (0,47; pub.) | GIRP: réplicas, cuotas de CPU y consolidación con RL; potencia modelada desde la utilización |
| `KEFHR37J` | Táctica operacional | ○ | ● |  | O | L5 | baja (0,47; pub.) | MicroRanker: reparto entre centros por cuota renovable y co-ubicación por interacción; simulación |
| `LMZZLYG5` | Táctica operacional | ○ | ● |  | O | L5 | media (0,53; pub.) | DOMS: reprogramación por desequilibrio en red edge; modela energía de comunicación entre nodos |
| `MP2NQLGA` | Revisión | ○ | ○ |  | O | L5 | media (0,68; prep.) | Revisión de consumo energético en microservicios (preprint) |
| `NWDYEGS9` | Táctica operacional | ○ | ● |  | O | L5 | baja (0,44; pub.) | NRMA: instancias y enrutamiento en red MEC; energía de enlace constante |
| `R3BKH983` | Táctica operacional | ○ | ● |  | O | L5 | media (0,50; prep.) | Orquestación de instancias y enrutamiento (PS-SAC); energía de CPU y GPU de modelo |
| `SENWCA8L` | Táctica operacional |  | ● |  | O | L5 | baja (0,44; pub.) | Despliegue y enrutamiento en pico y DVFS en valle; energía de servidor de modelo |
| `SXLVYU7M` | Táctica operacional | ○ | ● |  | O | L5 | baja (0,33; pub.) | Desplazamiento por carbono y réplicas con MARL; energía de red entre regiones en el modelo; sin cifras |
| `YIT7ZVC9` | Revisión | ● | ○ |  | O | L5 | alta (0,82; prep.) | Revisión que separa medición física de estimación lógica |
| `ZDJ9Z26V` | Táctica operacional | ○ | ● |  | O | L5 | media (0,53; pub.) | Colocación de un SaaS en un centro de datos (HPSO); energía de servidores y de red, simulación |
| `ZI97FKET` | Táctica operacional | ○ | ● |  | O | L5 | media (0,53; pub.) | Desplazamiento de réplicas a hardware local según producción fotovoltaica; potencia del BMC por servidor |

Recuento de los 48 (● u ○): P1 39, P2 41, P3 16. Por línea: L1 8, L2 5, L3 10, L4 7, L5 18. Por banda:
alta 9, media 21, baja 18 (`../calidad/resumen.md` §2). Los 13 operacionales del lote 3 están todos en
L5 y ninguno mide la energía de su táctica: 12 la calculan con un modelo de potencia y `ZI97FKET` toma la
potencia del BMC por servidor y extrapola los ahorros.

### 5.2. Fichas de estudios excluidos al confirmar (11)

**Estos estudios no cuentan en la sección 5.1 ni en los recuentos.** Los autores confirmaron su exclusión
(o su registro como duplicado) el 2026-11-18 (`../elegibilidad/confirmacionesPendientes.md` §1–§2 y
`confirmaciones.csv`): el manuscrito solo puede citarlos como literatura no incluida (E6.4). La fila se
conserva para el escenario (ii) de `contabilidadPrisma.md`. `IZT7XDB9` y `JHZL6V2N` salieron además en la
adjudicación del segundo cribado, en título y resumen.

| Clave | Clase (ficha) | P1 | P2 | P3 | Diseño u operación (P2) | Línea | Banda (global; versión) | Exclusión propuesta | Motivo de la asignación |
|---|---|:-:|:-:|:-:|---|---|---|---|---|
| `IZT7XDB9` | Mixta | ● |  | ○ | — | L3 | media (0,64; pub.) | no-CI3 | Arquitectura de benchmarking de distros Docker-host; corriente en mA |
| `J2CF6BGT` | Mixta | ● | ○ |  | O | L2 | media (0,61; prep.) | no-CI3 | Métrica CCI de carbono; teléfonos reutilizados como nodos |
| `JHZL6V2N` | Plataforma | ○ |  | ● | — | L4 | baja (0,42; prep.) | no-CI3 | ENRICO: paso de CI/CD con RAPL y vatímetro |
| `RPULKEBA` | Medición | ● |  |  | — | L2 | alta (0,82; pub.) | no-CI3 | Frameworks REST y entornos de ejecución; PowerStat de máquina |
| `87P7XUS6` | Revisión |  | ○ |  | O | L5 | baja (0,45; pub.) | CE4 | Revisión de placement en fog; nombra la energía sin medirla |
| `WAFLHJ86` | Revisión |  | ○ |  | O | L5 | media (0,50; prep.) | CE4 | Revisión de gestión de recursos en fog y edge |
| `A6UDCVFI` | Plataforma |  | ○ |  | D | L1 | baja (0,47; pub.) | no-CI4 | Afirma que gRPC consume menos que MQTT; el cuerpo no mide energía |
| `IDP3X2UU` | Arquitectónica |  | ○ |  | D | L1 | baja (0,25; pub.) | no-CI4 | Posición sobre MDE y sostenibilidad como circularidad; sin táctica evaluada ni métrica |
| `AXWA9GHB` | Mixta |  | ● |  | O | L5 | baja (0,09; pub.) | CE1 | Autoscaler sostenible y tácticas operacionales; sin cifra |
| `DUEP8RSF` | Medición | ● | ○ |  | O | L3 | media (0,65; prep.) | CI3 (al confirmar) | Configuraciones de RabbitMQ; mW medios con Scaphandre/RAPL |
| `2ELB7TYN` | Plataforma | ○ | ○ | ● | O | L4 | baja (0,29; prep.) | CE7, duplicado de `SGGNRE7P` | PISCO: misma línea que DRACeo |

### 5.3. Incluidos por otros métodos (8)

Identificados por la bola de nieve o la búsqueda suplementaria (E5) y evaluados a texto completo sobre su
versión abierta. **No son estudios del corpus de Scopus:** la síntesis los presenta identificados como
tales, con su caja propia en el diagrama (`contabilidadPrisma.md` §3; E6.4). `BS088` y `BS155` proceden
de la ruta S-L de la búsqueda suplementaria, que entra en la caja PRISMA separada (decisión de los autores
del 2026-11-18). `BS213` se incluyó el 2026-11-18 al confirmar la elegibilidad de los evaluados por otros
métodos. Calidad: `../calidad/resumen.md` §7.

| Clave | Vía | Clase (ficha) | P1 | P2 | P3 | Diseño u operación (P2) | Línea | Banda (global; versión) | Motivo de la asignación |
|---|---|---|:-:|:-:|:-:|---|---|---|---|
| `BN006` | bola de nieve | Arquitectónica | ○ | ● | ○ | D | L1 | baja (0,18; prep.) | Componentes opcionales y versiones de bajo consumo por microservicio; propuesta sin medición |
| `BN090` | bola de nieve | Táctica operacional | ○ | ● |  | O | L5 | media (0,53; prep.) | Brownout, aplazamiento de lotes, consolidación y escalado de hosts con renovable; potencia de hosts medida con ePDU |
| `BS088` | suplementaria S-L | Táctica operacional | ○ | ● |  | O | L5 | baja (0,44; prep.) | DEEP: dispositivo edge y registro de imagen por juego de Nash; pyRAPL y medidor; efecto del orden del ruido |
| `BS155` | suplementaria S-L | Mixta | ○ | ● |  | D y O | L5 | alta (0,85; pub.) | Filtro en el gateway (diseño del flujo de datos) y planificador de réplicas; CPU por mensaje medida, potencia de curva SPECpower |
| `BS211` | suplementaria PRINCIPAL | Mixta | ○ | ● | ○ | D y O | L1 | baja (0,33; pub.) | Tácticas de comunicación nombradas y plataforma; cifras sin método, energía por TDP |
| `BS212` | suplementaria PRINCIPAL | Táctica operacional | ○ | ● |  | O | L5 | baja (0,44; pub.) | Modo de autenticación, plataforma y aplazamiento por carbono con PPO; energía de modelo normalizada |
| `BS213` | suplementaria PRINCIPAL | Mixta |  | ● |  | D y O | L1 | baja (0,18; pub.) | Colapso y agrupación de peticiones del cliente, sondeo adaptativo y aplazamiento de lo no crítico por intensidad de carbono; sin energía medida ni modelada |
| `BS299` | suplementaria PRINCIPAL | Revisión | ○ | ● |  | O | L5 | media (0,50; pub.) | Revisión narrativa de desplazamiento por carbono en microservicios dirigidos por eventos |

Recuento de los 8: P1 7, P2 8, P3 2. Por línea: L1 3, L5 5. Por banda: alta 1 (`BS155`), media 2
(`BN090`, `BS299`), baja 5. `BS211` y `BS212` son del mismo autor y la misma línea y cuentan como uno;
`BS299` es una revisión y no suma como estudio independiente (paso 9).

Esta asignación sustituye, para la síntesis, al campo «Sirve a» de las fichas, que no se reescriben. El
campo «Preguntas que informa» del protocolo (§10) desapareció del formulario real
(`extraccion/protocoloExtraccion.md:17`); esta tabla lo repone.

## 6. Regla para la tabla de síntesis del capítulo

La tabla de síntesis del capítulo 2 reúne «los estudios primarios más próximos al catálogo de diseño».
Regla: **estudio primario incluido (tipo E, C o P), de línea L1 o L2, cuya táctica marcada en P2 sea de
diseño (D) y esté evaluada empíricamente o propuesta con nombre**.

Con los 48 incluidos la cumplen 12. De L1: `PADJYJWH`, `QTP7YREF`, `4ILWDXXW`, `DC4ZMY4T`, `CMBRXCGG`,
`KGNC2NVS` y `SMADXT43`. De L2: `LPH2JHA6`, `PXXW2JPD`, `VYPWIQ5W`, `EK2P5EXC` y `KDH5VCPR`. Quedan fuera
`6N7IZBJ6` (táctica operacional) y, por estar excluidos, `A6UDCVFI`, `IDP3X2UU`, `J2CF6BGT` y `RPULKEBA`; de ellos, `A6UDCVFI` cumplía la
regla en la asignación anterior (13 con los incluidos hasta el 2026-11-14).

De los estudios incluidos por otros métodos cumplen la regla `BN006` (componentes opcionales, propuesta
con nombre, banda baja), `BS211` (tácticas de comunicación nombradas, banda baja y cifras sin método) y
`BS213` (colapso y agrupación de peticiones y sondeo adaptativo, banda baja y sin energía).
Si la tabla del capítulo los muestra, deben ir identificados como estudios de otras fuentes.

La tabla actual del manuscrito muestra 6 de los 12 (Berry, Kim, Nguyen, Ristova, Xiao y Zhao); Nguyen es
`A6UDCVFI`, cuya exclusión está propuesta. Si se mantiene una tabla de 6, el corte debe declararse (por
ejemplo: energía evaluada con fuente declarada y banda de calidad media o alta, que con los 12 deja
`PADJYJWH`, `KGNC2NVS`, `SMADXT43`, `LPH2JHA6`, `PXXW2JPD`, `VYPWIQ5W` y `KDH5VCPR`); si no, la tabla debe
mostrar los 12. La decisión de redacción corresponde a quien lleve el capítulo; aquí se dejan la regla y su
resultado.

## 7. Cambios que afectaron a esta asignación (cerrados el 2026-11-18)

- **Confirmación de la elegibilidad.** Los autores confirmaron las exclusiones de la sección 5.2 y las
  inclusiones, incluidas las de E4.3-bis (`44ZIKGIP`, `ELY9YAAQ`, `ETCED4GD`, `LMZZLYG5`, `NWDYEGS9`,
  `R3BKH983`); `DUEP8RSF` pasó a excluido por CI3.
- **Ruta S-L** de la búsqueda suplementaria: entra en la caja PRISMA, separada; `BS088` y `BS155` siguen en
  la sección 5.3, y la síntesis sin ellos se da como sensibilidad.
- **Calidad.** Los autores adoptaron las reglas R1–R7 (`../calidad/reglasDeAplicacion.md` §5), que no
  cambian ninguna banda, y conciliaron la muestra (`../calidad/conciliacion.md`), que cambia la de
  `LPH2JHA6` (alta → media) sin cambiar su asignación.
- **Adjudicación de los cribados** (corpus y candidatos): el único registro del corpus que pasa,
  `9H6NNB76`, se excluye a texto completo (no-CI3) y no entra aquí.
- Los hallazgos, con su confianza y su sensibilidad, están en `hallazgos.md`.
