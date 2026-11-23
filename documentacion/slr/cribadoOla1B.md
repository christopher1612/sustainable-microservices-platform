# Cribado de la ola 1, mitad B

**Paquete:** `documentacion/slr/ola1-B.md`  
**Etapa:** título y abstract. Estas decisiones no entran todavía a la matriz de extracción.  
**Reglas:** las confirmadas el 2026-10-18.

El cribado entregó 16 inclusiones, 24 exclusiones y 0 fronteras. Aplicó CE3 y CE2 mejor que la mitad A. La dirección corrige una decisión y una clase.

## Corrección de decisión

| Id | Clave | Entregado | Corregido | Por qué |
|---|---|---|---|---|
| WB14 | `JHZL6V2N` | excluir no-CI4 | incluir, plataforma | ENRICO mide energía en el proceso de desarrollo y recomienda cambios, entre ellos pasar de monolito a microservicios. Esa frase no es un eslogan lateral. Es un ejemplo de la recomendación. El aporte es la herramienta. |

## Corrección de clase

| Id | Clave | Entregado | Corregido | Por qué |
|---|---|---|---|---|
| WB22 | `KGNC2NVS` | incluir, arquitectónica | incluir, operacional | Cortellessa y otros generan despliegues alternativos con un algoritmo genético. El trade-off es rendimiento, costo y potencia. No cambia el contrato ni la comunicación. |

## Lo que se sostiene

WB06 y WB15 son CE2: el aporte es una arquitectura de estados C o una unidad de procesamiento, aunque el workload sean microservicios. WB11 nombra energía en el título y reporta costo, no energía: no-CI4. WB25 queda en CE3: el objeto es un servicio de seguridad para transporte, no un scheduling genérico de microservicios. WB04 queda en no-CI4: la descomposición se evalúa por datos de red, y la energía aparece como desafío del envío a la nube.

WB13, `J2CF6BGT`, entra como mixta. Propone Computational Carbon Intensity y despliega aplicaciones de microservicios en teléfonos reutilizados. WB32, `LPH2JHA6`, entra como medición: la granularidad afecta energía y tiempo de respuesta. WB38 entra como revisión.

## Balance corregido

| Resultado | Registros |
|---|---:|
| Inclusión, pasa a texto completo | 17 |
| Exclusión en título y abstract | 23 |
| Frontera | 0 |
| Total | 40 |

## Instrucción para las olas siguientes

Una plataforma que mide energía y puede recomendar un cambio de arquitectura no se excluye como no-CI4. Un optimizador de despliegue que no cambia el diseño del servicio se incluye como operacional, no como arquitectónico.
