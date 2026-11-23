# Registro registro a registro del primer cribado

`decisionesPrimerCribado.csv` tiene una fila por cada uno de los 273 registros cribables de la colección
`01-identificacion-scopus` (`H2KMHFAC`) y la decisión final del primer cribado de título y resumen. Lo
genera `construirRegistro.py` a partir de los documentos del primer cribado; no se escribe a mano.

```text
python3 documentacion/slr/registro/construirRegistro.py
```

El guion termina con código 1 si alguna comprobación falla.

## Qué es y qué no es

Es la **reconstrucción** del primer cribado con lo que el repositorio conserva: los paquetes (qué registro
tenía cada identificador), la lista de los 118 que pasaron, y las correcciones y códigos que las notas de
cada lote escriben. Las tablas completas que entregó el cribado de cada lote (`id, key, decision,
criterion, class, evidence, note`, pedidas en la cabecera de `ola1-A.md`) no se conservaron. Por eso:

- La **decisión** (pasa / no pasa) se conoce para los 273: es la pertenencia a `listaMaestra118.md`.
- El **código de exclusión** solo se conoce cuando una nota lo escribe. En los demás casos el campo dice
  `no registrado`. No se completa por deducción: escribir hoy esos códigos sería una decisión nueva, no
  una reconstrucción. El segundo cribado independiente (`../segundoCribado/protocolo.md`) es el que
  aportará un código para cada registro.
- La **decisión entregada** antes de la verificación solo se conoce para los registros corregidos.

## Columnas

| Columna | Contenido |
|---|---|
| `clave` | Clave del ítem en Zotero |
| `id_paquete` | Identificador en el paquete de cribado (`C01`…, `WA01`…, `W2A01`…) |
| `paquete` | `calibracion`, `ola1-A`, `ola1-B`, `ola2-A`, `ola2-B`, `ola3-A`, `ola3-B` |
| `anio`, `doi`, `titulo` | Tal como figuran en el paquete |
| `decision` | `pasa` o `no pasa` a texto completo |
| `decision_detalle` | `incluir`, `frontera (pasa)` o `excluir` |
| `criterio` | Código de exclusión registrado, `no registrado`, o `no aplica` si pasa |
| `fuente_criterio` | Archivo y línea donde consta el código (o el motivo sin código) |
| `clase` | Clase corregida de `listaMaestra118.md` para los que pasan (los del lote 3 constan como `operacional`) |
| `lote` | Lote de texto completo (1, 2 o 3) para los que pasan |
| `fuente_decision` | Línea de `listaMaestra118.md`, o «ausente de listaMaestra118.md» |
| `correccion` | Corrección posterior registrada: tipo y valores entregado y corregido |
| `fuente_correccion` | Archivo y línea de la corrección |
| `nota` | Observaciones (intercambios de claves, par de mismo título, motivo sin código) |

## Comprobaciones que hace el guion

| Comprobación | Resultado (2026-11-14) |
|---|---|
| Registros en los siete paquetes | 273, sin claves repetidas |
| Pasan / no pasan | 118 / 155, como `cierreTituloAbstract.md` y el protocolo §5 y §11 |
| Pasan y se excluyen por paquete, frente al cierre | Coinciden los siete: 15/15, 14/26, 17/23, 16/24, 21/19, 18/24, 17/24 |
| Lotes de los que pasan | 21 / 30 / 67, como `listaMaestra118.md` |
| Claves de la lista maestra presentes en los paquetes | 118 de 118 |
| Clases que las notas de cribado atribuyen frente a la lista maestra | 56 contrastadas, ninguna discrepa |
| Códigos registrados solo para registros excluidos | Sí |

Además se contrastó, sobre una copia de solo lectura de la base local de Zotero, que las 273 claves son
exactamente los ítems de `01-identificacion-scopus` y que los 118 que pasan son exactamente los de
`02-pasan-titulo-abstract` (`DH5QTFSE`).

## Resultado

| Conjunto | Registros |
|---|---:|
| Pasan a texto completo | 118 (117 incluidos y 1 frontera, `44ALZ2L7`) |
| Excluidos en título y resumen | 155 |
| … con código registrado | 41 |
| … sin código registrado | 114 |
| Registros con alguna corrección registrada | 36 |

