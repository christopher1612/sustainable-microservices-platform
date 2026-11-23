# V3: piloto con las trazas de TeaStore

Primer diagnóstico, con el motor congelado, de trazas que no se usaron al diseñar la especificación (07 §7.3, 06 §6.6).

**Datos:** `factibilidadTeaStoreTrazas.json.gz`, de la sonda de factibilidad del segundo sistema (`factibilidadSegundoSistema.md`):
- TeaStore v1.4.2;
- bucle curl de ocho pasos (portada, entrada, categoría, producto, añadir al carrito, carrito, perfil y salida), en 247 s;
- 888 trazas y 6 881 spans.

**Guion:** `plataforma/entorno/piloto_teastore.py`.
- Escribe `pilotoTeaStore.json`.
- Con `--check` recalcula y compara.
- Pruebas: `plataforma/entorno/test_piloto_teastore.py`.

**Valor confirmatorio limitado, declarado antes de leer:** la relectura del etiquetado es una reinterpretación y la operación es
una aproximación.

## 1. Lectura literal

El volcado tal cual da **ningún candidato**, con el motivo a la vista:
- 888 trazas admitidas y 6 881 spans leídos, todos descartados con `destino_no_resuelto`;
- 0 llamadas;
- la advertencia «sin candidatos» con esos conteos.

Cada servicio escribe un span por petición entrante, llamado `op` y etiquetado `span.kind=client`, sin URL, método, destino ni
tamaños. Es el comportamiento que exige P9: el silencio sale como un resultado explicado, no como una abstención con aspecto de
resultado.

## 2. Relectura declarada

**La transformación** se aplica al volcado antes de recolectar, sin tocar el motor:
1. cada span es el lado servidor de su proceso;
2. cada par padre → hijo entre procesos es una llamada;
3. la operación de entrada se aproxima por el conjunto de servicios que llama `webui` en esa traza;
4. las marcas de tiempo, truncadas a milisegundos, declaran 1 000 µs de resolución.

**Calidad de las trazas:** las 888 admitidas; una huérfana.

**Operaciones aproximadas:**

| Operación (firma) | Trazas |
|---|---|
| `GET /auth` | 332 |
| `GET /auth+image+persistence` | 333 |
| `GET /auth+image+persistence+recommender` | 222 |

**Aristas:** cinco.
- `webui → persistence`: 3 552 llamadas;
- `webui → image`: 999;
- `webui → auth`: 998;
- `auth → persistence`: 222;
- `webui → recommender`: 222.

**Resultado del motor** frente a la predicción de 06 §6.6, inscrita con la especificación:

| Operación | Arista | Distribución de `M_t` | `f_rep` | Estado | Predicho |
|---|---|---|---|---|---|
| `GET /auth+image+persistence+recommender` | `webui → persistence` | 12 en 222 de 222 | 1 | **`emitida`** (lote) | `emitida` |
| | `webui → image` | 2 o 3 (111 cada uno) | 1 | **`emitida`** (lote) | `emitida` |
| | `webui → auth`, `webui → recommender` | 1 | 0 | `no_emitida` | — |
| `GET /auth+image+persistence` | `webui → persistence` | 1, 3 o 4 (111 cada uno) | 2/3 | **`emitida`** (lote) | `emitida` |
| | `webui → image`, `webui → auth` | 1 o 2 | 1/3 | `no_emitida` | `no_emitida` |
| `GET /auth` | `webui → auth`, `auth → persistence` | 1 (y 0) | 0 | `no_emitida` | `no_emitida` |

**El motor reproduce la predicción en los siete alcances que fijaba.** R2 se emite en tres alcances y dos aristas. La operación con
12 lecturas a `persistence` por página en todas sus trazas es el patrón de N + 1 lecturas más marcado de los tres sistemas.

**Las demás reglas no pueden evaluarse con estas trazas, y el informe lo dice:**
- **R1:** `no_emitida` en `webui → auth`, `webui → recommender` y `auth → persistence`. Se abstiene:
  - en `webui → persistence`, por falta de la declaración de proveedor sin estado (además `ex` = 16/17, porque `auth` también la llama);
  - en `webui → image`, por falta de saturación observada y de evidencia operacional.
- **R3:** se abstiene en los cinco alcances (`sin_silencio`).
- **R4:** se abstiene en todos los alcances, sin tamaños y sin proyección declarada.
- **R5:** se abstiene en todos los alcances, sin huella de respuesta, instancia del consumidor ni tolerancia.

**Líneas base:**
- **`k/n`:** dispara con `k` = 2 sobre `webui → persistence`, que reúne 3 552 de las 5 993 llamadas.
- **Regla ingenua:** elige esa misma arista.
- **En este sistema los tres métodos coinciden en la arista.** El motor añade la operación y la multiplicidad, y una segunda arista
  (`webui → image`) que las líneas base no señalan.

## 3. Lo que limita la lectura

- **La relectura es una hipótesis sobre el etiquetado**, documentada como error en una versión sin mantenimiento.
- **La firma junta páginas distintas.** `GET /auth+image+persistence` agrupa tres tipos de página, uno por cada valor de `M_t`
  (111 trazas cada uno), y su `f_rep` = 2/3 es el de la mezcla. Con la operación real, que el volcado no nombra, la R2 podría
  emitirse en dos de esas páginas y no en la tercera.
- **El punto de acceso del proveedor es desconocido**, y todas las llamadas a un servicio comparten `/op`:
  - la variante (lote) no es interpretable;
  - el recuento de lecturas idénticas tampoco.
- **No hay código revisado ni tratamiento.** El piloto dice dónde emitiría el motor, no si la emisión es correcta ni si ahorraría.

En suma: el motor, sin cambios, reproduce sobre datos no usados al diseñar las predicciones que se inscribieron para ellos. El valor
confirmatorio es el de un piloto.
