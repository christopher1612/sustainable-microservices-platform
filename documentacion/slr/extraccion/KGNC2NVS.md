# Fila de extracción · `KGNC2NVS`

**Estado:** extraída a texto completo el 2026-11-14; elegibilidad: incluido (microservicios Train Ticket; táctica de refactorización y despliegue con potencia estimada como objetivo; CE4 no aplica porque MOVE reubica operaciones entre componentes). Preguntas: P1, P2, P3.

**Paper:** Di Pompeo, Cortellessa y Tucci, 2024 (orden de la cabecera del PDF; el registro de Zotero ordena Cortellessa, Di Pompeo, Tucci). *Exploring sustainable alternatives for the deployment of microservices architectures in the cloud.* 2024 IEEE 21st International Conference on Software Architecture (ICSA). University of L'Aquila, SPENCER Lab.  
**PDF:** adjunto de Zotero `EQE7W273` (`KGNC2NVS.pdf`, 12 páginas, copia del editor descargada de IEEE Xplore), biblioteca de grupo. Las páginas citadas son las del PDF. Folio impreso = PDF p. N + 33 (PDF p. 4 = folio 37; PDF p. 7 = folio 40; PDF p. 9 = folio 42; el artículo ocupa los folios 34–45). Capa de texto del adjunto; las PDF p. 4, 7 y 9 se contrastaron además con la imagen de la página por las tablas y la ecuación 4. Fig. 2, 3 y 5: interiores no leídos como cifra salvo lo que el cuerpo o las tablas imprimen. No se usó la web. No se infiere lo que el paper no escribe.

Fuente de la fila: `documentacion/slr/protocoloExtraccion.md`. Cribado: `documentacion/slr/ola1-B.md` WB22; corrección de clase en `documentacion/slr/cribadoOla1B.md` (fila WB22).

