# Revisión sistemática: índice de la carpeta

Registro de trabajo de la revisión sistemática de literatura de la tesis. El protocolo y sus enmiendas
(E0–E6, E4.3-bis) están en `../protocoloRevisionSistematica.md`; este índice dice dónde está cada pieza,
qué cifras hay, qué guion las regenera y qué decidieron los autores. Estado al 2026-11-18.

**La elegibilidad a texto completo del corpus está confirmada por los autores** (2026-11-18; los no
recuperados de los lotes 1 y 2, desde el 2026-10-18, protocolo §11): `elegibilidad/confirmaciones.csv`.
Al confirmar cambió un incluido (`DUEP8RSF`, que pasa a excluido por CI3) y se mantuvo `ELY9YAAQ`
(E4.3 c); con la adjudicación del segundo cribado, el corpus tiene 48 incluidos. El escenario (ii) se da
al lado como sensibilidad. La elegibilidad
de los evaluados por otros métodos también está confirmada (2026-11-18, §4, paso 8): cambia `BS213`, que
pasa a incluido.

## 1. Qué hay en cada subcarpeta

| Ruta | Contenido |
|---|---|
| Raíz: `muestraCalibracion30.md`, `cribadoMuestra30.md`, `ola{1,2,3}-{A,B}.md`, `cribadoOla*.md`, `cierreTituloAbstract.md`, `listaMaestra118.md`, `restoClaves.txt` | Primer cribado de título y resumen de los 273 registros (calibración de 30 y tres olas de dos mitades), su cierre y la lista de los 118 que pasan |
| `protocoloExtraccion.md` | Protocolo de la extracción a texto completo (2026-10-18) |
| `registro/` | `decisionesPrimerCribado.csv`: el primer cribado reconstruido registro a registro (E1.2); `construirRegistro.py` |
| `segundoCribado/` | Segundo cribado independiente de los 273 (E1): protocolo, paquetes, `kappa.py`, `resultados.md`, `discrepancias.md`, `muestraAcuerdos.md` (adjudicados el 2026-11-18), `elegibilidadAdjudicados.csv` (texto completo del que pasa la adjudicación); y `kappaCandidatos.py`, que calcula el acuerdo de los candidatos de las otras vías |
| `elegibilidad/` | Elegibilidad a texto completo de los 118 (E2, E4, E4.3-bis): archivos por lote, `armonizacion.csv`, `confirmaciones.csv` (confirmación de los autores, 2026-11-18), `registro.csv` y `recuentos.json` (generados), `confirmacionesPendientes.md`, `README.md` |
| `extraccion/` | Fichas de extracción de los incluidos (41 completas, 5 de 2026-11-14 y 13 ligeras del lote 3, más las de exclusiones propuestas), `matrizAtributoTactica.md`, cierres de lote |
| `calidad/` | Evaluación de la calidad (E3): `instrumento.md`, `piloto.md`, `reglasDeAplicacion.md`, una ficha por estudio en `evaluaciones/`, segunda evaluación de la muestra en `segundaEvaluacion/`, `acuerdo.md`, `conciliacion.md`, `resultados.csv`, `resumen.md` |
| `bolaDeNieve/` | Bola de nieve de un nivel (E5): protocolo, guiones, datos, cribado, segundo cribado y acuerdo, texto completo, `elegibilidad-1.csv`, fichas de los incluidos, `resumen.md` |
| `busquedaSuplementaria/` | Búsqueda suplementaria en fuentes abiertas (E5): lo mismo, más `sensibilidad.md` (validación de la cadena) y `revisionesCompetidoras.md` |
| `sintesis/` | Método de síntesis y asignación a P1–P3 (`metodo.md`, E6), contabilidad PRISMA (`contabilidadPrisma.md`), su guion de otras fuentes (`contarOtrasFuentes.py`) y los hallazgos (`hallazgos.md`) |

Los textos completos descargados de versiones abiertas están en `material-local/slr-candidatos/`, que no
se versiona; los del corpus, en la biblioteca de grupo de Zotero.

