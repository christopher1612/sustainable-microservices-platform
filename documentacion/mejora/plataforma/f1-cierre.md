# Plataforma: cierre de F1 (catálogo y modelo de datos)

Cerrada el 2026-11-14. La suite pasa y `bash plataforma/verificar.sh` confirma que todos los recálculos
coinciden byte a byte con los registros versionados; las instantáneas de F0 no cambiaron. El motor
actual se conserva como línea base y su salida es la misma.

## Qué quedó

| Pieza | Dónde | Evidencia |
|---|---|---|
| Modelo de datos tipado y versionado: observación 1.0.0 (cabecera, spans, métricas, energía, manifiestos, declaraciones), informe, catálogo y comparación | `plataforma/modelo/` | `modelo/test_*.py` |
| Lectura y escritura deterministas; tablas JSON Lines comprimidas referenciadas por SHA-256 | `modelo/archivos.py`, `modelo/observacion.py` | escritura invariante al orden de los spans; huella alterada rechazada |
| Versionado: MAYOR desconocido se rechaza con error; MENOR posterior se lee con aviso | `modelo/version.py` | `test_observacion.VersionTests`, `test_comparacion` |
| JSON Schema 2020-12 de cada documento y de cada registro de tabla, generado desde las clases | `modelo/esquemas/*.schema.json` | `test_esquemas`: archivo = generado; el esquema y la clase rechazan las mismas formas (mutaciones aleatorias) |
| Catálogo declarativo: R1–R5 con sus componentes, guardas G1a–G5, parámetros inscritos con principio y rejilla, líneas base `k/n`, ingenua y R3 por arista, enmiendas E1–E3, textos del motor heredado | `plataforma/catalogo/catalogo.json` | `test_cargador`: los valores y rejillas se leen de la tabla de `02-catalogo.md` §2.9 y se comparan |
| Comprobaciones al cargar: G1a, delimitación en lugar de G2, referencias y componentes, huella | `catalogo/cargador.py` | una prueba por comprobación, con el campo nombrado |
| Parámetros efectivos inyectables, con las desviaciones marcadas | `catalogo/parametros.py` | `ParametrosEfectivosTests` |
| Tablas LaTeX de reglas, parámetros y evidencia | `catalogo/tablas.py` → `catalogo/tablas/*.tex` | `test_tablas`: falla si un archivo no coincide; compiladas con pdflatex sin cajas desbordadas |
| Adaptador heredado v0 y camino de vuelta byte a byte | `plataforma/heredado/` | `test_adaptador`: las cuatro familias de instantáneas reproducidas tras escribir y releer; `recalcular_cobertura` y `recalcular_boutique` lo comprueban por celda |
| `CATALOGO`, `ESTADO_DE_VALIDACION`, `k` y `q` del motor actual leídos del catálogo; `evaluar(obs, k=…, q=…)` | `motor/recomendacion.py`, `motor/evaluar.py` | instantáneas intactas; `sensibilidad_k` inyecta `k` y su informe sigue idéntico |
| Spans descartados por motivo en la lectura de trazas | `dependencias/aristas.py` (`aristas_y_descartes`) | visibles en `fuentes[].descartes` de la observación del adaptador |
| `--check` en `recalcular_campana2` y `recalcular_campana3` (código 2 para uso, 1 solo para diferencias) | `entorno/recalcular_campana{2,3}.py`, `verificar.sh` | pruebas de los dos guiones |
| `plataforma validar ARCHIVO` | `cli.py` | `test_cli.ValidarTests`: inválido → 2 con archivo y campo |

## Interfaz para el motor por operación y la recolección

**Modelo** (`plataforma.modelo`):

- `observacion`: `Observacion` y sus partes (`Ventana`, `Fuente`, `Trazado`, `Declaraciones`…), los registros
  de tabla `Span`, `MetricaServicio` y `RegistroEnergia`; `escribir_observacion(directorio, documento, spans,
  metricas, energia)` escribe las tablas no vacías y el documento que las referencia y devuelve la
  observación releída; `leer_observacion(ruta)` devuelve `ObservacionLeida(documento, spans, metricas,
  energia, sha256, avisos)` tras comprobar huellas, tipos, identidad de span y referencias de ventana;
  `evaluabilidad(leida)` dice si es evaluable (fuente truncada → no).