| Campo | Registro |
|---|---|
| Clave y DOI | `KGNC2NVS` · 10.1109/ICSA59870.2024.00012 (PDF p. 1: «2835-7043/24/$31.00 ©2024 IEEE DOI 10.1109/ICSA59870.2024.00012»). Financiación: NextGenerationEU / PNRR «SoBigData.it» y PRIN 2022 PNRR «RECHARGE» (PDF p. 11). |
| Atributo verde | Nombres del paper: *sustainability* (Index Terms y título), *power consumption* como objetivo de optimización, *sustainable deployments* (PDF p. 1–2). No define un atributo de calidad verde ni lo mapea a una taxonomía. Puede anclarse a consumo de potencia (W) de la instancia de nube. *Energy consumption* aparece en la motivación (PDF p. 1) pero la magnitud optimizada es potencia, no energía. Carbono: no medido; el dataset de origen de los parámetros se llama «Amazon EC2 Instances Carbon Footprint Estimator» (PDF p. 4), pero el paper no calcula carbono. *Greenability*, SCI, agua: no reportado. |
| Métrica, unidad, fuente | Potencia en **W**. Por aplicación: suma sobre los nodos usados de (1 − U_n) · k · power_max(n) + U_n · power_max(n), modelo de Xu y Jian [15] (PDF p. 2, ecuación sin número). Por entrada LQN y por tipo de petición: ecuaciones 4 y 5, con la potencia en reposo repartida «proportionally among the entries» (PDF p. 7). U_n y U_{e,p} salen de resolver el modelo LQN obtenido de UML + MARTE (PDF p. 2–3, 7). power_max y k se extraen del «Amazon EC2 Instances Carbon Footprint Estimator dataset» (PDF p. 4); Tabla I: d2.2xlarge 83.4 W, m6i.xlarge 32.4 W, t2.medium 14.1 W, t2.micro 6.40 W, m5ad.xlarge 29.9 W (PDF p. 4). El paper la llama **estimación**: «a model to estimate the total power consumption of a server»; «we estimate the power consumption of an application» (PDF p. 2). No hay instrumento de medición de energía ni de potencia. Otras señales, no verdes: tiempo de respuesta (ms) del modelo LQN; costo (USD/h) del «Amazon EC2 Price History dataset» (PDF p. 4; la nota 4 dice «Spot Price History»); complejidad de la secuencia de refactorización (PDF p. 2). Los datos de demanda de rendimiento se tomaron de una instancia en ejecución de TTBS: «we gathered data from a running TTBS application to set performance input data» (PDF p. 3). |
| Clase | Mixta: arquitectónica y operacional, con evidencia de modelo. Las acciones REDO (redesplegar un componente en un nodo nuevo), CLON (clonar un nodo) y DROP (eliminar un nodo y reubicar sus componentes) son decisiones de despliegue; MOVE (reubicar una operación en un componente existente) y MOTN (operación a un componente nuevo en un nodo nuevo) cambian dónde vive una operación y propagan el cambio a los diagramas de secuencia (PDF p. 3). En el super frente de Pareto *power-aware* dominan las DROP; en la columna *power-aware*, MOVE aparece en 8 filas de la Tabla IV con 18 ocurrencias (suma de las ocurrencias impresas en la Tabla IV, PDF p. 9); MOTN no aparece (PDF p. 9). La fusión de microservicios se sugiere, no se ejecuta (PDF p. 9, 11). No es plataforma en el sentido de CI4: el enfoque parte de modelos de diseño (UML/MARTE → LQN), no de observaciones en ejecución, salvo la parametrización de demandas (PDF p. 3). |
| Condición de activación | Vaga. Cada acción tiene pre- y poscondiciones (PDF p. 2), sin publicarlas. DROP reubica en nodos que alojan componentes que «more frequently communicate with relocated ones» (PDF p. 9; criterio declarado en PDF p. 3). Interpretación de los autores, no umbral: nodos «with a too low utilization to justify their cost» y el nodo *verification* que solo se comunica con *login* (PDF p. 9). No hay umbral observable ni smell que dispare una acción; la búsqueda la hace NSGA-II. |
| Táctica y trade-off | Cambio propuesto: generar con NSGA-II secuencias de hasta cuatro acciones de refactorización sobre la arquitectura inicial, minimizando potencia, tiempo de respuesta, costo y complejidad (PDF p. 2, 4). Hallazgos del paper: DROP «by far the most frequent action in both experiments» (PDF p. 9); con potencia, «the approach tends to remove nodes instead of adding them, even if it may have a detrimental effect on the performance» (PDF p. 9); posible fusión CAPTCHA/login «can be merged in one microservice» (PDF p. 9). Costo reconocido: añadir el objetivo de potencia da PSP de tiempo de respuesta 14684.82 ms con Cliff's δ 0.46 (medio) y PSP de costo 0.00 con δ −0.01 (despreciable) (Tabla II, PDF p. 7); «we would have to trade in performance, but not in cost» (PDF p. 6). Minimizar nodos para bajar costo aumenta su utilización, «thus possibly causing an increase in global power consumption» (PDF p. 8). Una cifra de este paper no es un resultado de esta tesis. |
| Evidencia | Experimento de optimización sobre modelo, un caso (Train Ticket Booking Service, 40 microservicios, cada uno en un contenedor Docker; escenarios Login, Update user details y Rebook a ticket) (PDF p. 3). NSGA-II: población 16, 200 generaciones, cruce 0.8, mutación 0.2, 31 ejecuciones por escenario, experimentos *baseline* y *power-aware* (PDF p. 4). Frentes: 13 soluciones *baseline* y 68 *power-aware* (PDF p. 5). Tablas II–IV (PDF p. 7–9). Replicación en Zenodo 10.5281/zenodo.10246197 (PDF p. 3). Páginas PDF 1–12 leídas. |
| Limitación declarada | Sección *Threats to Validity* (PDF p. 10): parámetros del modelo pueden introducir variabilidad; dependencia del algoritmo genético; el efecto de RQ1 podría deberse a añadir cualquier objetivo nuevo y no a la potencia; un solo caso de estudio; catálogo de cinco acciones. Detalle abajo. |
| Sirve a | Capa operacional (DROP, REDO, CLON, elección de tipo de instancia). Límite de medición (potencia estimada por modelo lineal en la utilización, parámetros de un dataset de estimación de huella; sin medición). Taxonomía: nombra *sustainability* y *power consumption* sin anclarlos. Para regla, solo como antecedente de modelo: MOVE y la fusión sugerida no se miden y no alimentan por sí solas una regla de refactorización. Para P3, contraste: herramienta de apoyo al diseño que parte de modelos, no de telemetría. |