## 2. Flujo con sus números

Escenario (i), decisiones confirmadas; entre paréntesis, el escenario (ii) «sin exclusiones de los 46
incluidos hasta el 2026-11-14», como sensibilidad, cuando difiere.

**Identificación en Scopus y cribado** (`sintesis/contabilidadPrisma.md` §1–§2).

1. Registros identificados con la cadena congelada: 335. Filtro de tipo documental: −62. Cribados: 273.
2. Primer cribado: excluidos por título y resumen 155 (114 sin código registrado); pasan 118. Tras la
   adjudicación del punto 3: excluidos 162 (107 sin código registrado); buscados 111.
3. Segundo cribado independiente: kappa 0,859 [0,794; 0,916]; 19 discrepancias (11 que pasan solo en el
   segundo, 8 solo en el primero), adjudicadas el 2026-11-18: pasa 1 (`9H6NNB76`, excluido a texto
   completo por no-CI3) y no pasan 18, sin cambio en los incluidos (`segundoCribado/discrepancias.md`,
   `sintesis/contabilidadPrisma.md` §4); `elegibilidad/consolidar.py` la incorpora.

**Elegibilidad a texto completo** (`elegibilidad/README.md` §4).

4. De los 111: no recuperados 33; evaluados 78.
5. Excluidos a texto completo 29 (21): no-CI3 13, CE4 10, no-CI4 3, CE1 2, CE5 1. Duplicado CE7: 1 (0),
   informe adicional de un estudio incluido.
6. **Incluidos del corpus: 48 (57)**, confirmados el 2026-11-18; 49 informes.

**Identificación por otros métodos** (`sintesis/contabilidadPrisma.md` §3).

7. Bola de nieve: 1930 obras únicas → 141 cribadas (101 sin resumen) → 20 pasan → 4 recuperadas y
   evaluadas → 2 incluidas (`BN006`, `BN090`). Kappa del segundo cribado 0,863; 5 discrepancias,
   adjudicadas el 2026-11-18.
8. Búsqueda suplementaria: 715 obras únicas → 319 cribadas → 48 pasan → 15 recuperadas y evaluadas → 6
   incluidas: ruta PRINCIPAL 4 (`BS211`, `BS212`, `BS213`, `BS299`), ruta S-L 2 (`BS088`, `BS155`). Kappa
   0,818; 15 discrepancias, adjudicadas el 2026-11-18 (pasan 7, todos de la ruta S-L, ninguno incluido).
9. **Total de estudios incluidos: 56 (65)**: 48 (57) del corpus y 8 de otras fuentes; sin la ruta S-L,
   54 (63). La ruta S-L entra en la caja, separada (decisión de los autores del 2026-11-18, paso 4).
   `sintesis/contarOtrasFuentes.py` suma los 8 a lo que diga `elegibilidad/recuentos.json`.

**Calidad** (`calidad/resumen.md`).

10. Los 48 del corpus: alta 9, media 21, baja 18 (definitiva: reglas R1–R7 adoptadas y muestra
    conciliada el 2026-11-18; con los 49 de antes de confirmar y sin conciliar, 10, 21 y 18). Segunda evaluación de 10: acuerdo de
    banda 10/10, de ítem 155/171; las 16 discrepancias de ítem, conciliadas: cambia la banda de `LPH2JHA6`
    (alta → media). Los 8 de otras fuentes: alta 1, media 2, baja 5 (`BS213`, evaluado el 2026-11-18,
    baja).

**Síntesis** (`sintesis/metodo.md`, `sintesis/hallazgos.md`).

11. Asignación de los 48 a P1–P3 (P1 39, P2 41, P3 16) y a cinco líneas (L1 8, L2 5, L3 10, L4 7, L5 18);
    los 8 de otras fuentes, aparte (L1 3, L5 5). 14 hallazgos con su confianza y sensibilidad, y 6 vacíos.