- `informe`: `Informe`, `Resultado`, `Termino`, `GuardaInforme`…; `escribir_informe` valida antes de
  escribir (también lo construido a mano) y devuelve la huella. Los valores que deciden van como racionales
  exactos en cadena (`"17/33"`, `"+inf"`).
- `comparacion`: `Comparacion` (estructura; el veredicto de efecto llega en F4 como campo MENOR).
- `tipos`: `desde_json(Clase, valor)`, `a_json(objeto)`, `ErrorDeValidacion(mensaje, campo, archivo,
  linea, categoria)`; la categoría (`formato`, `version`, `dato`, `identidad`, `huella`) permite al futuro
  `informe` traducir a los códigos de 05 §5.5.
- `magnitudes.VOCABULARIO`: el vocabulario cerrado; una magnitud nueva es código revisado.
- `procedencia`: `VERSION` y `commit_actual()`.

**Catálogo** (`plataforma.catalogo`): `cargar_catalogo()` → `Catalogo` con `documento`, `sha256`,
`regla(id)`, `guarda(id)`, `parametro(id)`, `linea_base(id)`, `huella()`, `enmiendas_aplicadas()`,
`guarda_g1a()` y `parametros_efectivos(sustituciones)` → `ParametrosEfectivos` (`p["phi_rep"]` es una
`Fraction`; `para_informe()` da `entradas.parametros`). `terminos(nodo)` recorre un predicado. El motor por
operación debe implementar, por cada magnitud del vocabulario que usen los predicados, su cálculo, y evaluar
el árbol (`Todos` = conjunción de Kleene, `Alguno` = disyunción, `ExisteOperacion`) con la lógica trivalente
de la enmienda E2; los `requisitos` de cada regla nombran el motivo de abstención.

**Adaptador** (`plataforma.heredado`): `observacion_de_v0(v0, filas, …)` → `(Observacion, [Span])`;
`salida_heredada(documento, spans)` → salida del motor actual; `reproducir(v0, filas, …)` hace las dos cosas
pasando por disco.

Ejemplo mínimo: construir una observación, cargar el catálogo y emitir un informe vacío válido. Se ejecuta
en la suite (`modelo/test_cierre_f1.py`) para que no quede desactualizado.

