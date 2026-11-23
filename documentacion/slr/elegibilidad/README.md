# Elegibilidad a texto completo

`registro.csv` tiene una fila por cada uno de los 118 registros que pasaron el primer cribado de título y
resumen, más el que hizo pasar la adjudicación del segundo cribado (`9H6NNB76`) (colección de Zotero `02-pasan-titulo-abstract`, `DH5QTFSE`), con un destino exacto y solo uno:
incluido, excluido a texto completo (con criterio, página y frase), duplicado (CE7, de qué informe) o no
recuperado (con motivo). Procedimiento: enmiendas E2, E4 y la aclaración E4.3-bis del protocolo
(`documentacion/protocoloRevisionSistematica.md` §15).

**Todas las decisiones de este registro están tomadas por los autores.** Las 111 que estaban propuestas
se confirmaron el 2026-11-18 (E2.3): todas tal como se propusieron salvo `DUEP8RSF`, que pasa de
incluido a excluido (CI3). La adjudicación del segundo cribado (2026-11-18) devuelve 8 de los 118 a la
exclusión en título y resumen y añade `9H6NNB76`, excluido a texto completo. Las otras 7 son los no recuperados de los lotes 1 y 2
que decidieron los autores el 2026-10-18 (protocolo §11): los seis de `noRecuperados-lotes12.csv` y
`JV2UC4TQ`, que el protocolo nombra en esa decisión y que hoy figura en `lote3-C.csv` porque se le
localizó una versión abierta que no se pudo descargar. La confirmación de cada registro, con su motivo,
está en `confirmaciones.csv`; las exclusiones, el duplicado y las decisiones dudosas, con su página, su
frase y su argumento contrario, en `confirmacionesPendientes.md`; la contabilidad PRISMA, en
`../sintesis/contabilidadPrisma.md`.

**El registro ya no se edita a mano.** Lo genera `consolidar.py` (biblioteca estándar) a partir de los
archivos por lote; para cambiar una decisión se corrige el archivo del lote o se añade una fila en
`armonizacion.csv`, y se vuelve a ejecutar:

```sh
python3 consolidar.py              # escribe registro.csv y recuentos.json e imprime los recuentos
python3 consolidar.py --comprobar  # no escribe; falla si registro.csv no coincide con las fuentes
```

El guion falla si una clave de los 118 falta, si sobra una que no está entre ellos, si una clave aparece en
dos archivos sin una fila de armonización que fije su destino, si una armonización no coincide con lo que
dice el lote que corrige, si una exclusión no tiene criterio, página y frase, si un incluido no tiene
ficha de extracción, si un duplicado no dice de qué informe es o apunta a uno no incluido, o si alguna
suma de la contabilidad PRISMA no cuadra. También comprueba contra
`../registro/decisionesPrimerCribado.csv` que los que pasan el primer cribado son los 118 y que las 155
exclusiones de título y resumen suman lo que deben.

## 1. Archivos y columnas

| Archivo | Contenido |
|---|---|
| `base118.csv` | Copia del registro anterior a la lectura por lotes (2026-11-14): identificación de los 118 y su destino previo. Entrada del guion; no se edita |
| `incluidos-lote{A,B,C}.csv` | Relectura con el PDF de los 46 incluidos hasta el 2026-11-14 (15 + 15 + 16) |
| `lote3-{A,B,C}.csv` | Lectura a texto completo del lote 3 con texto, más `DE3C9Y5F` y `JV2UC4TQ` (no recuperados de los lotes 1 y 2 con versión abierta localizada) |
| `lote3-sinTexto.csv` | Los 25 del lote 3 sin texto, con su clasificación por título y resumen declarada como tal (E4.2) |
| `noRecuperados-lotes12.csv` | Los seis no recuperados de los lotes 1 y 2 sin versión abierta (protocolo §11) |
| `armonizacion.csv` | Decisiones que corrigen o confirman la de un lote: E4.3-bis (11 casos), CE1 para póster y resumen extendido (2), destino único de `RLKRDDYE` (1) y el cambio de `DUEP8RSF` al confirmar (1), con la decisión antes y después |
| `confirmaciones.csv` | Confirmación de los autores (E2.3) de los 111 registros que estaban propuestos: clave, estado (`confirmada` o `cambiada`), fecha, decisión final, criterio y motivo. Un cambio se lleva antes a `armonizacion.csv`; el guion falla si la decisión confirmada no es la final |
| `registro.csv` | Salida del guion: el registro único |
| `recuentos.json` | Salida del guion: recuentos por destino y contabilidad PRISMA en los dos escenarios |
| `confirmacionesPendientes.md` | Exclusiones, duplicado y decisiones dudosas con criterio, página, frase, argumento contrario y la confirmación de los autores (2026-11-18); ya no queda nada pendiente |