## 3. Guiones que regeneran cada cifra

Todos usan solo la biblioteca estándar. Desde la raíz del repositorio:

| Cifra | Comando | Escribe |
|---|---|---|
| Primer cribado registro a registro | `python3 documentacion/slr/registro/construirRegistro.py` | `registro/decisionesPrimerCribado.csv` |
| Kappa, discrepancias y muestra de acuerdos del corpus | `python3 documentacion/slr/segundoCribado/kappa.py` | `segundoCribado/resultados.md`, `discrepancias.md`, `muestraAcuerdos.md` |
| Pruebas del cálculo del kappa | `python3 -m unittest discover -s documentacion/slr/segundoCribado -p "test_*.py"` | — |
| Kappa de los candidatos de las otras vías | `python3 documentacion/slr/segundoCribado/kappaCandidatos.py` | `bolaDeNieve/acuerdoCribado.md`, `busquedaSuplementaria/acuerdoCribado.md` (sin la resolución de los autores ni la muestra de acuerdos: hay que conservarlas antes de regenerar) |
| Registro de elegibilidad y contabilidad PRISMA del corpus | `cd documentacion/slr/elegibilidad && python3 consolidar.py` (o `--comprobar`, que no escribe y falla si algo no coincide) | `elegibilidad/registro.csv`, `recuentos.json` |
| Caja PRISMA de otros métodos y totales | `python3 documentacion/slr/sintesis/contarOtrasFuentes.py` | Nada: aplica la resolución de las discrepancias de cada `acuerdoCribado.md`, imprime la caja y falla si no cuadra con los `resumen.md`, `conteos.json`, `textoCompleto.md` y CSV de cada vía o si falta alguna resolución |
| Puntuaciones de calidad (aritmética, normalización, vía y destino) | `cd documentacion/slr/calidad && python3 consolidar.py` | `calidad/resultados.csv` |
| Acuerdo de la segunda evaluación de calidad | `cd documentacion/slr/calidad && python3 acuerdo.py` | `calidad/acuerdo.md` (con `--conciliacion` regenera `conciliacion.md` y borraría lo que los autores hayan escrito) |
| Bola de nieve y búsqueda suplementaria | Secuencias de `bolaDeNieve/resumen.md` §7 y `busquedaSuplementaria/resumen.md` §7 | Datos, paquetes y cribados de cada vía |

## 4. Lo que decidieron los autores

Una sola lista, en el orden en que se hizo: primero lo que cambia qué estudios entran, después lo que
cambia cuánto pesan, y al final lo que se declara. Todos los pasos se cerraron el 2026-11-18.

1. ~~**Adjudicar las discrepancias del segundo cribado del corpus.**~~ Hecho el 2026-11-18.
   `segundoCribado/discrepancias.md`: de las 19, pasa 1 de las 11 que solo pasaba el segundo cribado
   (`9H6NNB76`, excluido a texto completo por no-CI3 en `segundoCribado/elegibilidadAdjudicados.csv`) y
   ninguna de las 8 que solo pasaba el primero. Excluidos por título y resumen 162, buscados 111, no
   recuperados 33, evaluados 78 (`sintesis/contabilidadPrisma.md` §4); `elegibilidad/consolidar.py` lo
   incorpora y las cifras de §2 lo reflejan.
2. ~~**Revisar la muestra de acuerdos del corpus.**~~ Hecho el 2026-11-18.
   `segundoCribado/muestraAcuerdos.md`: 26 de 254 acuerdos; 24 confirmados y discrepan `QWHKM7JW` y `RPULKEBA`, que
   debieron excluirse en título y resumen y ya están excluidos a texto completo con el mismo criterio.
