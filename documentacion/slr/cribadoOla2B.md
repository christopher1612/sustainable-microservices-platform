# Cribado de la ola 2, mitad B

**Paquete:** `documentacion/slr/ola2-B.md`  
**Etapa:** título y abstract. Estas decisiones no entran todavía a la matriz de extracción.

El cribado entregó 18 inclusiones, 22 exclusiones y 0 fronteras. La dirección corrige tres decisiones y una clase.

## Correcciones de decisión

| Id | Clave | Entregado | Corregido | Por qué |
|---|---|---|---|---|
| W2B18 | `Q5DFVCR5` | excluir CE3 | incluir, operacional | El abstract reporta una orquestación de arquitecturas tipo microservicio con 21,9 % menos gasto energético. La nube no es un dominio de aplicación. |
| W2B26 | `RPULKEBA` | excluir CE3 | incluir, medición | Compara frameworks REST y entornos de ejecución por consumo de recursos y eficiencia energética. REST no es un dominio como un UAV o un edificio. |
| W2B31 | `SI97F7R3` | excluir CE2 | incluir, operacional | GAS usa DVFS como política de control para microservicios en el edge. No rediseña el procesador. |

## Corrección de clase

| Id | Clave | Entregado | Corregido | Por qué |
|---|---|---|---|---|
| W2B10 | `PADJYJWH` | incluir, arquitectónica | incluir, mixta | Xiao, Gao y Bogner miden tácticas y patrones. Distribuir pods es operacional. Caché, Backend for Frontend y Request Bundle son de diseño. |

## Lo que se sostiene

`PVCE4GE9` queda en no-CI4: la energía es un ejemplo de SLO, y el resultado reportado es el cumplimiento del SLO. `NXUUPS4K` queda en no-CI4: el aporte es el descubrimiento de recursos y la potencia es una medición secundaria sin comparación. `QTP7YREF` entra como arquitectónica: antipatrones de energía, entre ellos microservicios demasiado habladores. `Q6K44ERE` entra como medición: diagnóstico de consumo en sistemas de microservicios.

## Balance corregido

| Resultado | Registros |
|---|---:|
| Inclusión, pasa a texto completo | 21 |
| Exclusión en título y abstract | 19 |
| Frontera | 0 |
| Total | 40 |