Columnas de `registro.csv`: las del registro anterior (`clave`, `lote`, `clase_cribado`, `anio`, `titulo`,
`pdf_zotero`, `version_abierta`, `destino`, `motivo`, `evidencia`, `ficha`, `decision_pendiente`,
`criterio_candidato`, `fuente_candidato`) y estas nuevas:

| Columna | Contenido |
|---|---|
| `decision_propuesta` | incluir, excluir a texto completo, marcar como duplicado (CE7) o registrar como no recuperado |
| `criterio` | Criterio aplicado (CI, CE o regla E4.3) tal como lo escribió el lote o la armonización |
| `clase` | Clase de aporte y subtipo operacional, si el lote los registró |
| `pagina`, `frase` | Página del PDF y frase que sostienen la decisión |
| `version_leida` | Copia leída (versión del editor, manuscrito aceptado, preprint) o «ninguna» |
| `duplicado_de` | Informe que se conserva, para los duplicados |
| `estado_confirmacion` | Quién tomó la decisión y cuándo: confirmada o cambiada por los autores el 2026-11-18 (de `confirmaciones.csv`), o decisión de los autores del 2026-10-18 (protocolo §11) |
| `motivo_confirmacion` | Motivo de la confirmación o del cambio, tomado de `confirmaciones.csv` |
| `fuente_decision` | Archivo del que sale la decisión |
| `armonizacion` | Regla de armonización y decisión antes y después, si la hubo |
| `destino_anterior` | Destino en `base118.csv` |

En `destino`, `motivo` y `evidencia` el registro anterior describía el estado del repositorio; ahora
contienen la decisión propuesta, el razonamiento del lote o de la armonización y la cita del PDF.
`criterio_candidato` y `fuente_candidato` se conservan como estaban: son lo que la auditoría anticipó
antes de leer.

## 2. Flujo real reconstruido (hasta el 2026-11-13)

| Etapa | Registros | Evidencia |
|---|---:|---|
| Pasan título y resumen | 118 | `../cierreTituloAbstract.md:22`; `../listaMaestra118.md` |
| Lotes 1 y 2 («núcleo»), buscados a texto completo | 51 | `../listaMaestra118.md:9-10` |
| Lote 3 («operacional»), no buscados por decisión de alcance | 67 | `../listaMaestra118.md:79`; protocolo §11 |
| No recuperados (sin PDF usable) | 9 | Protocolo §11; `cierreLote1.md:13`; `cierreLote2.md:38` |
| Buscado con el adjunto de otro estudio, sin evaluar (`T7P48XJA`) | 1 | Protocolo §11; `cierreLote2.md:40` |
| Evaluados a texto completo y con ficha admitida | 41 (18 + 23) | `cierreLote1.md:7,13`; `cierreLote2.md:32` |
| Excluidos a texto completo con motivo | 0 | Ninguna decisión de elegibilidad registrada |

51 = 41 + 9 + 1. Ninguno de los 41 tiene una decisión de elegibilidad explícita: el protocolo de
extracción decía que esa etapa «no reabre» el cribado (`../protocoloExtraccion.md:3`). Las fichas, sin
embargo, registran hechos que corresponden a criterios de exclusión (auditoría, §5.6); están en la
columna `criterio_candidato`.

## 3. Primeras cinco evaluaciones del 2026-11-14