## Evidencia (citas breves, páginas del PDF)

1. Objeto. «This paper introduces a novel approach to support cloud deployment of microservices architectures by targeting optimal combinations of application performance, deployment costs, and power consumption.» «we automate the generation of alternative architectural deployments» (PDF p. 1).

2. Mecanismo. «we exploit NSGA-II [13] to generate diverse deployment configurations through the application of refactoring actions to an initial architecture» (PDF p. 1). «An individual in our population is a sequence of refactoring actions. Each action is applied to an element in the software architecture.» (PDF p. 2)

3. Modelo de potencia. «Xu and Jian [15] proposed a model to estimate the total power consumption of a server in case its power consumption is only known when it is fully utilized.» «We adopt their model, thus we estimate the power consumption of an application as the sum of the power consumption of all the nodes» (PDF p. 2).

4. Parámetros. «To estimate the power consumption under full utilization of CPU (i.e., power_max(n)), we extracted data from the Amazon EC2 Instances Carbon Footprint Estimator dataset. From the same dataset, we have estimated the k factor» (PDF p. 4). El texto dice «We selected five Amazon EC2 instances» y nombra cuatro (d2.2xlarge, m5ad.xlarge, t2.medium, t2.micro); la Tabla I añade m6i.xlarge (PDF p. 4).

5. Catálogo. «the refactoring catalog is made up of refactoring actions that were conceived to improve software performance» (PDF p. 3). MOVE: «transferring a specific operation to an existing target component. This action propagates modifications in all scenarios where the operation occurs.» DROP: «induces the relocation of its deployed components on neighbor nodes, in order not to remotely spreading components that could be highly interconnected.» (PDF p. 3)

6. Caso. «The system is made up of 40 microservices, each one deployed on a Docker container.» Escenarios Login, Update user details y Rebook a ticket (PDF p. 3). Modelo UML con MARTE (paquetes GQAM, HwLayout, GRM) y LQN según [28] (PDF p. 3).

7. Diseño experimental. Población 16, 200 generaciones, cruce 0.8, mutación 0.2; secuencia limitada a cuatro acciones; 31 ejecuciones «as suggested by Arcuri and Fraser» (PDF p. 4). En *baseline* la potencia «has been computed also for the solutions obtained in the baseline, even though it has not been considered as an objective» (PDF p. 4).

8. Frentes. *Baseline* 13 soluciones, *power-aware* 68 (Fig. 2, PDF p. 5). «both the experiments show a correlation between cost and power consumption» (PDF p. 5).

9. PSP (Tabla II, PDF p. 7). Costo: diferencia media −0.185940 USD/h, HL 0.000000, p 0.737400, δ −0.013435 (despreciable). Complejidad: −0.621584, HL 0.000000, p 0.546571, δ 0.023641 (despreciable). Potencia: −49.568407 W, HL −30.318120, p 0.000000, δ −0.529768 (grande). Tiempo de respuesta: 38611.479219 ms, HL 14684.824000, p 0.000000, δ 0.459672 (medio). Umbrales de Cliff's δ: < 0.147 despreciable, < 0.33 pequeño, < 0.474 medio (PDF p. 6). El orden de X e Y no está conciliado en el paper: tras la ecuación 1, X es *baseline* e Y *power-aware* (PDF p. 6); tras la ecuación 3, X e Y son «with and without power, respectively» (PDF p. 7).

10. Atribución por tipo de petición. Ecuación 4: power(e) = U_{e,p} · power_max(p) + (1 − U_p) · k · power_max(p)) · U_{e,p}/U_p, con un paréntesis sin abrir tal como se imprime; «sharing the idle time of the processor proportionally among the entries that are using it [15]». Ecuación 5: suma de power(e_i) sobre la secuencia de entradas de la petición (PDF p. 7).

