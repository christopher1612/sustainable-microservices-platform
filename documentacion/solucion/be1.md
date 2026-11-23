# B-E1: equivalencia de las imágenes de Online Boutique con banderas por defecto — resultados

La captura se hizo según `protocoloBE1.md`, inscrito antes de capturar. Las cuatro reanudaciones del mismo registro y la enmienda del criterio de aborto están declaradas en su §10.

- **Datos** (`documentacion/solucion/`):
  - `be1Registro.json.gz`: la captura analizada: todas las ventanas, rotaciones, comprobaciones de equivalencia y calibración;
  - `be1Resultados.json`: el análisis inscrito (`plataforma/entorno/analisis_be1.py`).

  En el registro versionado, los nombres de los procesos ajenos del anfitrión están anonimizados.
- **Recálculo sin clúster:** `python3 plataforma/entorno/analisis_be1.py --check` reproduce `be1Resultados.json` desde el registro versionado y termina con salida 0.
- **Lo que queda en `material-local/campanas/b-e1/`, con su SHA-256:**
  - `b-e1.json` (`5396940f0b12…`);
  - las muestras de 1 Hz `b-e1Muestras.jsonl.gz` (`6b70bd11fc43…`, 1,9 MB);
  - los registros por viaje y los volcados de manifiestos (`b-e1-viajes/`, 30 MB).

## 1. Veredicto

**Hay equivalencia.** La razón B/A del CPU del espacio de nombres por viaje es 1,0051 (+0,51 %), con un intervalo al 90 % de [−0,05 %; +0,76 %], entero dentro del margen de ±1 %. TOST, con las dos pruebas unilaterales por cambio de signo estratificadas por nivel y orientación: p = 0,002 y 0,016; 9 bloques completos de los 12 inscritos.

| Análisis | Bloques | Razón B/A − 1 (HL) | IC 90 % | Equivalente (±1 %) |
|---|---|---|---|---|
| **Principal** (los dos niveles) | 9 | +0,51 % | [−0,05 %; +0,76 %] | sí |
| L40 | 4 | +0,03 % | — (4 bloques) | no concluyente |
| L75 | 5 | +0,63 % | [−0,15 %; +1,55 %] | no concluyente |
| Sin el primer bloque tras cada rotación | 3 | +0,43 % | — | no concluyente |
| Modelo con todas las ventanas válidas (brazo + posición + copia + bloque) | 52 ventanas | +0,61 % | — | — |

Por nivel no hay bloques suficientes para cerrar el intervalo, y el protocolo no lo exige: el veredicto es el del análisis principal.

| Secundaria | Razón B/A − 1 | IC 90 % | Dentro de ±1 % |
|---|---|---|---|
| CPU de los cuatro servicios con bandera por viaje | +0,76 % | [+0,50 %; +1,03 %] | no (por 0,03 puntos) |
| CPU de `frontend` por viaje | **+1,18 %** | [+0,71 %; +1,70 %] | **no** |
| CPU de `checkoutservice` por viaje | **+1,72 %** | [+1,37 %; +1,97 %] | **no** |
| CPU de `recommendationservice` por viaje | **+1,46 %** | [+1,03 %; +1,91 %] | **no** |
| CPU de `productcatalogservice` por viaje | **−1,43 %** | [−1,59 %; −1,10 %] | **no** |
| RAPL `package` por viaje | +0,03 % | [−0,33 %; +0,96 %] | sí |
| Instrucciones por viaje del espacio de nombres | −0,04 % | [−0,94 %; +0,46 %] | sí |
| Instrucciones por viaje de los cuatro servicios | −0,10 % | [−0,38 %; +0,58 %] | sí |

- **No inferioridad de la latencia p95 del viaje:** +1,31 % [−0,84 %; +3,37 %], por debajo del margen de +5 %.
- **Tasa lograda:** +0,06 % [−1,00 %; +0,46 %], equivalente con margen ±2 %.
- **Equivalencia funcional:** correcta en las cuatro rotaciones y en la final.

## 2. Efecto de copia y orientación

Los bloques en orientación AB (A en `ob-a`) dan d = +1,10 %, +1,27 % y +1,54 %; los seis en BA quedan entre −0,15 % y +0,06 %. Con A en `ob-a`, d mide el efecto del brazo más el de la copia; con A en `ob-b`, el efecto menos la copia. La media de AB es +1,30 % y la de BA −0,03 %:

