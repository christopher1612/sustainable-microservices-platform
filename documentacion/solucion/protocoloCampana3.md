# Protocolo de la Campaña 3: R2 nativo frente a la referencia

Este protocolo se inscribe y se versiona **antes** de la captura. Repite el protocolo de la campaña 2 (`protocoloCampana2.md`) con los cambios de este documento. Lo que se aparte de él durante la captura se informa como desviación. Los datos del piloto (`pilotoCampana3.*`) no entran en el análisis confirmatorio.

## 1. Pregunta, métrica principal y predicción

- **Pregunta:** ¿cambia R2, realizado de forma nativa en el servicio proveedor, el costo de procesar un pedido en Sock Shop?
- **Métrica principal:** CPU-segundos de `orders` + `user` por pedido completado en la ventana, leídos de `cpu.stat` de cada pod en los bordes exactos de la ventana (igual que en la campaña 2).
- **Hipótesis nula, por nivel:** la mediana de la diferencia pareada B − A es 0. Prueba bilateral.
- **Predicción inscrita:** B reduce el CPU del par. En A, `user` atiende 5 peticiones HTTP por pedido (3 de `orders`, 2 del front-end). En B atiende 3 (1 lectura agregada y 2 del front-end), y la lectura agregada hace en Mongo los mismos tres `find` por ID que las tres lecturas de A. La prueba sigue siendo bilateral, y el resultado se informa en cualquier sentido.
  - *Nota de corrección (2026-11-16, S1, `s1.md`):* el front-end hace 4 peticiones a `user` por pedido, no 2. Los tres censos de S1 contaron 7 peticiones por pedido en la referencia (4 del front-end y 3 de `orders`) por tres vías independientes: spans cliente, spans servidor y `/metrics` de `user`. Con R2 son 5 (4 y 1): «5 → 3 (−40 %)» se lee «7 → 5 (−29 %)». La conclusión de la campaña no cambia: el contraste y su resultado no dependen de esa cuenta.

## 2. Tratamiento

| Brazo | `orders` | `user` |
|---|---|---|
| A (referencia) | `tesis-orders-ref:0.4.7`: upstream 0.4.7 sin cambios | `tesis-user-ref:0.4.7`: upstream 0.4.7 sin cambios |
| B (R2 nativo) | `tesis-orders-r2n:0.4.7`: overlay de R2 que pide `/customers/{id}/checkout?addressId=…&cardId=…` con los IDs del pedido | `tesis-user-r2n:0.4.7`: el mismo binario `/user` con el endpoint `GET /customers/{id}/checkout`, que lee de `user-db` el cliente, la dirección y la tarjeta por ID con la sesión de Mongo del servicio |

- **Misma cadena de compilación en los dos brazos:**
  - `orders` se compila con Maven 3.8.8 y Temurin 8 (`plataforma/refactor/observacion/Dockerfile`).
  - `user` se compila con Go 1.7 y las dependencias fijadas en `glide.lock`, como la imagen oficial (`plataforma/refactor/r2n/user.Dockerfile`, `deps.sh`). La imagen final parte de `weaveworksdemos/user:0.4.7` y reemplaza solo `/user`.
  - Los dos brazos difieren solo en el parche de R2. Reconstrucción: `plataforma/refactor/construir.sh orders-ref orders-r2n user-ref user-r2n`.
- **Sin proxy:** en B, el contenedor `user` corre un único proceso `/user` en el puerto 80, y el tráfico del front-end le llega directo.
- **Equivalencia funcional:** antes y después del intercambio, en cada brazo se crea un cliente con tres direcciones y tres tarjetas. Luego se envía a `orders` un pedido que nombra la segunda dirección y la tercera tarjeta. El pedido almacenado debe llevar exactamente esas dos y no las primeras (paso `equivalence` de `campana3.py`).
- **Manifiestos:** `plataforma/entorno/campana3/` (fase inicial) y `campana3/intercambio/` (segunda mitad). Comparten la base y el componente de la campaña 2, y los servicios `orders` y `user` usan el puerto 80 en las dos copias. `kubectl kustomize` de las dos copias difiere solo en el namespace, el NodePort y las dos imágenes.

## 3. Estado del anfitrión, carga y ventana

