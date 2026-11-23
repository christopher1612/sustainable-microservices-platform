# Cribado de la muestra de calibración

**Fecha:** 2026-10-18  
**Paquete:** `documentacion/slr/muestraCalibracion30.md`  
**Criterios:** secciones 6 y 7 de `documentacion/protocoloRevisionSistematica.md`  
**Etapa:** título y abstract. Las reglas de desacuerdo fueron confirmadas por los autores el 2026-10-18. Un incluido de esta tabla pasa a texto completo; todavía no entra a la matriz de extracción.

Dos cribados independientes aplicaron los criterios sin verse entre sí. La columna Guía recoge el acuerdo o la regla ya confirmada.

## Defectos de entrega

- El cribado B copió la clave de C07 (`6RJ3CZA6`) en la fila C08. El título, la cita y la decisión de esa fila corresponden a C08 (`7S7LJCP8`). No es una segunda decisión sobre C07.
- B declaró 14 / 11 / 5. A declaró 14 / 13 / 3. Las cuentas coinciden con sus filas.
- A citó CI4 y B citó CI3+CI4. En los acuerdos de inclusión, ambos exigen objeto microservicio y un aporte de métrica, táctica o herramienta.

## Balance

| Resultado de la decisión | Registros |
|---|---:|
| Inclusión, pasa a texto completo | 14 |
| Exclusión en título y abstract | 15 |
| Frontera que sí pasa a texto completo | 1 |
| Total | 30 |

Acuerdo de decisión: 28 de 30. No se calcula kappa. El desacuerdo útil está en C12 y C13. C23 coincide en excluir y discrepa en el código. C14 coincide en incluir y discrepa en la clase.

## Comparación

| Id | Clave | A | B | Guía | Estado |
|---|---|---|---|---|---|
| C01 | `2GGPW8IV` | excluir CE3 | excluir CE3 | excluir CE3 | acuerdo |
| C02 | `3HUQXEWH` | incluir, operacional | incluir, operacional | incluir, operacional | acuerdo |
| C03 | `44ALZ2L7` | frontera incluir\|CE4 | frontera incluir\|CE4 | pasa a texto completo | frontera acordada |
| C04 | `4DMWUFUV` | excluir CE6 | excluir CE6 | excluir CE6 | acuerdo |
| C05 | `57AIHYEQ` | incluir, mixta | incluir, mixta | incluir, mixta | acuerdo |
| C06 | `6N7IZBJ6` | incluir, mixta | incluir, mixta | incluir, mixta | acuerdo |
| C07 | `6RJ3CZA6` | incluir, operacional | incluir, operacional | incluir, operacional | acuerdo |
| C08 | `7S7LJCP8` | excluir CE3 | excluir CE3 | excluir CE3 | acuerdo |
| C09 | `9EPN65BA` | incluir, operacional | incluir, operacional | incluir, operacional | acuerdo |
| C10 | `9XBFUL5R` | excluir CE3 | excluir CE3 | excluir CE3 | acuerdo |
| C11 | `AH79SGKA` | excluir CE3 | excluir CE3 | excluir CE3 | acuerdo |
| C12 | `B8B2X6EL` | excluir CE3 | frontera incluir\|CE3 | excluir CE3 | confirmado |
| C13 | `CBALEIWR` | excluir CE4 | frontera incluir\|CE6 | excluir no-CI4 | confirmado |
| C14 | `DHXHSJRB` | incluir, plataforma | incluir, operacional | incluir, plataforma | acuerdo de decisión |
| C15 | `FX5VS3KD` | excluir CE3 | excluir CE3 | excluir CE3 | acuerdo |
| C16 | `GNGKJ8F4` | frontera incluir\|CI3 | frontera incluir\|CI3 | excluir no-CI3 | confirmado |
| C17 | `IDP3X2UU` | incluir, arquitectónica | incluir, arquitectónica | incluir, arquitectónica | acuerdo |
| C18 | `IZ3WMT8A` | excluir CE3 | excluir CE3 | excluir CE3 | acuerdo |
| C19 | `JH3V7N2T` | incluir, operacional | incluir, operacional | incluir, operacional | acuerdo |
| C20 | `K6RGHZDG` | excluir CE6 | excluir CE6 | excluir no-CI4 | confirmado |
| C21 | `P3EDH6QF` | frontera incluir\|CE6 | frontera incluir\|CE6 | excluir no-CI4 | confirmado |
| C22 | `R3BKH983` | incluir, operacional | incluir, operacional | incluir, operacional | acuerdo |
| C23 | `RI7V4DD4` | excluir CE3 | excluir CE5 | excluir CE3 | acuerdo de decisión |
| C24 | `SENWCA8L` | incluir, operacional | incluir, operacional | incluir, operacional | acuerdo |
| C25 | `UJNHCQDA` | excluir CE3 | excluir CE3 | excluir CE3 | acuerdo |
| C26 | `VWX7WVLB` | excluir CE3 | excluir CE3 | excluir CE3 | acuerdo |
| C27 | `W9XHA8RD` | incluir, operacional | incluir, operacional | incluir, operacional | acuerdo |
| C28 | `WI3GQKNF` | incluir, operacional | incluir, operacional | incluir, operacional | acuerdo |
| C29 | `ZAVB6MMR` | incluir, operacional | incluir, operacional | incluir, operacional | acuerdo |
| C30 | `ZDJ9Z26V` | incluir, operacional | incluir, operacional | incluir, operacional | acuerdo |

## Lo que no hace falta reabrir

La inclusión acordada no es refactorización arquitectónica salvo C17, y en parte la clase mixta de C05 y C06. El resto entra como medición, plataforma o táctica operacional. Eso es lo que la RQ2 pidió distinguir, no un fallo del cribado.

C14 mide energía en un pipeline de CI/CD para APIs en contenedores. La decisión de incluir es sólida. La clase correcta es plataforma, no operacional: el aporte es la herramienta de medición, no una táctica de ejecución del microservicio.

C23 se excluye. El código de B, CE5, no se sostiene: el abstract no mide el costo energético del mecanismo de seguridad. Mide latencia, y los watts que aparecen son datos de la máquina industrial. El código de A, CE3, sí corresponde.

C08 queda en `7S7LJCP8`, exclusión CE3, a pesar de la clave mal copiada por B.

## Reglas confirmadas por los autores

1. **Dominio que domina, CE3.** C12 queda excluido. Programar microservicios dentro de una infraestructura de dominio (satélite, UAV, red eléctrica, hogar, almacén) no basta para incluir. Un scheduling energético cuyo objeto son los microservicios en un clúster o edge genérico sigue entrando como táctica operacional.
2. **Mención lateral, no-CI4.** C13, C20 y C21 quedan excluidos en título y abstract. Nombrar energía, carbono o low power como requisito, desafío o beneficio lateral no abre el PDF. CE6 solo se usa si el abstract no nombra energía ni carbono.
3. **Sin objeto microservicio, no-CI3.** C16 queda excluido. Puede volver por bola de nieve si un incluido lo cita. No se recodifica como CE3.

C03 sigue a texto completo. Es la única frontera de la muestra: el costo energético de replicar microservicios puede ser CI4, y el objeto cuantificado es un continuo cloud-fog.

C23 se excluye con CE3, no con CE5. El abstract no mide el costo energético de la seguridad.

## Qué queda fuera de esta muestra

El par de mismo título y DOI distintos (`ADS6R3UM`, `3H8C7T6Z`) no salió en los 30. CE7 no fue ejercido. No se fusiona nada en Zotero.