- **efecto de la copia** `ob-b` frente a `ob-a`: (1,30 + 0,03) / 2 = +0,67 %;
- **efecto del brazo, con las dos orientaciones pesadas por igual:** (1,30 − 0,03) / 2 = +0,64 %.

El modelo con todas las ventanas válidas da lo mismo (brazo +0,61 %, copia +0,63 %). Las cuatro rotaciones existen para equilibrar este efecto. Los tres bloques incompletos son todos de orientación AB: L75-b1 por la memoria (fase p1) y L40-b4 y L40-b5 por la regla de frecuencia (fase p3). Dejan 3 bloques AB frente a 6 BA. La estimación principal (+0,51 %) pesa más la orientación BA y queda algo por debajo de la equilibrada. Con la equilibrada también hay equivalencia: incluso el bloque AB más alto (+1,54 %) con el BA más bajo (−0,15 %) da un efecto de brazo de +0,85 %, dentro del margen.

**Lectura de las secundarias:** como en E1 con Sock Shop, las diferencias por servicio son de tiempo de CPU y no de trabajo: las instrucciones por viaje son equivalentes en el espacio de nombres (−0,04 %) y en los cuatro servicios (−0,10 %). Tres servicios con bandera gastan entre un 1,2 % y un 1,7 % más y `productcatalogservice` un 1,4 % menos, con signos opuestos que se compensan en el total. Estas secundarias por servicio llevan el mismo desequilibrio de orientación que la principal, así que su magnitud está sesgada en la misma dirección. B2 mide sus efectos frente al brazo de referencia de las imágenes con banderas, no frente a las originales.

## 3. Ejecución y validez

- **Captura:** del 2026-11-17 23:29 al 2026-11-18 05:07 (hora local), con cinco arranques del mismo registro (`meta.arranques`).
- **60 ventanas:** 52 válidas y 8 inválidas.
  - Dos por memoria, tras la tarea programada `plocate-updatedb` de las 00:18: `p1-L75-b1-4` (56 fallos mayores) y `p1-L75-b8-1` (lecturas del intercambio).
  - Seis por frecuencia, todas a L40 en la fase p3: entre un 10,3 % y un 11,4 % bajo la referencia de E0. Están repartidas entre brazos (A 3, B 3).
- **Bloques:** 9 completos de 12. Faltan L75-b1 (su repetición b8 también quedó incompleta) y L40-b4 y L40-b5 (sus repeticiones b8 y b9 también). Por estrato: L40 AB 1, L40 BA 3, L75 AB 2, L75 BA 3.
- **Controles de las 52 ventanas válidas:**

| Control | Valor |
|---|---|
| Frecuencia media | entre −9,8 % y −1,2 % de la referencia (2 507 475 kHz) |
| Temperatura máxima del paquete | 62 °C |
| `MemAvailable` mínima | 10,4 GiB; lectura del intercambio ≤ 93 páginas por ventana |
| Copia en espera | ≤ 0,7 % de la activa |
| Drenaje | ≤ 11,5 s |

## 4. Consecuencia para las campañas

Según `protocoloBE1.md` §7, con equivalencia en la métrica principal **B2 se mide por bandera en una sola copia (`ob-x`)**. La cadena de inscripción calculó la misma equivalencia sobre el registro (`inscribir_b.py`) e inscribió B2 a las 05:07.

## 5. Desviaciones

Todas detalladas en `protocoloBE1.md` §10:

1. Parada a las 00:19 por precondición (procesos ajenos, `plocate-updatedb`) y reanudación del mismo registro.
2. Parada a las 02:56 por un fallo del arnés: el criterio de inválidas se evaluaba por fase y no por campaña. Se corrigió y se reanudó.
3. Parada a las 03:15 por el criterio de bloques completos a mitad del plan (6 de 9). Enmienda fechada del criterio de aborto (70 % → 50 %), sin tocar las reglas de validez, y reanudación.
4. Parada a las 05:05 por un fallo del arnés en la retirada final. Se corrigió y se reanudó solo para registrar la retirada.
5. La regla de frecuencia, sin cambios, invalidó seis ventanas L40. Para B2 y B3 la tolerancia pasó al 15 %, decidido antes de inscribirlas.