Códigos registrados: CE3 20, no-CI4 10, CE6 4, CE2 3, no-CI3 3, CE5 1. Ninguna exclusión registrada usa
CE1, CE4 ni CE7.

Correcciones registradas (36 registros): 10 de decisión en las olas, 4 fronteras resueltas como
exclusión (2 en la calibración y 2 en la ola 3A), 2 desacuerdos de calibración resueltos por regla,
2 claves intercambiadas en la ola 2A, 12 de código con la decisión igual (2 en la calibración y 10 en las
olas), 4 de clase (1 en la calibración y 3 en las olas), 1 frontera que pasa (`44ALZ2L7`) y 1 defecto de
copia de clave. El detalle está en la columna `correccion`.

## Inconsistencias detectadas

Se registran aquí, no se corrigen en los documentos de origen.

1. **Códigos conocidos: 41, no 35.** La auditoría (`documentacion/mejora/investigacion/13-auditoria-revision-sistematica.md`,
   §2 y §5.5) cuenta 35 exclusiones con código (15 de la calibración y 20 de las olas). Las notas de las
   olas nombran 26: 5 en la ola 1A, 5 en la 1B (por identificador de paquete: WB04, WB06, WB11, WB15,
   WB25), 6 en la 2A, 2 en la 2B, 4 en la 3A y 4 en la 3B. Uno de ellos, `3H8C7T6Z`, consta solo de forma
   indirecta (siguiente punto). Con o sin él, la cifra es mayor que la de la auditoría.
2. **Par de mismo título.** `3H8C7T6Z` está en el paquete `ola1-A` (WA15), y su pareja `ADS6R3UM` en
   `ola2-A` (W2A25). La nota de la ola 1A no da el código de `3H8C7T6Z`; la de la ola 2A dice que
   `ADS6R3UM` «queda en CE3, igual que el otro DOI del mismo título» (`cribadoOla2A.md:29`). El protocolo
   (§12) preveía decidir el par con CE7, y CE7 no se ejerció. No afecta a los 118: ambos se excluyen.
3. **`HRJ33WTX` (Dronuum, 2027).** La auditoría (§5.10) dice que se excluyó «por dominio». Ninguna nota
   de cribado lo menciona; en el registro consta como excluido con código `no registrado`.
4. **Motivo sin código.** `4TWCH763` (WA26) se excluye con un motivo descrito («la energía es un
   beneficio afirmado del desacoplamiento, sin aporte medible», `cribadoOla1A.md:41`), que corresponde a
   la definición de no-CI4, pero el código no se escribe. Consta como `no registrado` con la nota.
5. **Zotero lista 274 ítems en `01-identificacion-scopus`.** El ítem 274 es `783EVZ2A`, un PDF
   independiente llamado `ETCED4GD.pdf`, sin registro padre. No es un registro bibliográfico: el corpus
   sigue siendo de 273. `ETCED4GD` tiene además su propio PDF adjunto (`PNZ7J4UG`).
6. **Intercambio de claves en la ola 2A.** El cribado atribuyó a `7WGI8UKV` la evidencia de `7SX6VS3I`
   y viceversa (`cribadoOla2A.md:8-15`). Las decisiones corregidas se registran sobre la clave correcta;
   la decisión que se entregó para cada clave no consta.
7. **Defecto de copia en la calibración.** El cribado B escribió la clave de C07 en la fila C08
   (`cribadoMuestra30.md:12`). La decisión registrada corresponde a C08 (`7S7LJCP8`).
8. **Balances entregados frente a corregidos.** En las seis olas, el balance entregado más las
   correcciones de decisión da el balance corregido (por ejemplo, ola 2A: 15 inclusiones entregadas,
   +2 −1 = 16). No se encontró ningún descuadre aritmético.

## Uso en el segundo cribado

`../segundoCribado/kappa.py` lee este archivo como decisión del primer cribado (columna `decision`, y
`criterio` para el acuerdo de código entre exclusiones compartidas). El acuerdo de código solo puede
calcularse sobre las 41 exclusiones con código registrado.