```python
import tempfile
from pathlib import Path

from plataforma.catalogo import cargar_catalogo
from plataforma.modelo import desde_json, escribir_observacion, evaluabilidad
from plataforma.modelo.informe import (
    Calidad, ConteoTrazas, Entradas, Evaluable, Informe, Ingenua, LineaBase, Plataforma, escribir_informe,
)
from plataforma.modelo.observacion import Observacion, Span
from plataforma.modelo.procedencia import VERSION, commit_actual

nulos = lambda *campos: {campo: None for campo in campos}
documento = desde_json(Observacion, {
    "esquema": "plataforma/observacion", "version": "1.0.0",
    "sistema": {"nombre": "sock-shop", "version": None, "namespace": "ss-a", "imagenes": []},
    "protocolo": nulos("id", "archivo", "sha256", "commit", "condicion", "nivel_carga", "repeticion", "bloque"),
    "anfitrion": nulos("no_turbo", "perf_event_paranoid", "nmi_watchdog", "swappiness", "gobernador",
                       "cpuset_generador", "kernel", "modelo"),
    "ventanas": [{"id": "m1", "tramo": "meseta", "inicio_us": 0, "fin_us": 300_000_000, "trazado": True}],
    "unidad_funcional": {"nombre": "pedido", "criterio_exito": 201, "conteo_externo": [],
                         "operacion": {"servicio_entrada": "front-end", "metodo": "POST", "ruta_plantilla": "/orders"}},
    "fuentes": [{"id": "jaeger", "tipo": "jaeger", "archivo": "jaeger.json", "sha256": "0" * 64, "consulta": None,
                 "limite": 20000, "truncada": False, "descartes": {}}],
    "trazado": {"muestreo": {"politica": "completo", "tasa": 1}, "resolucion_us": {"orders": 1000}, "estructura": "arbol"},
    "clasificacion_servicios": {"clases": {"orders-db": "almacen"}, "servicio_entrada": "front-end",
                                "servicios_con_actividad_propia": [], "almacenes_de": {"orders": ["orders-db"]}},
    "puntos_de_acceso": {"plantillas_ruta": [], "rutas_salud": ["/health"], "metodos_lectura": []},
    "carga": {"generador": "locust", "modelo": "cerrado", "tasa": None, "usuarios": 10,
              "cardinalidad_claves": {}, "semilla": 1},
    "tablas": {},
})
raiz = desde_json(Span, {
    "traza": "t1", "span": "a", "padre": None, "servicio": "front-end", "instancia": None, "tipo": "server",
    "nombre": "POST /orders", "inicio_us": 1000, "duracion_us": 9000, "ventana": "m1",
    "estado": {"error": False, "http": 201, "rpc": None},
})

with tempfile.TemporaryDirectory() as carpeta:
    leida = escribir_observacion(Path(carpeta), documento, [raiz])
    catalogo = cargar_catalogo()
    parametros = catalogo.parametros_efectivos()   # {"m_min": 3} para un punto de la rejilla
    estado = evaluabilidad(leida)
    informe = Informe(
        esquema="plataforma/informe", version="1.0.0",
        entradas=Entradas(observacion_sha256=leida.sha256, catalogo=catalogo.huella(),
                          plataforma=Plataforma(version=VERSION, commit=commit_actual()),
                          parametros=parametros.para_informe(), enmiendas_aplicadas=catalogo.enmiendas_aplicadas()),
        evaluable=Evaluable(valor=estado.valor, motivos=list(estado.motivos)),
        calidad=Calidad(trazas=ConteoTrazas(leidas=1, admitidas=0, ambiguas=0, huerfanas=0, incompletas=0,
                                            no_nominales=0),
                        spans_leidos=len(leida.spans), raices_extra_hoja=0,
                        descartes=leida.documento.fuentes[0].descartes, inc_W=None, orf=[], resolucion_us={}),
        operaciones=[], aristas=[], linea_base=LineaBase(k_n=[], ingenua=Ingenua(elige=[], eleccion_unica=False)),
        guardas=[catalogo.guarda_g1a()], resultados=[], advertencias=[],
    )
    huella = escribir_informe(Path(carpeta) / "informe.json", informe)
```

## Decisiones donde la especificación era ambigua

No se cambió la especificación. En cada caso se tomó la opción más conservadora:

1. **Códigos de salida.** 05 §5.5 reserva 3 para formato o MAYOR desconocido y 4 para observación no
   evaluable (fuente truncada, identidad inconsistente, campo obligatorio ausente); F0 estableció 2 para toda
   entrada rechazada. `validar` mantiene 2, como pidió el encargo; el error lleva su `categoria` para que el
   futuro `informe` 1.0.0 use 3 y 4 sin tocar el modelo. Hay que decidir cuándo se pasa a 05 §5.5.
2. **`N_o ≥ N_min`: ¿término o requisito?** 02 §2.2 lo pone dentro del predicado de R1 y R2 y el ejemplo de
   05 §5.4.1 lo lista como término; 01 §1.2.5 y la tabla de 02 §2.8 lo tratan como requisito (abstención
   `pocas_trazas`). Se codificó como requisito: con pocas trazas se abstiene en lugar de afirmar
   `no_emitida`. El informe puede seguir mostrándolo como término informativo.
3. **Comparadores.** 01 §1.0 dice que las comparaciones son siempre `≥`, pero R5 usa `δ ≤ ε_var` y `W = 0` y R1
   `ex = 1` y `Alm(v) = ∅`. El catálogo admite `>=`, `<=` y `=`; el margen de `≤` y de `=` lo fija F2.
4. **Esquemas de catálogo y comparación.** 05 solo los nombra. El del catálogo sale de 02 §2.0–§2.11; el de la
   comparación fija solo lo ya definido (entradas, comparabilidad, postcondiciones, G3 y G4) y deja el
   veredicto de efecto (04 §4.5) para F4 como campo MENOR; una prueba lo documenta.
