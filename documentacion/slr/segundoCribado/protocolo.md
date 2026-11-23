# Segundo cribado independiente de título y resumen

Inscrito el 2026-11-14, antes de ejecutar el segundo cribado. Enmienda al punto 9 del protocolo de
revisión, que renunciaba a calcular kappa.

## Objeto

Los 273 registros de la colección `01-identificacion-scopus` se criban por segunda vez, de forma
independiente del primer cribado, para medir el acuerdo y detectar decisiones dudosas.

## Procedimiento

1. **Material.** Los siete paquetes que usó el primer cribado: `muestraCalibracion30.md` y
   `ola{1,2,3}-{A,B}.md`. Contienen título, año, autores, DOI y resumen de cada registro, sin decisiones.
2. **Criterios.** Los del protocolo (CI1–CI5, CE1–CE7, no-CI3, no-CI4) y las tres reglas confirmadas el
   2026-10-18, tal como figuran en la cabecera de los paquetes. No se añaden reglas nuevas.
3. **Ceguera.** El segundo cribado no consulta las decisiones del primero (`cribado*.md`,
   `cierreTituloAbstract.md`, `listaMaestra118.md`), las fichas de extracción ni el manuscrito. Decide
   solo con título y resumen, sin texto completo ni conocimiento de la sede.
4. **Registro.** Una fila por registro: identificador del paquete, clave, decisión (`incluir`, `excluir`,
   `frontera`), criterio, clase (`diseño`, `operacional`, `revisión`, `medición`, u otra que se declare) y
   una frase literal del resumen como evidencia.

## Análisis inscrito

- **Variable principal:** pasa o no pasa a texto completo. `incluir` y `frontera` cuentan como «pasa».
  Para el primer cribado se toma la decisión final registrada (pertenencia a `listaMaestra118.md`).
- **Estadístico:** kappa de Cohen con intervalo de confianza del 95 % por remuestreo (10 000 réplicas,
  semilla 20261114), acuerdo observado, acuerdo positivo y acuerdo negativo, y PABAK. Se informa la tabla
  2×2 completa.
- **Secundario:** acuerdo en el código de criterio entre los registros que ambos excluyen, y kappa por
  paquete.
- **Sin parada ni repetición.** El segundo cribado se ejecuta una vez. No se repite ni se ajusta tras ver
  el acuerdo.

## Resolución de discrepancias

Cada discrepancia en la variable principal se lista en `discrepancias.md` con las dos decisiones, sus
criterios y la evidencia. La resuelven los dos autores por consenso, con el resumen delante y, si hace
falta, el texto completo. La resolución y su motivo quedan registrados. Además, los autores revisan una
muestra aleatoria del 10 % de los acuerdos (semilla 20261114).

Un registro que el segundo cribado pasa y el primero excluyó, y que la adjudicación confirma, entra a
elegibilidad a texto completo como cualquier otro.