Se evaluaron a texto completo cinco informes, con la ficha de extracción en `../extraccion/` y
la decisión en el registro. Las cinco decisiones las propone la lectura del 2026-11-14 y quedan
pendientes de la confirmación del segundo autor (enmienda E2.3).

| Clave | Situación previa | Decisión | Clase | Copia leída |
|---|---|---|---|---|
| `T7P48XJA` | Buscado con el adjunto de otro estudio; sin evaluar | Incluido: potencia por contenedor y pod con método de atribución y evaluación propia | Medición | Versión del editor |
| `NS7ULEKG` | «No recuperado», pero con PDF en Zotero (`GW5HX46P`) | Incluido: energía por contenedor y tácticas de caché y compresión evaluadas | Mixta | Versión del editor |
| `KGNC2NVS` | Lote 3 sin leer (clase corregida en el cribado de arquitectónica a operacional, `../cribadoOla1B.md:19`) | Incluido: refactorizaciones (MOVE reubica operaciones) y despliegue con potencia estimada como objetivo | Mixta (arquitectónica y operacional) | Versión del editor |
| `SMADXT43` | Lote 3 sin leer | Incluido: perfil por servicio y degradación funcional de nivel de aplicación medida con vatímetros | Mixta (medición y táctica de aplicación) | Copia HAL |
| `2PLYRDJJ` | Lote 3 sin leer | Incluido por CI4 (dos métricas de energía); frontera con CE4 | Mixta (medición y operacional) | Preprint arXiv 2503.09450v1 |

Las lecturas contrastaron el informe 03 y hallaron diferencias de detalle que no cambian la decisión;
las más relevantes:

- `2PLYRDJJ`: la métrica que favorece la consolidación es la **marginal**, no la global, y el estudio no
  trata autoscaling, réplicas ni HPA (asigna peticiones a instancias ya desplegadas), por lo que no
  sostiene la interacción con el autoscaling que el informe 03 le atribuye (§5.2, fila I2).
- `NS7ULEKG`: el paper señala como principales contribuyentes al *sidecar* **y** a los procesos del
  sistema; las causas raíz salen del reparto del tiempo de ejecución usado como sustituto de la energía,
  y el propio paper muestra después que tiempo y energía se correlacionan de forma moderada o baja. Los
  valores de Kepler son estimaciones según el propio texto.
- `KGNC2NVS`: la clase que proponía el informe 03 (arquitectónica y plataforma) no encaja con CI4 para
  «plataforma», que exige observaciones en ejecución; el enfoque parte de modelos UML/LQN.
- `SMADXT43`: el 90 % de energía del servicio de compilación sirve en el paper para elegir el objetivo,
  no como condición de activación de la táctica.
- `T7P48XJA`: la potencia se obtiene del dominio *core* de RAPL por socket y se atribuye por hilo; no hay
  patrón de referencia para validar la atribución (PDF p. 17) y la validación de potencia usa NPB, no
  microservicios (PDF p. 15).

## 4. Estado consolidado (salida de `consolidar.py`, confirmado el 2026-11-18)

| Destino | Previos incluidos (46) | Lote 3 sin leer (64) | No recuperados previos (8) | Adjudicación (1) | Total |
|---|---:|---:|---:|---:|---:|
| Incluido | 35 | 13 | 0 | 0 | **48** |
| Excluido a texto completo | 8 | 19 | 1 | 1 | **29** |
| Duplicado (CE7) | 1 | 0 | 0 | 0 | **1** |
| No recuperado | 0 | 26 | 7 | 0 | **33** |
| Excluido en título y resumen (adjudicación) | 2 | 6 | 0 | 0 | **8** |
| **Total** | 46 | 64 | 8 | 1 | **119** |

Los 46 previos son los 41 de la síntesis y los cinco incluidos el 2026-11-14 (`T7P48XJA`, `NS7ULEKG`,
`KGNC2NVS`, `SMADXT43`, `2PLYRDJJ`). Los 64 son el lote 3 sin esos tres reclasificados. Buscados para la
contabilidad PRISMA: 119 − 8 = 111.