5. **Forma de campos que 05 enuncia en prosa.** En los objetos de cabecera cada campo es clave obligatoria que
   puede valer null («no registrado»); `clasificacion_servicios` agrupa el mapa en `clases`; las tablas se
   referencian en `tablas` y `manifiestos` va en línea; `resolucion_us` vale un entero o `"inferida"`;
   `criterio_exito` es un código HTTP; `conteo_externo` es una lista por ventana; `muestreo: null` es «no
   declarado»; el contador de una métrica guarda `{inicio, fin}`. `recursos_relacionados` tiene la forma
   `{proveedor, punto_de_acceso, escrituras}`, que 05 no da.
6. **Declaraciones con origen.** «Toda declaración lleva `origen`», pero `preferencia` es «lista ordenada»: se
   escribió `{orden, origen}`. `operacion_por_firma` («una función») se expresa como datos: lista de
   `{secuencia de puntos de acceso, operacion}`; su semántica de coincidencia la fija F3.
7. **`atributos` del span.** 05 dice «resto de atributos, sin perder ninguno». Se guardan todas las etiquetas,
   también las copiadas a campos estructurados: así el camino de vuelta es exacto y nada se reescribe.
8. **Tamaños de la captura antigua.** Las capturas no declaran si el tamaño es de carga útil o de cable ni si
   va comprimido (05 §5.2, `tamanos.unidad` es obligatorio). El adaptador no rellena `tamanos`: los deja en
   `atributos`. Consecuencia: el motor nuevo se abstendrá de R4 (`tamanos_incompletos`) sobre los datos
   heredados hasta que alguien declare la unidad.
9. **Alcance de G1a.** 02 §2.8 nombra CPU, energía, memoria, contadores y carbono; 04 §4.6 y P7 añaden la
   latencia. Se prohíben las seis clases y, además, los bytes de red del pod, que 04 §4.3 da como contexto de R4
   y el motor actual ya excluía del disparo.
10. **Relación R3–R5.** 02 §2.3 dice «precedencia» y la tabla de §2.7 «exclusión»; se codificó `exclusion` con
    el criterio de §2.7 (`alcance_de_R3`).
11. **Versión del catálogo.** 02 exige cambio de versión del catálogo por enmienda, pero la especificación
    sigue en 1.0 con E1–E3. El catálogo es 1.0.0 y lista las tres enmiendas; el informe las registra en
    `enmiendas_aplicadas`.
12. **Bloque `heredado`.** 05 §5.1 pide reproducir la salida del motor «sobre la observación», pero 1.0.0 no
    tiene dónde poner la declaración de grafo completo, las declaraciones de guardas del motor actual, las
    aristas de fuentes sin spans (registro del *front-end*, grafos del censo) ni las duraciones con que se
    registraron las tasas de silencio. Se añadió el objeto opcional `heredado`, que solo escribe y lee el
    adaptador; ningún predicado nuevo lo usa.
13. **`truncada` en la verificación de R3.** Su registro no dice si Jaeger se truncó; el adaptador escribe
    `false` porque el campo es booleano obligatorio. Es una suposición, no un dato.
14. **Versión de la plataforma.** No existía; `modelo/procedencia.py` fija 0.2.0 (0.1 = F0).

## Lo que queda

| Pendiente | Fase |
|---|---|
| Motor por operación: cálculo de cada magnitud del vocabulario, evaluación trivalente del árbol, estados, márgenes y «por qué no» | F2–F3 |
| Subcomando `informe` que emita `plataforma/informe` 1.0.0 con los códigos 3, 4 y 5 de 05 §5.5 | F2 |
| Recolección (`recolectar`) que escriba observaciones con estructura `arbol`, tamaños con su unidad, métricas, energía y manifiestos | F3 |
| Pasar el motor de coma flotante a racionales comprobando `sensibilidadK.json` byte a byte | F2 |
| `sensibilidad_k --check` no pasa por el adaptador: su informe debe quedar idéntico; el censo y las celdas que lee están cubiertos por `test_adaptador` y `recalcular_cobertura` | F2 |
| Migrar `entorno` a importar `plataforma.*` (no se hizo, por indicación) | F2 |
| Validación con el paquete `jsonschema` como dependencia de desarrollo en la integración continua (la prueba existe y se omite sin él) | F2 |
| Llevar los fragmentos de `catalogo/tablas/` al manuscrito con su título y su discusión | manuscrito |
| Empaquetado (03 §3.3) | F2 |
| `SILENCIO` de `motor/recomendacion.py` sigue en el código: es texto del motor heredado, no del catálogo | — |