3. ~~**Adjudicar las discrepancias del cribado de los candidatos.**~~ Hecho el 2026-11-18.
   `bolaDeNieve/acuerdoCribado.md`: de las 5, pasa `BN087` (sin versión abierta) y no pasan 4, entre ellas
   `BN126` (no-CI5: la misma obra es de 2019), que el primer cribado hacía pasar.
   `busquedaSuplementaria/acuerdoCribado.md`: de las 15, pasan 7, todos de la ruta S-L; solo `BS120` tiene
   versión abierta legible y sale a texto completo por CE4, `BS028` tiene una URL abierta cuya descarga se
   rechazó y 5 no tienen versión abierta. Se revisó además una muestra del 10 % de los acuerdos (14 y 31,
   semilla 20261118), toda confirmada. Pasan 20 y 48; ningún incluido cambia. La resolución está en una
   tabla de cada `acuerdoCribado.md`, que aplica `sintesis/contarOtrasFuentes.py`.
4. ~~**Decidir si la ruta S-L de la búsqueda suplementaria entra en la caja PRISMA.**~~ Hecho el
   2026-11-18: entra, separada dentro de la caja, y el total sin ella se da como sensibilidad. La cadena de
   búsqueda decide qué se identifica y no qué es elegible: `BS088` y `BS155` cumplen CI1–CI5 y CE1–CE7 como
   cualquier incluido, la ruta se inscribió antes de ejecutarse y se cribó dos veces con su acuerdo, y
   dejarlos fuera descartaría evidencia elegible. Total: 56; sin la ruta S-L, 54.
5. ~~**Confirmar las exclusiones y el duplicado del corpus.**~~ Hecho el 2026-11-18.
   `elegibilidad/confirmacionesPendientes.md` §1–§3: las 34 exclusiones y el duplicado (`2ELB7TYN`, que en
   PRISMA 2020 cuenta como informe adicional del estudio incluido `SGGNRE7P`) se confirman tal como se
   propusieron.
6. ~~**Confirmar las decisiones dudosas que no son exclusiones.**~~ Hecho el 2026-11-18.
   `elegibilidad/confirmacionesPendientes.md` §4: `RLKRDDYE` queda como no recuperado con la identidad CE7
   anotada como probable (CE7 exige comparar los dos textos); se confirman `44ZIKGIP`, `ETCED4GD`,
   `LMZZLYG5`, `NWDYEGS9`, `R3BKH983` y `ZI97FKET` (lo local y la nube son dos centros de datos de un mismo
   clúster, E4.3-bis 1) y `ELY9YAAQ`: su aporte principal es un método de estimación de la energía y las
   emisiones de aplicaciones de microservicios, no una decisión de colocación, de modo que CE4 (E4.3 a) no
   aplica; la frontera (energía por componente de infraestructura) queda anotada.
7. ~~**Confirmar las inclusiones del corpus.**~~ Hecho el 2026-11-18. `elegibilidad/confirmaciones.csv`
   (de ahí sale la columna `estado_confirmacion` de `registro.csv`): se confirman 48 y **`DUEP8RSF` pasa a
   excluido por CI3** (broker de mensajes con sensores y consumidores que el texto no presenta como
   sistema de microservicios). Se confirman también los no recuperados del lote 3. Con la adjudicación
   del paso 1, el corpus queda en **48 incluidos**, 29 exclusiones a texto completo, 1 duplicado y 33 no
   recuperados; `sintesis/metodo.md` §5, `sintesis/hallazgos.md`, la calidad y el manuscrito ya lo
   reflejan.
8. ~~**Confirmar la elegibilidad de los evaluados por otros métodos.**~~ Hecho el 2026-11-18.
   `bolaDeNieve/elegibilidad-1.csv` (4) y `busquedaSuplementaria/elegibilidad-{1,2}.csv` (14), columna
   `estado_confirmacion`: se confirman 17 de las 18 y **`BS213` pasa a incluido** (CI4 pide una táctica, no
   una medición, y su modelo difiere lo no crítico a ventanas de bajo carbono con la intensidad de carbono
   dentro de la decisión; no mide energía; ficha ligera en `busquedaSuplementaria/fichas/`). Se evaluó
   además `BS120` (paso 3): excluido por CE4. Otras fuentes: 8 incluidos y 11 exclusiones a texto
   completo. `BS213` tiene su evaluación de calidad (banda baja, 0,18) y su asignación en
   `sintesis/metodo.md` §5.3 (L1, D y O).