Exclusiones por criterio (29): no-CI3 13, CE4 10, no-CI4 3, CE1 2, CE5 1 (no-CI3 y no-CI4 agrupan
también las filas escritas «CI3 (no se cumple)» y «CI4 (no se cumple)»). El duplicado es `2ELB7TYN`
(PISCO), del que se conserva `SGGNRE7P` (DRACeo); en PRISMA 2020 cuenta como informe adicional de un
estudio incluido, no como estudio excluido (49 informes de 48 estudios incluidos).

Excluidos en título y resumen por la adjudicación (8): `9EPN65BA`, `66LCBKFT`, `HAEV9RZI` y `HF85XRK8`
(CE4), `IZT7XDB9` y `JHZL6V2N` (no-CI3), `WI3GQKNF` (no-CI4) y `8MQCJC8V` (CE3). Siete se habían leído
a texto completo, con la misma decisión de excluir; `HF85XRK8` era no recuperado.

No recuperados (33): 24 del lote 3 sin texto (entre ellos `RLKRDDYE`, probable informe del mismo estudio
que `LMZZLYG5`, anotado sin aplicar CE7 porque no se obtuvo), `Y5RZUE4D` y `B9IF5KY2` (versión abierta
tras un control de clientes automatizados del editor, que no se eludió), `JV2UC4TQ` (preprint de SSRN
bloqueado, mismo caso) y los seis de los lotes 1 y 2 sin versión abierta. `DE3C9Y5F` dejó de ser no
recuperado: se evaluó sobre el manuscrito aceptado de Kingston y se excluye por CE5.

### Armonización entre lotes (2026-11-14)

Los lotes aplicaron dos criterios de forma desigual. Se armonizaron después de la lectura, y así se
declara:

- **Frontera «edge de un solo nivel» (E4.3-bis, inscrita en el protocolo).** Cambian `44ZIKGIP`
  (excluido por CE4 → incluido), `CENJINRU` (incluido → excluido por CE4) y el criterio de `XSG6X6PF`
  (CE4 → no-CI3, sigue excluido). Se confirman `9TQAQMH2`, `EFV85Q5F` y `9EPN65BA` (excluidos por CE4) y
  `ETCED4GD`, `LMZZLYG5`, `NWDYEGS9`, `R3BKH983` y `ELY9YAAQ` (incluidos).
- **CE1 para pósteres y resúmenes extendidos.** Un póster o resumen extendido se excluye por CE1 solo si
  no describe método (instrumento, montaje y línea base). Con esa vara, `73BZVFIY` (póster) sigue
  excluido y `AXWA9GHB` (texto de cinco páginas del mismo grupo y del mismo piloto, sin instrumento,
  montaje, cifras ni línea base) pasa de incluido a excluido por CE1.
- **Destino único de `RLKRDDYE`.** Un lote lo marcó duplicado de `LMZZLYG5` y otro no recuperado; queda
  como no recuperado con la identidad CE7 anotada.

Página, frase y argumento contrario de cada caso: `armonizacion.csv` y `confirmacionesPendientes.md`.

### Confirmación de los autores (2026-11-18)

Los autores revisaron con el PDF cada exclusión, el duplicado, las decisiones dudosas y cada inclusión
(motivo de cada registro en `confirmaciones.csv`):

- Las 34 exclusiones y el duplicado se confirman tal como se propusieron.
- `RLKRDDYE` se confirma como no recuperado: CE7 conserva el informe más completo y eso exige comparar los
  dos textos; la identidad con `LMZZLYG5` queda anotada como probable.
- `44ZIKGIP`, `ETCED4GD`, `LMZZLYG5`, `NWDYEGS9`, `R3BKH983` y `ZI97FKET` se confirman como incluidos.
  En `ZI97FKET`, la parte local y la de nube son dos centros de datos de un mismo clúster, no niveles del
  continuo: E4.3-bis (1).
- `ELY9YAAQ` se confirma como incluido por E4.3(c): su aporte principal es un método de estimación de la
  energía y las emisiones de aplicaciones de microservicios en fog, que compara simuladores con mediciones
  reales (PDF pp. 2–5), y no una decisión de colocación; la comparación nube frente a fog es su caso de
  uso (PDF p. 6). La frontera queda anotada: la energía se estima por componente de infraestructura
  (Tabla VI, PDF p. 7).