**Cambios tras el piloto (`pilotoCampana3.md`):**
- `orders` escucha en el puerto 8080 en las dos copias;
- el calentamiento antes de los bloques y tras el intercambio es de 900 s por copia, porque el JIT de `orders` tarda ~15 min en estabilizarse;
- la equivalencia corre después del calentamiento y reintenta el pedido hasta 5 veces.


Sin cambios respecto de la campaña 2: perfil `performance`, EPP `performance` y `no_turbo=1` (2,6 GHz). El muestreador funciona a 1 Hz y hay 40 cuentas por copia. La pausa tras el inicio de sesión es de 0 s. Cada ventana tiene 60 s de reposo, 30 s de rampa, 180 s medidos y drenaje. Frecuencia de referencia: 2 529 964,49 kHz, la misma de la campaña 2.

## 4. Diseño en bloques con intercambio de copias

- **10 bloques por nivel**, con los niveles 10 y 20 usuarios. Cada bloque tiene cuatro ventanas contiguas en orden ABBA o BAAB sorteado. Semilla **20261112** (`plan_blocks` de `campana2.py`, una sola extracción para los 10 bloques).
- **Intercambio:**
  - Bloques 1 a 5 de cada nivel: A en `ss-a` y B en `ss-b`.
  - Bloques 6 a 10: las imágenes se intercambian entre copias (`campana3/intercambio/`), con 900 s de calentamiento de cada copia.
  - El brazo de cada ventana se lee de la imagen que corre la copia, no de su nombre.
- **Plan exacto:** `plataforma/entorno/campana3/captura.json`. Tiene seis partes:
  1. censo con trazado (120 s de calentamiento con el trazado encendido antes del censo), calentamiento de 900 s por copia con el trazado apagado y equivalencia;
  2. bloques 1 a 5;
  3. intercambio y equivalencia;
  4. bloques 6 a 10;
  5. calibración sintética de 0, 1, 2, 4 y 6 núcleos;
  6. censo final con calentamiento.
- **Tope:** 10 h. Si se alcanza, se analizan los bloques completos hasta ese momento.

## 5. Reglas de validez

Las nueve reglas de la sección 6 de `protocoloCampana2.md`, sin cambios, incluida la regla de memoria relativa al reposo. Una ventana inválida se repite una sola vez. Un bloque entra en el análisis solo si sus dos ventanas A y sus dos ventanas B son válidas.

## 6. Análisis (inscrito)

`plataforma/entorno/analisis_campana3.py`, con 10 000 réplicas de bootstrap y semilla 20261112. Es el análisis de la campaña 2, emparejado por brazo:

1. Por bloque, la diferencia pareada B − A de las medias de las dos ventanas de cada brazo.
2. Wilcoxon de rangos con signo, exacto y bilateral. Hodges–Lehmann con su IC (promedios de Walsh). Efecto relativo a la mediana de A. Holm entre los dos niveles para `cpu_pair`, con α = 0,05.
3. Métricas secundarias: todas las de la campaña 2, más el CPU por pedido de `user-db` y del front-end.
4. Energía: calibración P = P0 + α · núcleos y ΔE = α · ΔCPU en el par y en el namespace, con IC por bootstrap conjunto. También se informa la diferencia pareada directa de RAPL.
5. **Bloques incompletos:** por nivel, los bloques completos e incompletos y las ventanas válidas que quedan fuera del contraste.
6. **Efecto de copia:** la mediana de la diferencia del par en cada fase. Con un efecto de tratamiento t y un efecto de copia c, la primera mitad estima t + c y la segunda t − c; c es la mitad de la diferencia. Es descriptivo y no entra en la prueba.

**Recálculo sin clúster:** `plataforma/entorno/recalcular_campana3.py` reproduce `campana3Resultados.json` desde `campana3.json` y termina con salida 0.

## 7. Criterios de lectura

Son los mismos de la campaña 2. Si se rechaza la nula, el signo y el IC dicen si R2 nativo reduce o aumenta el costo. Si no se rechaza, el IC se informa como cota del efecto. No se afirma ahorro de energía si su IC incluye 0. La comparación con la realización mediante proxy (campaña 2) es entre campañas: se informa como contraste de los efectos relativos, cada uno con su referencia, no como una prueba conjunta.
