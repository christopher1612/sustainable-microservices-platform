# Sensibilidad de `k` y regla ingenua

Registro de S10. Se barre `k` sobre las trazas ya registradas de Sock Shop y Online Boutique y se compara el motor con la regla ingenua «seleccionar siempre la arista con más llamadas». No se usa el clúster. El resultado completo está en `sensibilidadK.json`. Lo genera `plataforma/entorno/sensibilidad_k.py`; con `--check` recalcula y sale con 1 si difiere del registro guardado.

## Qué se barrió

- Predicado del motor: R1/R2 disparan si `p(e) ≥ k/n`; R4, si `r(e) ≥ k/n` sobre bytes. `n = |E|`, aristas de aplicación con llamadas.
- Malla: `k` de 1,0 a 10,0 en pasos de 0,25 (37 valores), que contiene los `k` inscritos 2, 4 y 8. La activación la decide el propio motor (`motor.evaluar`), al que se le entrega la malla en lugar de los `k` inscritos; los `k` inscritos se evalúan además con el motor sin cambios.
- `k*(e) = p(e)·n` es el mayor `k` con el que la arista todavía dispara. El margen es `k*` menos el `k` inscrito más cercano (en empate, el menor).

## Datos usados

| Sistema | Grupo | Ventanas | Fuente |
|---|---|---|---|
| Sock Shop | censo (referencia, sin bytes) | 1, 5 y 10 usuarios | `aristasCenso.json` (aristas agregadas) |
| Sock Shop | `original`, `r2`, `r4` | 1, 5 y 10 usuarios | `coberturaSpans.jsonl` (spans cliente con bytes), contrastado con `coberturaR1R4.json` |
| Online Boutique | celdas completas | 1/2, 5/1, 5/2, 10/1, 10/2 | `segundoSistemaSpans.jsonl.gz`, contrastado con `segundoSistema.json` |

Se excluye la celda 1/1 de Online Boutique: no está completa (un span servidor del frontend con HTTP ≥ 500). En `coberturaR1R4` y `segundoSistema` las aristas y las reglas recalculadas coinciden con el registro. En el censo las aristas coinciden, pero el registro no trae R1/R2: se generó con el predicado estricto `p(e) > k/n`, anterior al commit `77b9e53` que pasó a `≥` (véase `aristasCenso.md`).

## `k` crítico por arista

Solo aristas con `k*` ≥ 1. El resto queda por debajo de 1 y no dispara en ningún punto de la malla.

| Sistema / grupo | Arista | `p(e)` | `k*` llamadas | Margen | `k*` bytes (R4) | Dispara en `k` inscritos |
|---|---|---|---|---|---|---|
| Sock Shop censo | orders → user | 0,5000 | 2,0000 | 0,00 | — | 2 (R1/R2) |
| Sock Shop `original` | orders → user | 0,5000 | 2,0000 | 0,00 | 2,3307 | 2 (R1/R2 y R4) |
| Sock Shop `r2` | las cuatro aristas | 0,2500 | 1,0000 | −1,00 | user 1,8691; payment 1,2964 | ninguno |
| Sock Shop `r4` | orders → user | 0,5000 | 2,0000 | 0,00 | 1,6175 | 2 (R1/R2) |
| Online Boutique | frontend → productcatalogservice | 0,4063–0,4267 | 5,6885–5,9741 | +1,69 a +1,97 | — | 2 y 4 |
| Online Boutique | frontend → currencyservice | 0,2521–0,2743 | 3,5292–3,8400 | −0,47 a −0,16 | — | 2 |
| Online Boutique | frontend → cartservice | 0,0801–0,0822 | 1,1221–1,1514 | −0,88 a −0,85 | — | ninguno |

Online Boutique no registra bytes por arista, así que R4 no aplica. Ningún sistema dispara en `k = 8`.

Estabilidad entre ventanas: en cada grupo de Sock Shop el conjunto disparado es el mismo en todas las ventanas y en todos los `k` de la malla. En Online Boutique el conjunto es el mismo en los tres `k` inscritos, pero cambia en `k = 3,75` (currencyservice dispara solo en 5/2 y 10/2) y en `k = 5,75` (productcatalogservice deja de disparar en 5/2).

## Comparación con la regla ingenua

| Sistema / grupo | Elección ingenua | `k = 2` | `k = 4` | `k = 8` |
|---|---|---|---|---|
| Sock Shop censo, `original`, `r4` | orders → user (única) | coinciden | el motor se abstiene | el motor se abstiene |
| Sock Shop `r2` | empate de las cuatro aristas en 150 llamadas: sin elección única | el motor se abstiene | el motor se abstiene | el motor se abstiene |
| Online Boutique | frontend → productcatalogservice (única) | el motor agrega currencyservice | coinciden | el motor se abstiene |

Sobre la malla completa, la regla ingenua nunca se abstiene. El motor se abstiene en 32 de 37 puntos en Sock Shop de referencia, en 36 de 37 después de R2 y en 17 o 18 de 37 en Online Boutique. Nunca disparan aristas distintas de la que elige la regla ingenua: cuando el motor dispara, la arista con más llamadas está incluida.

## Lectura

La regla ingenua elige siempre una arista, también después de R2 y en un grafo uniforme, donde ni siquiera tiene una elección única. El motor se abstiene cuando ninguna arista concentra llamadas respecto de `n`; solo en `k = 1` dispara siempre, porque la arista mayor siempre alcanza la media `1/n`. En Sock Shop la recomendación sobre orders → user depende de la igualdad en `k = 2` (margen 0): con `k = 2,25` ya no dispara. En Online Boutique la elección en `k = 4` tiene holgura (margen entre +1,69 y +1,97), pero currencyservice queda a 0,16–0,47 de entrar en `k = 4`. El valor de `k` decide cuántas aristas se recomiendan; no cambia cuál es la primera.