9. ~~**Abrir a mano las versiones abiertas cuya descarga automática se rechazó.**~~ Decidido el
   2026-11-18: no se abren. Corpus: 3 (`Y5RZUE4D`, `B9IF5KY2`, `JV2UC4TQ`; `elegibilidad/README.md` §5).
   Otras vías: 26 (6 de la bola de nieve y 20 de la búsqueda suplementaria, con `BS028`; URL en cada
   `textoCompleto.md`). Quedan como no recuperados, con el control de acceso como motivo, que no se eludió.
10. ~~**Conciliar la calidad de la muestra evaluada dos veces.**~~ Hecho el 2026-11-18, después del paso
    11. `calidad/conciliacion.md`: las 16 discrepancias, con valor y motivo del PDF; 6 con el valor de la
    primera evaluación, 9 con el de la segunda y 1 con el de R5. Cambian 9 ítems en 7 fichas de primera
    evaluación (sección «Conciliación del 2026-11-18»; `consolidar.py` la aplica y la coteja con
    `conciliacion.md`). Cambia una banda: `LPH2JHA6`, de alta (0,76) a media (0,74).
11. ~~**Decidir las reglas de aplicación R1–R7.**~~ Hecho el 2026-11-18.
    `calidad/reglasDeAplicacion.md` §5: se adoptan las siete sin cambios, con su motivo; las 2 fichas de
    segunda evaluación con cambios llevan ya su sección de normalización. Ninguna regla cambia una banda.
12. ~~**Decidir si `LPH2JHA6` y `PADJYJWH` cuentan como un solo estudio.**~~ Hecho el 2026-11-18
    (`calidad/resumen.md` §4): cuentan como uno (mismo grupo y misma línea, instrumento §7.3), como ya
    hacía `sintesis/hallazgos.md`. Contarlos por separado no cambiaría la confianza de ningún hallazgo.
13. ~~**Declarar quién hizo cada etapa**~~ (E1.5; PRISMA 2020, ítems 8 y 9). Hecho el 2026-11-18: la
    declaración está en el anexo F.5 de la tesis, con las de financiamiento, conflictos de intereses,
    protocolo y disponibilidad de datos (ítems 24b, 25, 26 y 27).

Después de cada paso hay que volver a ejecutar el guion que corresponde (sección 3) y, si cambia el
conjunto incluido, revisar `sintesis/metodo.md` §5 y la confianza de `sintesis/hallazgos.md`.

## 5. Incoherencias conocidas entre archivos

Se dejan los dos valores a la vista salvo donde se indica que se resolvió.

- ~~**Decisiones de los autores del 2026-10-18.**~~ Resuelta el 2026-11-18: son siete. El protocolo §11
  nombra nueve informes sin PDF en esa decisión; `NS7ULEKG` tiene hoy PDF y está incluido, y `DE3C9Y5F`
  se evaluó sobre el manuscrito aceptado y está excluido por CE5. Quedan los seis de
  `noRecuperados-lotes12.csv` y `JV2UC4TQ`, que figura en `lote3-C.csv` porque se le localizó una versión
  abierta que no se pudo descargar. `elegibilidad/registro.csv` ya decía siete; la cabecera de
  `elegibilidad/README.md`, que decía seis, se corrigió.
- **Semillas de la bola de nieve.** La bola de nieve partió de las 41 fichas admitidas el 2026-11-13; 18 de
  los 48 incluidos de hoy no fueron semillas (`sintesis/contabilidadPrisma.md` §3.2).
- **DOI de las otras fuentes.** `BS155` y `BS299` imprimen un DOI que difiere del que dio el paquete de
  candidatos (fichas de extracción); `BS211` y `BS212` no imprimen DOI.