11. Perfiles por petición (Tabla III, PDF p. 8). Potencia inicial frente a media / mediana *power-aware*: Login 38.791 W → 11.610 / 9.727 W; Rebook a ticket 34.127 W → 33.913 / 19.828 W; Update user details 13.815 W → 11.441 / 11.883 W. Uso que proponen: limitar «the concurrent number of these requests» de un tipo de petición demasiado costoso (PDF p. 8).

12. Acciones (Tabla IV, PDF p. 9). DROP de *verification* 25.00 % (13) *baseline* y 24.26 % (66) *power-aware*; DROP *login* 21.15 % (11) y 21.69 % (59); DROP *order-other* 19.23 % (10) y 24.63 % (67); DROP *route-plan* 13.46 % (7) y 15.81 % (43); REDO *order-other* 7.69 % (4) y 0.74 % (2). MOVE de *login* hacia *verification* 1.47 % (4), hacia *rebook* 1.10 % (3), entre otras, solo en *power-aware*.

13. Interpretación de los autores. «the component responsible for the CAPTCHA verification is initially hosted on the verification node. The latter is frequently removed and its component relocated to the login node, which is the only node that communicates with the verification node. The frequent occurrence of such refactoring action may indicate that the system is oversized and, eventually, the two components can be merged in one microservice.» (PDF p. 9)

14. Resumen RQ3. «the algorithm is able to identify nodes that are hosting microservices that are too small to justify the cost and power consumption of a separate node» (PDF p. 9).

15. Relación con tácticas verdes. Procaccianti et al. [37]: «our refactoring actions could be mapped to some tactics in such catalog» (PDF p. 10). El mapeo no se presenta.

16. Conclusión. «our approach could also identify opportunities for merging smaller microservices to save on power consumption and costs» (PDF p. 11; formulación equivalente en PDF p. 1).

## Limitación declarada (el paper)

- Constructo: «the parameters utilized for enhancing the initial models with non-functional information could have introduced variability into our results»; mitigación con estrategias de parametrización de la literatura (PDF p. 10).
- Constructo: el algoritmo genético condiciona el espacio explorado; se eligió NSGA-II por su uso y desempeño (PDF p. 10).
- Interna: el efecto de RQ1 podría deberse a «the introduction of a new objective in general»; lo mitigan contextualizando las acciones en RQ3 (PDF p. 10).
- Externa: «We only examined the results of the application of our approach to a single case study»; «the results obtained may not be generalizable to other systems» (PDF p. 10).
- Externa: catálogo «relatively small, comprising only five actions»; ampliarlo tiene un costo computacional (PDF p. 10). Que el catálogo fue concebido para rendimiento se dice en la PDF p. 3, no en la sección de amenazas.
- Conclusión: Hodges-Lehmann y Cliff's δ para no asumir distribuciones; nivel de confianza del 95 % (PDF p. 10).

## Campos o subcampos no reportados

- Correspondencia del atributo con *greenability* u otra taxonomía verde.
- Medición física o por software (RAPL, Kepler, Scaphandre, medidor) de energía o potencia: no reportada; toda la potencia es estimada por modelo.
- Energía en J o kWh; carbono o SCI propios.
- Potencia por contenedor o por microservicio medida; la atribución por entrada y por tipo de petición es de modelo (ecuaciones 4–5).
- Valor de k y de power_max por instancia más allá de la Tabla I; valores de C_base por tipo de acción.
- Pre- y poscondiciones concretas de cada acción.
- Umbral observable o smell que active una acción.
- Validación de las arquitecturas propuestas desplegándolas y midiéndolas.
- Ejecución de la fusión de microservicios sugerida y su efecto.
- Mapeo de las acciones al catálogo de tácticas verdes de Procaccianti et al.
- Conciliación del orden de X e Y en la definición del PSP (PDF p. 6 frente a PDF p. 7).
- Identidad de la quinta instancia en el texto (nombra cuatro, la Tabla I lista cinco).

Una potencia o un δ de este paper no es un resultado de la tesis. Las acciones del paper son operadores de búsqueda sobre un modelo, no reglas activadas por una condición observable; DROP es una decisión de despliegue y no se convierte en regla de refactorización.
