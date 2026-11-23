# Cribado de la ola 1, mitad A

**Paquete:** `documentacion/slr/ola1-A.md`  
**Etapa:** título y abstract. Estas decisiones no entran todavía a la matriz de extracción.  
**Reglas:** las confirmadas el 2026-10-18.

El cribado entregó 12 inclusiones, 27 exclusiones y 1 frontera. La dirección corrige dos decisiones y varios códigos. El defecto no es de la regla. Es de aplicación: usó `no-CI3` en abstracts que sí nombran microservicios.

## Correcciones de decisión

| Id | Clave | Entregado | Corregido | Por qué |
|---|---|---|---|---|
| WA18 | `3NSUBZS7` | frontera `no-CI3` | incluir, operacional | El abstract evalúa un controlador que reduce la energía por incidente en un benchmark de microservicios sobre Kubernetes. `no-CI3` no es honesto. |
| WA34 | `6QUAV7DF` | excluir `no-CI3` | incluir, revisión | La review estudia scheduling de Kubernetes para mitigar impacto ambiental, y el abstract sitúa ese scheduling en arquitecturas de microservicios. No es la mención lateral de C13. |

## Códigos corregidos, decisión igual

| Id | Clave | Código entregado | Código corregido |
|---|---|---|---|
| WA01 | `22IX884W` | no-CI3 | CE3 |
| WA08 | `2WW6GXS3` | no-CI3 | CE2 |
| WA19 | `3U9G959H` | no-CI3 | CE3 |
| WA20 | `3VVXYP3X` | no-CI3 | CE3 |
| WA28 | `56FINH5J` | no-CI3 | CE3 |

`no-CI3` queda solo cuando el abstract no hace de los microservicios el objeto. Si los nombra y el dominio domina, es CE3. Si el aporte es el estado C del procesador, es CE2. Si la energía es un eslogan o un desafío, es no-CI4.

## Balance corregido

| Resultado | Registros |
|---|---:|
| Inclusión, pasa a texto completo | 14 |
| Exclusión en título y abstract | 26 |
| Frontera | 0 |
| Total | 40 |

Las 14 inclusiones son: WA03 plataforma, WA04 arquitectónica, WA06 operacional, WA10 operacional, WA16 medición, WA18 operacional, WA22 operacional, WA25 arquitectónica, WA31 operacional, WA32 mixta, WA34 revisión, WA36 operacional, WA38 operacional, WA39 operacional.

WA04, `2MRU8ERV`, es el estudio de extracción de microservicios con fronteras optimizadas para sostenibilidad. Entra. El 21 % que anuncia el abstract no es un resultado de esta tesis.

WA25 entra como arquitectónica porque el abstract reporta la adopción de microservicios serverless como la intervención y la reducción de energía como resultado. WA26 no entra: ahí la energía es un beneficio afirmado del desacoplamiento, sin aporte medible. Esa distinción se mantiene.

## Instrucción para las olas siguientes

Si el abstract nombra microservicios, no se codifica `no-CI3`. Una review de scheduling cuyo aporte es el impacto ambiental, y que sitúa ese scheduling en microservicios, se incluye como revisión.