- **Cambia un incluido.** `DUEP8RSF` pasa a excluido por CI3: el sistema probado es un broker de mensajes
  con sensores y consumidores que el texto nunca presenta como sistema de microservicios (PDF pp. 1–2).
  El cambio está en `armonizacion.csv` y el estudio puede citarse como literatura no incluida (E6.4).
- Los no recuperados del lote 3 (los sin texto, `Y5RZUE4D` y `B9IF5KY2`) se confirman como tales.

### Incluidos (48)

- **Previos que se mantienen (35):** `2PLYRDJJ`, `44ALZ2L7`, `4ILWDXXW`, `57AIHYEQ`, `6IH2RRGU`,
  `6N7IZBJ6`, `9E5UI9BK`, `9NQPJE64`, `AJBUF7FZ`, `BQVSGLUX`, `CMBRXCGG`, `DC4ZMY4T`, `DHXHSJRB`,
  `EK2P5EXC`, `ELY9YAAQ`, `G8UK2MG7`, `KDH5VCPR`, `KGNC2NVS`, `LDK3MY44`, `LPH2JHA6`, `LUA9TF6L`, `MP2NQLGA`,
  `NS7ULEKG`, `PADJYJWH`, `PXXW2JPD`, `Q6K44ERE`, `QTP7YREF`, `SGGNRE7P`, `SMADXT43`, `T7P48XJA`,
  `UEGZCAUF`, `VYPWIQ5W`, `WYX84M93`, `Y2HZD6TC`, `YIT7ZVC9`.
- **Operacionales nuevos del lote 3 (13):** `3E8M7XQT`, `44ZIKGIP`, `BDEJJIN8`, `ETCED4GD`,
  `F7QU7NSA`, `KEFHR37J`, `LMZZLYG5`, `NWDYEGS9`, `R3BKH983`, `SENWCA8L`, `SXLVYU7M`, `ZDJ9Z26V`,
  `ZI97FKET`. Todos tienen ficha ligera en `../extraccion/`.

## 5. Lo que faltaba (cerrado el 2026-11-18)

1. ~~Confirmación de los autores de todas las decisiones propuestas (E2.3).~~ Hecho (§4; `confirmaciones.csv`).
2. ~~Llevar el conjunto incluido a la síntesis y la calidad.~~ Hecho: `../sintesis/metodo.md` §5,
   `../sintesis/hallazgos.md` y `../calidad/resultados.csv` cuentan los 48.
3. ~~Abrir a mano `Y5RZUE4D`, `B9IF5KY2` y el preprint de `JV2UC4TQ`.~~ Decidido: no se abren y quedan como
   no recuperados con el control de acceso como motivo.
4. ~~Adjudicar el segundo cribado.~~ Hecho: `consolidar.py` lee `../segundoCribado/discrepancias.md` y
   `../segundoCribado/elegibilidadAdjudicados.csv` y aplica la adjudicación (§4).

## 6. Comprobaciones en Zotero

Sobre una copia de solo lectura de la base local (2026-11-14):

- `DH5QTFSE` contiene exactamente los 118 que pasan.
- 82 de los 118 tienen un PDF no vacío y 36 no. Sin PDF: 8 de los 9 «no recuperados» (todos salvo
  `NS7ULEKG`) y 28 del lote 3.
- Los adjuntos cruzados y vacío que el informe 03 señaló (`3GMZK2GI` con el PDF de `NWDYEGS9` dentro de
  `LMZZLYG5`; `GJABETD6` con el de `ZI97FKET` dentro de `X93P82UG`; un adjunto de 0 bytes en
  `A6UDCVFI`) están hoy en la papelera de Zotero. Cada uno de esos registros conserva su propio PDF.
- `Q6K44ERE` tiene dos adjuntos PDF con el mismo nombre y tamaño (`UQ5NT63Z`, `A496WFJM`): duplicado
  inocuo.
- En `01-identificacion-scopus` hay un PDF suelto, `783EVZ2A` (`ETCED4GD.pdf`), sin registro padre. No
  es un registro del corpus.
