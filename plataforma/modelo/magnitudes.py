"""Vocabulario cerrado de magnitudes sobre el que el catálogo expresa predicados y guardas.

Las magnitudes de comunicación y de calidad son las de la especificación 01 (§1.2.5 y §1.4);
las de recursos son las métricas de 04 §4.3. El vocabulario está en el código y no en el
catálogo a propósito: una magnitud nueva es código revisado con su definición, y el cargador
puede comprobar G1a (02 §2.8) mirando la clase de cada magnitud que usa un predicado.

Clases:

- ``comunicacion``: llamadas, lecturas, bytes y tasas (pueden disparar);
- ``calidad``: admisión de los datos (requisitos y abstenciones);
- ``ventana``: duraciones de las ventanas;
- ``relevancia``: peso y frecuencia de una operación (se informan, no disparan, 01 §1.4.2);
- ``linea_base``: magnitudes de la línea base k/n y de la regla ingenua (01 §1.4.7);
- ``declaracion``: hechos declarados por el operador, valen 1 (verdadero) o 0 (falso);
- ``operacional``: evidencia de G4 desde manifiestos;
- ``cpu``, ``energia``, ``memoria``, ``contadores``, ``carbono``, ``latencia``, ``red_pod``:
  recursos, que nunca disparan una regla.
"""

from dataclasses import dataclass

CLASES = (
    "comunicacion",
    "calidad",
    "ventana",
    "relevancia",
    "linea_base",
    "declaracion",
    "operacional",
    "cpu",
    "energia",
    "memoria",
    "contadores",
    "carbono",
    "latencia",
    "red_pod",
)

# G1a: un predicado de regla no puede usar ninguna de estas clases (02 §2.8, 04 §4.6, P7).
# 02 §2.8 nombra CPU, energía, memoria, contadores y carbono; 04 §4.6 y P7 añaden la latencia,
# y la red del pod es contexto de R4 (04 §4.3) que el motor heredado ya excluía del disparo.
PROHIBIDAS_EN_PREDICADOS = frozenset({"cpu", "energia", "memoria", "contadores", "carbono", "latencia", "red_pod"})


@dataclass(frozen=True)
class Magnitud:
    id: str
    simbolo: str  # LaTeX, para las tablas generadas
    clase: str
    seccion: str
    descripcion: str
    argumentos: tuple[str, ...] = ()


_M = Magnitud

MAGNITUDES = (
    # Calidad y admisión (01 §1.2.5)
    _M("N_o", r"N_o", "calidad", "01 §1.2.5", "Transacciones completas y nominales de la operación"),
    _M("inc_o", r"\mathrm{inc}_o", "calidad", "01 §1.2.5", "Fracción de trazas incompletas o no nominales de la operación"),
    _M("inc_W", r"\mathrm{inc}_W", "calidad", "01 §1.2.5", "Fracción de trazas ambiguas de la ventana"),
    _M("orf", r"\mathrm{orf}(u \to v)", "calidad", "01 §1.2.5", "Fracción de llamadas de la arista en trazas huérfanas"),
    # Multiplicidad (01 §1.4.1)
    _M("M_t", r"M_t(u \to v)", "comunicacion", "01 §1.4.1", "Multiplicidad por activación en una transacción"),
    _M("R_t", r"R_t(u \to v)", "comunicacion", "01 §1.4.1", "Multiplicidad por transacción"),
    _M(
        "f_rep",
        r"f_{\mathrm{rep}}(o, u \to v; m)",
        "comunicacion",
        "01 §1.4.1",
        "Fracción de transacciones con M_t >= m",
        ("m",),
    ),
    _M(
        "f_tx",
        r"f_{\mathrm{tx}}(o, u \to v; m)",
        "comunicacion",
        "01 §1.4.1",
        "Fracción de transacciones con R_t >= m",
        ("m",),
    ),
    _M("m_tilde", r"\tilde{m}(o, u \to v)", "comunicacion", "01 §1.4.1", "Mediana superior de M_t"),
    _M("m_tilde_T", r"\tilde{m}_T(o, u \to v)", "comunicacion", "01 §1.4.1", "Mediana superior de R_t"),
    # Peso y frecuencia (01 §1.4.2)
    _M("w", r"w(o)", "relevancia", "01 §1.4.2", "Peso de la operación en la mezcla"),
    _M("nu", r"\nu(o)", "relevancia", "01 §1.4.2", "Ejecuciones de la operación por unidad funcional"),
    # Exclusividad y cobertura (01 §1.4.3)
    _M("ex", r"\mathrm{ex}(u, v)", "comunicacion", "01 §1.4.3", "Exclusividad del consumidor sobre el proveedor"),
    _M("cob", r"\mathrm{cob}(v)", "comunicacion", "01 §1.4.3", "Cobertura de entrada del proveedor"),
    _M("n_consumidores", r"|\mathrm{Cons}(v)|", "comunicacion", "01 §1.4.3", "Número de consumidores del proveedor"),
    _M("n_almacenes", r"|\mathrm{Alm}(v)|", "comunicacion", "01 §1.4.3", "Almacenes e intermediarios a los que accede"),
    # Lecturas repetidas entre transacciones (01 §1.4.4)
    _M("n_lecturas", r"|K|", "comunicacion", "01 §1.4.4", "Lecturas del alcance en la meseta"),
    _M("h", r"h(u \to v, ep; \tau)", "comunicacion", "01 §1.4.4", "Tasa de acierto ideal", ("tau",)),
    _M(
        "h_inter",
        r"h_{\mathrm{inter}}(u \to v, ep; \tau)",
        "comunicacion",
        "01 §1.4.4",
        "Tasa de acierto entre transacciones",
        ("tau",),
    ),
    _M("delta", r"\delta", "comunicacion", "01 §1.4.4", "Variación de respuesta entre aciertos"),
    _M("W", r"W", "comunicacion", "01 §1.4.4", "Escrituras al recurso en la ventana"),
    # Sondeo (01 §1.4.5)
    _M("n_m", r"n_m", "comunicacion", "01 §1.4.5", "Llamadas del alcance en la meseta"),
    _M("n_s", r"n_s", "comunicacion", "01 §1.4.5", "Llamadas del alcance en el silencio"),
    _M("lambda_m", r"\lambda_m", "comunicacion", "01 §1.4.5", "Tasa de llamadas en la meseta"),
    _M("lambda_s", r"\lambda_s", "comunicacion", "01 §1.4.5", "Tasa de llamadas en el silencio"),
    _M("q_hat", r"\hat{q}", "comunicacion", "01 §1.4.5", "Cociente silencio/meseta"),
    _M("phi_nc", r"\varphi_{\mathrm{nc}}", "comunicacion", "01 §1.4.5", "Fracción de sondeos sin cambio"),
    _M("regularidad", r"\mathrm{CV}", "comunicacion", "01 §1.4.5", "Coeficiente de variación de los intervalos"),
    _M("D_m", r"D_m", "ventana", "01 §1.4.5", "Duración de la meseta"),
    _M("D_s", r"D_s", "ventana", "01 §1.4.5", "Duración del silencio"),
    # Bytes (01 §1.4.6)
    _M("beta", r"\beta(u \to v, ep, dir)", "comunicacion", "01 §1.4.6", "Bytes por llamada (mediana superior)", ("dir",)),
    _M("B", r"B(o, u \to v)", "comunicacion", "01 §1.4.6", "Bytes por transacción (mediana superior)"),
    _M(
        "u_frac",
        r"u_{\mathrm{frac}}(u \to v, ep, dir)",
        "comunicacion",
        "01 §1.4.6",
        "Fracción no usada de la carga útil",
        ("dir",),
    ),
    _M("S", r"S", "comunicacion", "01 §1.4.6", "Cuerpos en la muestra de la proyección"),
    # Línea base (01 §1.4.7)
    _M("c", r"c(e)", "linea_base", "01 §1.4.7", "Llamadas síncronas de la arista"),
    _M("p", r"p(e)", "linea_base", "01 §1.4.7", "Fracción de llamadas de la arista"),
    _M("r", r"r(e)", "linea_base", "01 §1.4.7", "Fracción de bytes de la arista"),
    _M("k_estrella", r"k^{*}(e)", "linea_base", "01 §1.4.7", "Concentración p(e) n"),
    _M("n", r"n", "linea_base", "01 §1.4.7", "Número de aristas de E"),
    _M("q_arista", r"\lambda_s/\lambda_m", "linea_base", "02 §2.9", "Cociente silencio/meseta por arista (R3 heredada)"),
    # Declaraciones (05 §5.3)
    _M("sin_estado", r"\mathrm{sin\_estado}(v)", "declaracion", "05 §5.3", "El proveedor está declarado sin estado"),
    _M("tolerancia_declarada", r"\mathrm{G5}(v, ep)", "declaracion", "02 §2.8", "Hay declaración G5 para el alcance"),
    _M("no_tolera", r"\mathrm{no\_tolera}", "declaracion", "02 §2.8", "G5 declara que el recurso no tolera obsolescencia"),
    _M("clave_completa", r"\mathrm{clave\_completa}", "declaracion", "02 §2.8", "G5 afirma que la clave determina la respuesta"),
    _M("operacional_declarado", r"\mathrm{op}(s)", "declaracion", "02 §2.8", "El operador declara operacional el patrón"),
    # Evidencia operacional (02 §2.8, G4)
    _M("objetos_autoescalado", r"|\mathrm{HPA}(s)|", "operacional", "02 §2.8", "Objetos de autoescalado que apuntan al servicio"),
    _M("variacion_replicas", r"\Delta\mathrm{rep}(s)", "operacional", "02 §2.8", "Variación de réplicas dentro de la ventana"),
    # Recursos (04 §4.3). Nunca entran en un predicado de regla (G1a).
    _M("theta", r"\theta(s)", "cpu", "02 §2.8", "Fracción de periodos de CFS estrangulados (G1b)"),
    _M("cpu_uf", r"\mathrm{CPU}", "cpu", "04 §4.3", "Tiempo de CPU por unidad funcional"),
    _M("instrucciones_uf", r"\mathrm{INS}", "contadores", "04 §4.3", "Instrucciones por unidad funcional"),
    _M("cpi", r"\mathrm{CPI}", "contadores", "04 §4.3", "Ciclos por instrucción"),
    _M("rss", r"\mathrm{RSS}", "memoria", "04 §4.3", "Memoria residente media"),
    _M("fallos_mayores_uf", r"F_{\mathrm{may}}", "memoria", "04 §4.3", "Fallos de página mayores por unidad funcional"),
    _M("presion_memoria_uf", r"P_{\mathrm{mem}}", "memoria", "04 §4.3", "Presión de memoria por unidad funcional"),
    _M("red_pod_uf", r"\mathrm{RED}", "red_pod", "04 §4.3", "Bytes de red del pod por unidad funcional"),
    _M("energia_paquete", r"E_{\mathrm{pkg}}", "energia", "04 §4.3", "Energía del paquete (RAPL)"),
    _M("energia_asignada_uf", r"\mathrm{EMOD}", "energia", "04 §4.3", "Energía asignada por unidad funcional"),
    _M("carbono_operacional_uf", r"\mathrm{CO_2O}", "carbono", "04 §4.3", "Carbono operacional por unidad funcional"),
    _M("carbono_incorporado_uf", r"\mathrm{CO_2M}", "carbono", "04 §4.3", "Carbono incorporado por unidad funcional"),
    _M("latencia_p50", r"\mathrm{LAT}_{50}", "latencia", "04 §4.3", "Latencia mediana"),
    _M("latencia_p95", r"\mathrm{LAT}_{95}", "latencia", "04 §4.3", "Percentil 95 de la latencia"),
)

VOCABULARIO = {magnitud.id: magnitud for magnitud in MAGNITUDES}
IDENTIFICADORES = tuple(VOCABULARIO)

assert len(VOCABULARIO) == len(MAGNITUDES), "identificador de magnitud repetido"
assert all(m.clase in CLASES for m in MAGNITUDES), "clase de magnitud desconocida"
