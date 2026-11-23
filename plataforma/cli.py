"""Single entry point. It reads recorded sources and prints a traceable report.

It does not contact the cluster, does not choose k, and does not treat
energy as a trigger. Silence is a successful result.
"""

import argparse
import json
import sys
from pathlib import Path

import traceback

if __package__:
    from .informe import DatosInvalidos, informe_de_fuentes
    from .motor.balance import DEFAULT_TOLERANCE
else:
    # Run as a script or imported top-level: plataforma/ is on sys.path.
    from informe import DatosInvalidos, informe_de_fuentes
    from motor.balance import DEFAULT_TOLERANCE

EXAMPLES = Path(__file__).resolve().parent / "ejemplos"
ADVERTENCIA = (
    "Solo R2 tiene un efecto en recursos y energía verificado y atribuido, en un sistema de referencia y "
    "sujeto a su condición de realización. R1, R3 y R4 son provisionales en lo energético. "
    "Un disparo no es un hallazgo."
)

EXIT_OK = 0
EXIT_INTERNAL = 1
EXIT_REJECTED = 2
CODIGOS_DE_SALIDA = """Códigos de salida:
  0  Informe emitido, con reglas o con abstención (guarda, requisito no
     cumplido o grafo sin aristas). El silencio es un resultado.
  1  Error interno del programa. Se imprime la traza. Es un fallo, no un
     resultado.
  2  Entrada rechazada: opciones inválidas o incompatibles, archivo ausente,
     JSON inválido, formato no reconocido, datos inválidos en una fuente o
     en un registro, observación no evaluable u observaciones no
     comparables. La categoría del error va en el mensaje."""

# Option that supplied each source, to name it in a data error.
OPCION_DE_FUENTE = {
    "jaeger": "--jaeger",
    "jaeger-silencio": "--jaeger-silencio",
    "registro-front": "--front",
    "cpu": "--cpu",
    "red": "--red",
    "pods": "--cpu y --red",
    "kepler": "--kepler",
    "observacion": "la observación",
}


def main(argv=None):
    parser = construir_parser()
    args = parser.parse_args(argv)
    return _ejecutar(args)


def construir_parser():
    """El analizador de la línea de comandos con todos sus subcomandos (también para comprobar la ayuda)."""
    parser = argparse.ArgumentParser(
        prog="plataforma",
        description=(
            "Plataforma de diagnóstico de microservicios sobre corridas ya grabadas. Flujo: recolectar (capturas "
            "-> observación congelada), diagnosticar (observación -> informe con recomendaciones, «por qué no», "
            "abstenciones y prioridad), comparar (antes y después de una refactorización), sensibilidad (rejillas "
            "del catálogo), validar (cualquier documento) y visor (un HTML por caso). «informe» es el motor "
            "heredado (línea base k/n). Ningún subcomando contacta el clúster salvo «recolectar vivo», que solo "
            "consulta Jaeger y Prometheus. La energía y el CPU ordenan, no disparan."
        ),
        epilog=CODIGOS_DE_SALIDA,
        formatter_class=argparse.RawDescriptionHelpFormatter,
    )
    sub = parser.add_subparsers(dest="comando", required=True)
    informe = sub.add_parser(
        "informe",
        help="Motor heredado (línea base k/n): integrar fuentes grabadas, motor y recomendación.",
        description=(
            "Motor heredado, conservado como línea base y porque respalda cifras publicadas: integra aristas, "
            "métricas de pod, energía estimada, ventana de silencio, motor y recomendación. Para el diagnóstico "
            "con el catálogo use «recolectar» y «diagnosticar». "
            "No contacta el clúster. No elige un k ni un q. No suma fuentes ni zonas. La energía no dispara. "
            "El silencio es un resultado y sale con código 0."
        ),
        epilog=CODIGOS_DE_SALIDA,
        formatter_class=argparse.RawDescriptionHelpFormatter,
    )
    informe.add_argument("--ejemplo", choices=("silencio", "alternativa"), help="Ejemplo versionado en plataforma/ejemplos/ en lugar de fuentes propias.")
    informe.add_argument("--jaeger", help="JSON de una consulta Jaeger ya grabada. Obligatorio sin --ejemplo.")
    informe.add_argument(
        "--front",
        help="Registro de salida del front-end. Opcional: si falta, el informe lo nombra como fuente omitida.",
    )
    informe.add_argument("--cpu", help="JSON de la consulta de CPU del pod.")
    informe.add_argument("--red", help="JSON de la consulta de red del pod.")
    informe.add_argument("--kepler", help="JSON de kepler_pod_cpu_joules_total.")
    informe.add_argument("--jaeger-silencio", help="JSON Jaeger de la ventana de silencio ya grabada.")
    informe.add_argument(
        "--duracion-meseta",
        type=float,
        metavar="S",
        help="Segundos de la meseta para la tasa de R3. Va con --jaeger-silencio. Por defecto 60.",
    )
    informe.add_argument(
        "--duracion-silencio",
        type=float,
        metavar="S",
        help="Segundos de la ventana de silencio para la tasa de R3. Va con --jaeger-silencio. Por defecto 60.",
    )
    informe.add_argument(
        "--completo",
        action="store_true",
        help="Declaración del operador sobre las fuentes suministradas. No es una detección.",
    )
    informe.add_argument("--json", action="store_true", help="Salida de máquina en lugar del texto.")
    guardas = informe.add_argument_group(
        "declaraciones del operador (guardas)",
        "Declaraciones de quien corre el comando. No son detecciones. Una guarda activa calla todas las reglas.",
    )
    guardas.add_argument(
        "--senal-principal",
        choices=("cpu_millicores", "joules"),
        help="Declara que la señal para partir o unir es CPU o energía. Activa G1.",
    )
    guardas.add_argument(
        "--factor-red-cambio", action="store_true", help="Declara que cambió el factor de red. Activa G3."
    )
    guardas.add_argument(
        "--cambio-de-diseno",
        action="store_true",
        help="Declara que, junto al factor de red, cambió el diseño. G3 no se activa.",
    )
    guardas.add_argument(
        "--operacional", metavar="ETIQUETA", help="Declara el patrón como operacional (por ejemplo keda). Activa G4."
    )
    balance = informe.add_argument_group(
        "balance de recursos del par u -> v",
        "Registros JSON por servicio de una ventana: namespace, magnitud, unidad_funcional, unidades y servicios. "
        "Es contexto y comprobación en lazo cerrado. No entra al disparo.",
    )
    balance.add_argument("--metricas-pods", metavar="JSON", help="Registro de una ventana. Reporta el peso del par.")
    balance.add_argument("--antes", metavar="JSON", help="Registro antes de la intervención. Va con --despues.")
    balance.add_argument("--despues", metavar="JSON", help="Registro después de la intervención. Va con --antes.")
    balance.add_argument(
        "--arista",
        nargs=2,
        metavar=("U", "V"),
        help="Arista u -> v: consumidor U, proveedor V. Obligatoria con --antes y --despues.",
    )
    balance.add_argument(
        "--tolerancia",
        type=float,
        metavar="FRACCION",
        help=f"Cambio relativo que cuenta como sin cambio en antes/después. Por defecto {DEFAULT_TOLERANCE}.",
    )
    visor = sub.add_parser(
        "visor",
        help="Generar el visor de un caso: un único HTML autocontenido a partir de su manifiesto.",
        description=(
            "Lee el manifiesto de un caso (plataforma/visor-caso), verifica la huella SHA-256 de cada documento y su "
            "tipo, y escribe un único HTML autocontenido (SVG, CSS y un mínimo de JavaScript en línea, sin recursos "
            "externos) con el resumen, el grafo, las reglas, el «por qué no», la prioridad, el antes y después, las "
            "campañas, la sensibilidad y la trazabilidad de cada cifra. No recalcula reglas ni estadísticos. "
            "Con --figuras escribe además cada figura como SVG (y PDF si rsvg-convert está instalado)."
        ),
        epilog=CODIGOS_DE_SALIDA,
        formatter_class=argparse.RawDescriptionHelpFormatter,
    )
    visor.add_argument("manifiesto", help="Manifiesto JSON del caso (p. ej. plataforma/visor/casos/sock-shop.json).")
    visor.add_argument("--salida", metavar="HTML", help="Archivo HTML que se escribe.")
    visor.add_argument("--figuras", metavar="DIR", help="Carpeta en la que se escriben las figuras del caso como SVG y PDF.")
    visor.add_argument("--sin-pdf", action="store_true", help="Con --figuras, no convierte a PDF.")
    visor.add_argument(
        "--actualizar-huellas",
        action="store_true",
        help="Reescribe en el manifiesto las huellas de los documentos que cambiaron (y no genera nada).",
    )
    validar = sub.add_parser(
        "validar",
        help="Validar un documento de la plataforma: observación, informe, catálogo o comparación.",
        description=(
            "Valida un documento contra su modelo de datos y su versión: campos, tipos, referencias "
            "entre campos y, en una observación, las tablas referenciadas con su huella SHA-256. "
            "Un error nombra el archivo y el campo. No evalúa ninguna regla."
        ),
        epilog=CODIGOS_DE_SALIDA,
        formatter_class=argparse.RawDescriptionHelpFormatter,
    )
    validar.add_argument("archivo", help="Documento JSON con su campo «esquema».")
    diagnosticar = sub.add_parser(
        "diagnosticar",
        help="Diagnosticar una observación con los predicados por operación del catálogo y emitir el informe.",
        description=(
            "Lee una observación plataforma/observacion 1.x (hasta 1.4.0), calcula las magnitudes de la "
            "especificación, evalúa R1 a R5 con sus requisitos y guardas y emite el informe plataforma/informe: "
            "recomendaciones, «por qué no» con márgenes, abstenciones con su requisito, prioridad (CPU, "
            "instrucciones, energía y carbono asignados como columnas) y líneas base. Con energía de RAPL en la "
            "observación el informe es 1.1.0 y lleva el bloque de carbono (SCI con y sin el término M si se "
            "declara); sin ella, 1.0.0. No contacta el clúster. La energía y el CPU ordenan, no disparan. Una "
            "observación evaluable sale con 0 aunque no haya ninguna recomendación; una no evaluable (fuente "
            "truncada) sale con 2."
        ),
        epilog=CODIGOS_DE_SALIDA,
        formatter_class=argparse.RawDescriptionHelpFormatter,
    )
    diagnosticar.add_argument("observacion", help="Documento de la observación (observacion.json).")
    diagnosticar.add_argument("--salida", metavar="INFORME", help="Escribe el informe JSON, validado, en este archivo.")
    diagnosticar.add_argument("--json", action="store_true", help="Imprime el informe JSON en lugar del texto.")
    diagnosticar.add_argument(
        "--sensibilidad",
        action="store_true",
        help="Incluye en el informe (que pasa a 1.2.0) la rejilla de sensibilidad del catálogo, uno cada vez, la misma de «plataforma sensibilidad». Incompatible con --parametro.",
    )
    diagnosticar.add_argument("--md", action="store_true", help="Imprime el mismo texto legible en Markdown (para pegar en documentos); incompatible con --json.")
    diagnosticar.add_argument(
        "--parametro",
        action="append",
        default=[],
        metavar="ID=VALOR",
        help="Sustituye un parámetro inscrito (sensibilidad); queda marcado como desviado en el informe.",
    )
    _parser_recolectar(sub)
    _parser_comparar(sub)
    _parser_sensibilidad(sub)
    return parser


def _ejecutar(args):
    try:
        if args.comando == "recolectar":
            return _recolectar(args)
        if args.comando == "visor":
            return _visor(args)
        if args.comando == "validar":
            return _validar(args.archivo)
        if args.comando == "diagnosticar":
            return _diagnosticar(args)
        if args.comando == "comparar":
            return _comparar(args)
        if args.comando == "sensibilidad":
            return _sensibilidad(args)
        try:
            report = _report(args)
        except UsageError as exc:
            print(exc, file=sys.stderr)
            return EXIT_REJECTED
        except DatosInvalidos as exc:
            print(_data_error(exc, args), file=sys.stderr)
            return EXIT_REJECTED
        if args.json:
            text = json.dumps(report, indent=2, ensure_ascii=False)
        else:
            text = render(report)
    except Exception as exc:  # noqa: BLE001 - an unexpected fault is reported as such, never as a result
        traceback.print_exc()
        print(f"Error interno: {type(exc).__name__}: {exc}", file=sys.stderr)
        return EXIT_INTERNAL
    print(text)
    return EXIT_OK


def _parser_recolectar(sub):
    recolectar = sub.add_parser(
        "recolectar",
        help="Convertir capturas (trazas, métricas, manifiestos, declaraciones) en una observación congelada.",
        description=(
            "Lee volcados de trazas (API de Jaeger, Zipkin v2, OTLP JSON), el registro del arnés de campañas "
            "(con lo que nombra: volcado del censo, lecturas por pod, RAPL, manifiestos, estado del anfitrión, "
            "precondiciones y registro del generador, cada uno con su huella), capturas de Prometheus y volcados "
            "de manifiestos, con el archivo de declaraciones del sistema, y escribe una observación "
            "plataforma/observacion determinista con la huella de cada fuente, en la versión mínima que expresa "
            "su contenido (1.1.0; 1.2.0 con el estado completo del anfitrión, el registro del generador o la "
            "huella canónica, y entonces con la huella del archivo de declaraciones; 1.3.0 si se declara el "
            "carbono incorporado; 1.4.0 si el censo separa sus consultas o registra el arranque del generador). Una fuente que alcanzó su límite queda marcada como truncada (la observación "
            "no será evaluable)."
        ),
        epilog=CODIGOS_DE_SALIDA,
        formatter_class=argparse.RawDescriptionHelpFormatter,
    )
    modos = recolectar.add_subparsers(dest="modo", required=True)
    comunes = argparse.ArgumentParser(add_help=False)
    comunes.add_argument("--declaraciones", required=True, help="Archivo de declaraciones del sistema (plataforma/declaraciones).")
    comunes.add_argument("--salida", required=True, help="Directorio de la observación (se escribe observacion.json y sus tablas).")
    comunes.add_argument("--manifiestos", action="append", default=[], metavar="[VENTANA,...:]ARCHIVO", help="Volcado de kubectl get … -o json, atado a ventanas si se indican. En el modo arnes se suman a los que nombra el registro y prevalecen para el mismo archivo.")
    comunes.add_argument("--json", action="store_true", help="Imprime el resumen como JSON.")
    archivos_ = modos.add_parser("archivos", parents=[comunes], help="Desde volcados ya capturados.")
    archivos_.add_argument("--jaeger", action="append", default=[], help="Respuesta de /api/traces de Jaeger (JSON o .gz).")
    archivos_.add_argument("--zipkin", action="append", default=[], help="Zipkin v2 JSON.")
    archivos_.add_argument("--otlp", action="append", default=[], help="OTLP JSON (o JSON Lines del exportador a archivo).")
    archivos_.add_argument("--limite", type=int, help="Límite de trazas con que se pidió cada volcado (para detectar truncado).")
    archivos_.add_argument("--consulta", help="Consulta con que se obtuvo el volcado, si se conoce.")
    archivos_.add_argument("--ventana", action="append", default=[], metavar="ID:TRAMO:INICIO_US:FIN_US[:sin_trazado]", help="Ventana de la observación (se repite); sin ninguna, una meseta que cubre todas las trazas.")
    archivos_.add_argument("--prometheus", metavar="CAPTURA", help="Captura de Prometheus (la que escribe el modo en vivo).")
    archivos_.add_argument("--namespace", help="Espacio de nombres de las métricas de Prometheus.")
    arnes_ = modos.add_parser("arnes", parents=[comunes], help="Desde el registro de una campaña o de un censo del arnés.")
    arnes_.add_argument("--registro", required=True, help="Registro del arnés (entorno/campana.py).")
    arnes_.add_argument("--brazo", help="Solo las ventanas de este brazo (copia) del registro.")
    arnes_.add_argument("--nivel", help="Solo las ventanas de este nivel de carga.")
    arnes_.add_argument("--paso", action="append", default=None, help="Ventanas por identificador de paso (se repite).")
    arnes_.add_argument("--incluir-invalidas", action="store_true", help="Incluye ventanas marcadas inválidas por el arnés.")
    arnes_.add_argument("--reposo", action="store_true", help="Incluye los pasos de reposo como ventanas de reposo.")
    arnes_.add_argument("--censo", metavar="PASO", help="Paso de censo del registro; su volcado de Jaeger se lee del registro (archivo_trazas, con su huella), o de --trazas en un registro antiguo.")
    arnes_.add_argument("--trazas", help="Volcado de Jaeger del censo. Solo hace falta si el registro no lo nombra; si lo nombra, lo sustituye (con aviso si difiere).")
    arnes_.add_argument("--limite", type=int, help="Límite de trazas de la consulta del censo. Lo da el registro si lo guarda; esta opción lo sustituye (con aviso si difiere).")
    arnes_.add_argument("--solo-censo", action="store_true", help="Solo el censo, sin las ventanas medidas.")
    arnes_.add_argument("--protocolo", help="Protocolo inscrito (se registra con su SHA-256 y su commit).")
    arnes_.add_argument("--precondiciones", help="Registro de precondiciones (perf_event_paranoid, swappiness…). Sin la opción se lee el que nombra el registro (meta.precondiciones_archivo).")
    vivo_ = modos.add_parser("vivo", parents=[comunes], help="Consultando Jaeger y Prometheus en vivo.")
    vivo_.add_argument("--jaeger", required=True, metavar="URL", help="Base de la API de consulta de Jaeger.")
    vivo_.add_argument("--servicio", action="append", required=True, help="Servicio por el que se consulta (se repite).")
    vivo_.add_argument("--inicio-us", type=int, required=True, help="Inicio del intervalo consultado (µs desde la época).")
    vivo_.add_argument("--fin-us", type=int, required=True, help="Fin del intervalo consultado (µs desde la época).")
    vivo_.add_argument("--limite", type=int, required=True, help="Límite de trazas por consulta.")
    vivo_.add_argument("--ventana", action="append", default=[], metavar="ID:TRAMO:INICIO_US:FIN_US[:sin_trazado]", help="Ventana de la observación (se repite); con --prometheus, se lee en sus bordes.")
    vivo_.add_argument("--prometheus", metavar="URL", help="Base de la API de Prometheus.")
    vivo_.add_argument("--namespace", help="Espacio de nombres de las métricas de Prometheus.")


def _parser_comparar(sub):
    comparar = sub.add_parser(
        "comparar",
        help="Comparar antes y después de una refactorización: postcondición, lazo cerrado, efecto y guardas.",
        description=(
            "Toma la observación de antes (con su informe, o la diagnostica) y la de después y emite el documento "
            "plataforma/comparacion 1.1.0: si las observaciones son comparables, si la transformación se hizo "
            "(postcondición estructural con las mismas magnitudes del motor), qué deja de emitirse al rediagnosticar, "
            "el efecto por unidad funcional con su balance por servicio y su carbono (para R3, en reposo; para R1, "
            "además, el ahorro estático en reposo, que no decide), las guardas G3, G4 y el control del anfitrión, y "
            "el veredicto por recomendación. Con una sola pareja de observaciones el efecto es descriptivo; con "
            "--registro (bloques pareados de una campaña) se aplica el análisis inscrito. Las dos observaciones "
            "deben venir del mismo archivo de declaraciones (misma huella) y del mismo catálogo; unas observaciones "
            "no comparables salen con 2 y su categoría."
        ),
        epilog=CODIGOS_DE_SALIDA,
        formatter_class=argparse.RawDescriptionHelpFormatter,
    )
    comparar.add_argument("antes", help="Observación de antes (observacion.json).")
    comparar.add_argument("despues", help="Observación de después (observacion.json).")
    comparar.add_argument("--informe-antes", metavar="INFORME", help="Informe de la observación de antes; si falta, se diagnostica.")
    comparar.add_argument("--registro", metavar="REGISTRO", help="Registro de campaña con bloques pareados (entorno/campana.py) del que sale el efecto.")
    comparar.add_argument("--brazo-antes", default="A", help="Brazo del registro que es «antes» (por defecto A).")
    comparar.add_argument("--brazo-despues", default="B", help="Brazo del registro que es «después» (por defecto B).")
    comparar.add_argument("--tratada", action="append", default=[], metavar="ID", help="Recomendación tratada (se repite; cada tratada cuenta como efecto lateral de las demás); por defecto, la única emitida.")
    comparar.add_argument("--m-desp", action="append", default=[], metavar="ID=N", help="Multiplicidad esperada después en R2 (por defecto 1).")
    comparar.add_argument("--lateral", action="append", default=[], metavar="ID=U->V", help="Arista con un efecto lateral declarado (queda fuera de «aristas ajenas»).")
    comparar.add_argument("--aviso-no-visible", action="append", default=[], metavar="ID", help="R3: la arista de aviso no es visible en las trazas (declarado).")
    comparar.add_argument("--metrica-principal", default="cpu_namespace", help="Métrica que decide el veredicto: cpu_namespace (por defecto), rapl_package, cpu_par o cpu_afectados.")
    comparar.add_argument("--estimador", default="razon_logaritmica", choices=("razon_logaritmica", "diferencia"), help="Con --registro: razón logarítmica por bloque (por defecto) o diferencia (el inscrito en las campañas 2 y 3).")
    comparar.add_argument("--margen-equivalencia", type=float, metavar="M", help="Margen relativo de equivalencia (p. ej. 0.01).")
    comparar.add_argument("--tolerancia", type=float, default=DEFAULT_TOLERANCE, help="Tolerancia relativa del balance (por defecto 0.01).")
    comparar.add_argument("--declarar", action="append", default=[], metavar="ASPECTO=EVIDENCIA", help="Declaración de control: sin_politicas_operacionales, asignacion_fija o anfitrion_fijo.")
    comparar.add_argument("--parametro", action="append", default=[], metavar="ID=VALOR", help="Parámetro sustituido, igual al del informe de antes.")
    comparar.add_argument("--salida", metavar="COMPARACION", help="Escribe el documento JSON 1.1.0, validado, en este archivo.")
    comparar.add_argument("--json", action="store_true", help="Imprime el documento JSON en lugar del texto.")
    comparar.add_argument("--md", action="store_true", help="Imprime el mismo texto legible en Markdown (para pegar en documentos); incompatible con --json.")


def _parser_sensibilidad(sub):
    sens = sub.add_parser(
        "sensibilidad",
        help="Recorrer las rejillas de sensibilidad del catálogo sobre una observación.",
        description=(
            "Diagnostica la observación con cada valor de la rejilla inscrita de cada parámetro (uno cada vez y, "
            "si se pide, por pares) y devuelve el conjunto de emisiones y lo que cambia respecto del valor inscrito, "
            "con la línea base k/n para cada k de la rejilla heredada. No sugiere ningún valor: ninguna rejilla se "
            "usa para elegir un umbral (02 §2.9)."
        ),
        epilog=CODIGOS_DE_SALIDA,
        formatter_class=argparse.RawDescriptionHelpFormatter,
    )
    sens.add_argument("observacion", help="Documento de la observación (observacion.json).")
    sens.add_argument("--solo", action="append", default=[], metavar="ID", help="Solo estos parámetros (se repite); por defecto, todos los que tienen rejilla.")
    sens.add_argument("--par", action="append", default=[], metavar="ID,ID", help="Recorre también el producto de las rejillas de dos parámetros (se repite).")
    sens.add_argument("--pares", action="store_true", help="Recorre todos los pares de parámetros con rejilla.")
    sens.add_argument("--salida", metavar="JSON", help="Escribe el resultado JSON en este archivo.")
    sens.add_argument("--json", action="store_true", help="Imprime el JSON en lugar de la tabla.")


def _sustituciones(textos, ErrorDeValidacion):
    sustituciones = {}
    for texto in textos:
        nombre, separador, valor = texto.partition("=")
        if not separador or not nombre:
            raise ErrorDeValidacion(f"se espera ID=VALOR, no {texto!r}", "--parametro", categoria="formato")
        sustituciones[nombre] = [v for v in valor.split(",")] if "," in valor else valor
    return sustituciones


def _pares_id(textos, opcion, ErrorDeValidacion):
    salida = {}
    for texto in textos:
        clave, separador, valor = texto.rpartition("=")
        if not separador or not clave or not valor:
            raise ErrorDeValidacion(f"se espera ID=VALOR, no {texto!r}", opcion, categoria="formato")
        salida.setdefault(clave, []).append(valor)
    return salida


def _comparar(args):
    """Comparación 1.1.0: 0 emitida, 2 entrada rechazada o no comparable."""
    if __package__:
        from .catalogo import cargar_catalogo
        from .comparacion import Registro, comparar
        from .comparacion.texto import comparacion_legible
        from .modelo import archivos
        from .modelo.comparacion import escribir_comparacion
        from .modelo.informe import leer_informe
        from .modelo.observacion import leer_observacion
        from .modelo.tipos import ErrorDeValidacion, a_json
    else:
        from catalogo import cargar_catalogo
        from comparacion import Registro, comparar
        from comparacion.texto import comparacion_legible
        from modelo import archivos
        from modelo.comparacion import escribir_comparacion
        from modelo.informe import leer_informe
        from modelo.observacion import leer_observacion
        from modelo.tipos import ErrorDeValidacion, a_json

    try:
        if args.json and args.md:
            raise ErrorDeValidacion("--md y --json son incompatibles", "--md", categoria="formato")
        sustituciones = _sustituciones(args.parametro, ErrorDeValidacion)
        m_desp = {k: v[-1] for k, v in _pares_id(args.m_desp, "--m-desp", ErrorDeValidacion).items()}
        for clave, valor in m_desp.items():
            if not valor.isdigit():
                raise ErrorDeValidacion(f"la multiplicidad de {clave!r} debe ser un entero no negativo, no {valor!r}", "--m-desp", categoria="formato")
        laterales = _pares_id(args.lateral, "--lateral", ErrorDeValidacion)
        declaraciones = {}
        for texto in args.declarar:
            aspecto, separador, evidencia = texto.partition("=")
            if not separador or not aspecto or not evidencia:
                raise ErrorDeValidacion(f"se espera ASPECTO=EVIDENCIA, no {texto!r}", "--declarar", categoria="formato")
            declaraciones[aspecto] = evidencia
        leida_antes = leer_observacion(args.antes)
        leida_despues = leer_observacion(args.despues)
        informe, informe_sha = None, None
        if args.informe_antes:
            informe = leer_informe(args.informe_antes)
            informe_sha = archivos.sha256_de_archivo(args.informe_antes)
        registro = Registro(args.registro, args.brazo_antes, args.brazo_despues) if args.registro else None
        comparacion = comparar(
            leida_antes,
            leida_despues,
            catalogo=cargar_catalogo(),
            sustituciones=sustituciones,
            informe_antes=informe,
            informe_antes_sha256=informe_sha,
            base_antes=Path(args.antes).resolve().parent,
            base_despues=Path(args.despues).resolve().parent,
            registro=registro,
            tratadas=args.tratada,
            intervencion={"m_desp": m_desp, "laterales": laterales, "aviso_no_visible": args.aviso_no_visible},
            metrica_principal=args.metrica_principal,
            estimador=args.estimador,
            margen_equivalencia=args.margen_equivalencia,
            tolerancia=args.tolerancia,
            declaraciones=declaraciones,
        )
    except ErrorDeValidacion as exc:
        print(f"Datos inválidos ({exc.categoria}): {exc}", file=sys.stderr)
        if args.json:
            error = {"categoria": exc.categoria, "archivo": exc.archivo, "campo": exc.campo, "linea": exc.linea, "mensaje": exc.mensaje}
            print(json.dumps({"error": error}, indent=2, ensure_ascii=False))
        return EXIT_REJECTED
    if args.salida:
        escribir_comparacion(args.salida, comparacion)
    print(_salida_legible(args, a_json(comparacion), comparacion_legible(comparacion)))
    if not comparacion.comparable.valor:
        categorias = sorted({m.split(" ")[0] for m in comparacion.comparable.motivos})
        print(f"Observaciones no comparables ({', '.join(categorias)}): no se comprueba ninguna postcondición.", file=sys.stderr)
        return EXIT_REJECTED
    return EXIT_OK


def _sensibilidad(args):
    """Sensibilidad a las rejillas del catálogo: 0 si la observación es evaluable, 2 si no o si la entrada es inválida."""
    if __package__:
        from .catalogo import cargar_catalogo
        from .modelo import archivos
        from .modelo.observacion import leer_observacion
        from .modelo.tipos import ErrorDeValidacion
        from .operaciones.sensibilidad import recorrer, tabla
    else:
        from catalogo import cargar_catalogo
        from modelo import archivos
        from modelo.observacion import leer_observacion
        from modelo.tipos import ErrorDeValidacion
        from operaciones.sensibilidad import recorrer, tabla

    try:
        pares = []
        for texto in args.par:
            partes = [p for p in texto.split(",") if p]
            if len(partes) != 2:
                raise ErrorDeValidacion(f"se espera ID,ID, no {texto!r}", "--par", categoria="formato")
            pares.append(tuple(partes))
        leida = leer_observacion(args.observacion)
        resultado = recorrer(leida, cargar_catalogo(), solo=args.solo or None, pares=pares, todos_los_pares=args.pares, base=Path(args.observacion).resolve().parent)
    except ErrorDeValidacion as exc:
        print(f"Datos inválidos ({exc.categoria}): {exc}", file=sys.stderr)
        if args.json:
            error = {"categoria": exc.categoria, "archivo": exc.archivo, "campo": exc.campo, "linea": exc.linea, "mensaje": exc.mensaje}
            print(json.dumps({"error": error}, indent=2, ensure_ascii=False))
        return EXIT_REJECTED
    if args.salida:
        archivos.escribir_json(args.salida, resultado)
    print(archivos.texto_json(resultado).rstrip("\n") if args.json else tabla(resultado).rstrip("\n"))
    if not resultado["evaluable"]:
        print(f"Observación no evaluable ({', '.join(resultado['motivos'])}).", file=sys.stderr)
        return EXIT_REJECTED
    return EXIT_OK


def _recolectar(args):
    """Escribe la observación de una recolección: 0 escrita, 2 entrada rechazada."""
    if __package__:
        from .modelo.tipos import ErrorDeValidacion
        from .recoleccion import flujos
    else:
        from modelo.tipos import ErrorDeValidacion
        from recoleccion import flujos

    try:
        ventanas = [flujos.ventana_texto(v) for v in getattr(args, "ventana", [])]
        manifiestos = [flujos.manifiesto_texto(m) for m in args.manifiestos]
        if args.modo == "archivos":
            trazas = [("jaeger", r) for r in args.jaeger] + [("zipkin", r) for r in args.zipkin] + [("otlp", r) for r in args.otlp]
            leida, avisos = flujos.desde_archivos(
                args.salida, args.declaraciones, trazas, args.limite, ventanas, manifiestos, args.prometheus, args.namespace, args.consulta
            )
        elif args.modo == "arnes":
            leida, avisos = flujos.desde_arnes(
                args.salida, args.declaraciones, args.registro, args.brazo, args.nivel, args.paso, args.incluir_invalidas, args.reposo,
                args.censo, args.trazas, args.limite, args.solo_censo, args.protocolo, args.precondiciones, manifiestos,
            )
        else:
            leida, avisos = flujos.en_vivo(
                args.salida, args.declaraciones, args.jaeger, args.servicio, args.inicio_us, args.fin_us, args.limite, ventanas,
                args.prometheus, args.namespace, manifiestos,
            )
    except ErrorDeValidacion as exc:
        print(f"Datos inválidos ({exc.categoria}): {exc}", file=sys.stderr)
        if args.json:
            error = {"categoria": exc.categoria, "archivo": exc.archivo, "campo": exc.campo, "linea": exc.linea, "mensaje": exc.mensaje}
            print(json.dumps({"error": error}, indent=2, ensure_ascii=False))
        return EXIT_REJECTED
    if args.json:
        documento = leida.documento
        print(json.dumps({
            "observacion": str(Path(args.salida) / "observacion.json"), "sha256": leida.sha256, "version": documento.version,
            "spans": len(leida.spans), "metricas": len(leida.metricas), "energia": len(leida.energia),
            "ventanas": [v.id for v in documento.ventanas],
            "fuentes": [{"id": f.id, "tipo": f.tipo, "archivo": f.archivo, "sha256": f.sha256, "truncada": f.truncada, "descartes": f.descartes} for f in documento.fuentes],
            "avisos": avisos,
        }, indent=2, ensure_ascii=False))
    else:
        print(flujos.resumen(leida, avisos))
    return EXIT_OK


def _data_error(exc, args):
    if exc.fuente == "balance":
        return f"Balance de recursos: {exc.mensaje}"
    option = OPCION_DE_FUENTE.get(exc.fuente, exc.fuente)
    path = getattr(args, option[2:].replace("-", "_"), None) if option.startswith("--") and " " not in option else None
    where = f"{option} ({path})" if path else option
    return f"Datos inválidos en {where}: {exc.mensaje}"


def _visor(args):
    if __package__:
        from .visor import casos, generar
    else:
        from visor import casos, generar

    try:
        if args.actualizar_huellas:
            cambiados = casos.actualizar_huellas(args.manifiesto)
            print(f"Huellas actualizadas: {', '.join(cambiados)}" if cambiados else "Ninguna huella cambió.")
            return EXIT_OK
        if not args.salida and not args.figuras:
            print("Falta --salida HTML (o --figuras DIR).", file=sys.stderr)
            return EXIT_REJECTED
        if args.salida:
            caso, tamano, _ = generar.generar(args.manifiesto, args.salida)
            print(f"Visor de {caso.nombre}: {len(caso.documentos)} documentos verificados; {args.salida} ({tamano} bytes)")
        if args.figuras:
            escritas = generar.figuras(args.manifiesto, args.figuras, pdf=not args.sin_pdf)
            print(f"Figuras: {len(escritas)} archivos en {args.figuras}")
    except casos.ErrorDeCaso as exc:
        print(str(exc), file=sys.stderr)
        return EXIT_REJECTED
    return EXIT_OK


def _validar(archivo):
    if __package__:
        from .catalogo.cargador import cargar_catalogo_sin_cache
        from .modelo import archivos
        from .modelo.comparacion import leer_comparacion
        from .modelo.informe import leer_informe
        from .modelo.observacion import leer_observacion
        from .modelo.tipos import ErrorDeValidacion
    else:
        from catalogo.cargador import cargar_catalogo_sin_cache
        from modelo import archivos
        from modelo.comparacion import leer_comparacion
        from modelo.informe import leer_informe
        from modelo.observacion import leer_observacion
        from modelo.tipos import ErrorDeValidacion

    lectores = {
        "plataforma/observacion": lambda ruta, avisos: avisos.extend(leer_observacion(ruta).avisos),
        "plataforma/informe": leer_informe,
        "plataforma/comparacion": leer_comparacion,
        "plataforma/catalogo": lambda ruta, avisos: cargar_catalogo_sin_cache(Path(ruta)),
    }
    avisos = []
    try:
        datos, _ = archivos.leer_json(archivo)
        esquema = datos.get("esquema") if isinstance(datos, dict) else None
        if esquema not in lectores:
            raise ErrorDeValidacion(
                f"esquema no reconocido {esquema!r}: se espera uno de {', '.join(lectores)}",
                "esquema",
                archivo,
                categoria="formato",
            )
        lectores[esquema](archivo, avisos)
    except ErrorDeValidacion as exc:
        print(f"Datos inválidos: {exc}", file=sys.stderr)
        return EXIT_REJECTED
    print(f"Válido: {esquema} {datos['version']} ({archivo})")
    for aviso in avisos:
        print(f"Aviso: {aviso}")
    return EXIT_OK


def _diagnosticar(args):
    """Informe 1.0.0 o 1.1.0 de una observación: 0 evaluable, 2 entrada rechazada o no evaluable."""
    if __package__:
        from .catalogo import cargar_catalogo
        from .modelo.informe import escribir_informe
        from .modelo.observacion import leer_observacion
        from .modelo.tipos import ErrorDeValidacion, a_json
        from .operaciones import diagnosticar
        from .operaciones.diagnostico import con_sensibilidad
        from .operaciones.sensibilidad import recorrer
        from .operaciones.texto import informe_legible
    else:
        from catalogo import cargar_catalogo
        from modelo.informe import escribir_informe
        from modelo.observacion import leer_observacion
        from modelo.tipos import ErrorDeValidacion, a_json
        from operaciones import diagnosticar
        from operaciones.diagnostico import con_sensibilidad
        from operaciones.sensibilidad import recorrer
        from operaciones.texto import informe_legible

    try:
        if args.json and args.md:
            raise ErrorDeValidacion("--md y --json son incompatibles", "--md", categoria="formato")
        sustituciones = {}
        for texto in args.parametro:
            nombre, separador, valor = texto.partition("=")
            if not separador or not nombre:
                raise ErrorDeValidacion(f"se espera ID=VALOR, no {texto!r}", "--parametro", categoria="formato")
            sustituciones[nombre] = [v for v in valor.split(",")] if "," in valor else valor
        if args.sensibilidad and sustituciones:
            raise ErrorDeValidacion("--sensibilidad recorre las rejillas desde los valores inscritos: no se combina con --parametro", "--sensibilidad", categoria="formato")
        leida = leer_observacion(args.observacion)
        catalogo = cargar_catalogo()
        base = Path(args.observacion).resolve().parent
        informe = diagnosticar(leida, catalogo, sustituciones, base=base)
        if args.sensibilidad and informe.evaluable.valor:
            informe = con_sensibilidad(informe, recorrer(leida, catalogo, base=base))
    except ErrorDeValidacion as exc:
        print(f"Datos inválidos ({exc.categoria}): {exc}", file=sys.stderr)
        if args.json:
            error = {"categoria": exc.categoria, "archivo": exc.archivo, "campo": exc.campo, "linea": exc.linea, "mensaje": exc.mensaje}
            print(json.dumps({"error": error}, indent=2, ensure_ascii=False))
        return EXIT_REJECTED
    if args.salida:
        escribir_informe(args.salida, informe)
    print(_salida_legible(args, a_json(informe), informe_legible(informe)))
    if not informe.evaluable.valor:
        print(f"Observación no evaluable ({', '.join(informe.evaluable.motivos)}): no se evalúa ninguna regla.", file=sys.stderr)
        return EXIT_REJECTED
    return EXIT_OK


def _salida_legible(args, documento, texto):
    """JSON (--json), Markdown del texto legible (--md) o el texto legible."""
    if __package__:
        from .modelo import archivos
        from .operaciones.markdown import a_markdown
    else:
        from modelo import archivos
        from operaciones.markdown import a_markdown
    if args.json:
        return archivos.texto_json(documento).rstrip("\n")
    if args.md:
        return a_markdown(texto).rstrip("\n")
    return texto.rstrip("\n")


def _report(args):
    files = (args.jaeger, args.front, args.cpu, args.red, args.kepler, args.jaeger_silencio)
    if args.ejemplo and (any(files) or args.completo or _durations_given(args)):
        raise UsageError("Un ejemplo no se mezcla con archivos ni con --completo.")
    declaraciones = _declarations(args)
    balance = _balance_inputs(args)
    if args.ejemplo and (declaraciones or balance):
        raise UsageError("Un ejemplo no se mezcla con declaraciones de guardas ni con registros de pods.")
    if args.ejemplo:
        return _example(args.ejemplo)
    if args.completo and not args.jaeger:
        raise UsageError("No se declara --completo sin la fuente de trazas: falta --jaeger.")
    if not args.jaeger:
        raise UsageError("Falta la fuente de trazas: --jaeger (o --ejemplo).")
    durations = _durations(args)
    jaeger = _json(args.jaeger)
    front = _text(args.front) if args.front else None
    cpu = _json(args.cpu) if args.cpu else None
    red = _json(args.red) if args.red else None
    kepler = _json(args.kepler) if args.kepler else None
    silencio = _json(args.jaeger_silencio) if args.jaeger_silencio else None
    cuerpo = informe_de_fuentes(
        jaeger,
        front,
        cpu,
        red,
        kepler,
        completo=args.completo,
        jaeger_silencio=silencio,
        declaraciones=declaraciones,
        **durations,
        **balance,
    )
    return _envelope(entrada="archivos", completo=args.completo, fixture=False, cuerpo=cuerpo)


def _durations_given(args):
    return args.duracion_meseta is not None or args.duracion_silencio is not None


def _durations(args):
    if not _durations_given(args):
        return {}
    if not args.jaeger_silencio:
        raise UsageError("--duracion-meseta y --duracion-silencio necesitan --jaeger-silencio.")
    durations = {}
    for option, key, value in (
        ("--duracion-meseta", "duracion_meseta_s", args.duracion_meseta),
        ("--duracion-silencio", "duracion_silencio_s", args.duracion_silencio),
    ):
        if value is None:
            continue
        if not value > 0 or value == float("inf"):
            raise UsageError(f"{option} debe ser un número de segundos mayor que cero.")
        durations[key] = value
    return durations


def _declarations(args):
    declared = {}
    if args.senal_principal:
        declared["senal_principal"] = args.senal_principal
        if args.senal_principal == "joules":
            declared["joules"] = True
    if args.factor_red_cambio:
        declared["factor_red_cambio"] = True
    if args.cambio_de_diseno:
        declared["cambio_de_diseno"] = True
    if args.operacional:
        declared["operacional"] = args.operacional
    return declared


def _balance_inputs(args):
    if args.metricas_pods and (args.antes or args.despues):
        raise UsageError("--metricas-pods no se mezcla con --antes ni con --despues.")
    if bool(args.antes) != bool(args.despues):
        raise UsageError("--antes y --despues van juntos.")
    if args.antes and not args.arista:
        raise UsageError("--antes y --despues necesitan --arista U V.")
    if args.tolerancia is not None and not args.antes:
        raise UsageError("--tolerancia solo aplica a --antes y --despues.")
    if args.tolerancia is not None and args.tolerancia < 0:
        raise UsageError("--tolerancia no puede ser negativa.")
    if args.arista and not (args.metricas_pods or args.antes):
        raise UsageError("--arista necesita --metricas-pods o --antes y --despues.")
    if not (args.metricas_pods or args.antes):
        return {}
    inputs = {"arista": tuple(args.arista) if args.arista else None}
    if args.metricas_pods:
        inputs["metricas_pods"] = _json(args.metricas_pods)
    else:
        inputs["antes"] = _json(args.antes)
        inputs["despues"] = _json(args.despues)
    if args.tolerancia is not None:
        inputs["tolerancia"] = args.tolerancia
    return inputs


def _example(name):
    folder = EXAMPLES / name
    if name == "silencio":
        cuerpo = informe_de_fuentes(
            _json(folder / "jaeger.json"),
            _text(folder / "front.log"),
            _json(folder / "cpu.json"),
            _json(folder / "red.json"),
            _json(folder / "kepler.json"),
            completo=False,
        )
        return _envelope("ejemplo:silencio", False, True, cuerpo)
    cuerpo = informe_de_fuentes(
        _json(folder / "jaeger.json"),
        _text(folder / "front.log"),
        None,
        None,
        None,
        completo=True,
    )
    return _envelope("ejemplo:alternativa", True, True, cuerpo)


def _envelope(entrada, completo, fixture, cuerpo):
    return {
        "entrada": entrada,
        "fixture": fixture,
        "completo_declarado": completo,
        "fuentes_de_aristas_sumadas": False,
        "energia_dispara": False,
        "advertencia": ADVERTENCIA,
        **cuerpo,
    }


def render(report):
    lines = [
        "Plataforma de apoyo al diseño",
        f"Entrada: {report['entrada']}",
        report["advertencia"],
        "",
    ]
    if report["fixture"]:
        lines.append("Esto es un fixture. No es una corrida del sistema de referencia.")
        lines.append("")
    lines.append(f"Grafo declarado completo: {'sí' if report['completo_declarado'] else 'no'}")
    lines.append("Las fuentes de aristas no se suman.")
    if "registro-front" in report.get("fuentes_omitidas", []):
        lines.append("Registro del front-end: no suministrado. Sus aristas no entran en E y no se leen como cero.")
    lines.append("")
    lines.append("Aristas")
    if not report["aristas"]:
        lines.append("Ninguna.")
    else:
        for row in report["aristas"]:
            nbytes = "no reportado" if row["bytes"] is None else row["bytes"]
            protocol = ", ".join(row.get("protocolos") or []) or "no reportado"
            lines.append(
                f"{row['origen']}: {row['source']} -> {row['target']}, llamadas {row['calls']}, bytes {nbytes}, "
                f"protocolo {protocol}"
            )
    lines.append("")
    if report["pods"] is None:
        lines.append("CPU y red del pod: no suministradas. No se leen como cero.")
    else:
        n = len(report["pods"])
        lines.append(f"Pods: {n} {'fila' if n == 1 else 'filas'}. No son una arista y no disparan R4.")
    lines.append("")
    if report["energia"] is None:
        lines.append("Energía: no suministrada. No se lee como cero y no entra al disparo.")
    else:
        lines.append(
            f"Energía: {len(report['energia'])} {'fila' if len(report['energia']) == 1 else 'filas'}. Clase estimación. Las zonas no se suman. No entra al disparo."
        )
        for row in report["energia"]:
            lines.append(f"{row['pod']} {row['zone']}: contador {row['joules_total']}")
    lines.append("")
    lines.append("Recomendación")
    if not report["recomendacion"]["recomendaciones"]:
        lines.append("No se emite regla.")
    for item in report["recomendacion"]["recomendaciones"]:
        lines.extend(
            [
                f"{item['regla']} ({item.get('alternativa_de') or 'sin alternativa'})",
                f"Cambio: {item['cambio']}",
                f"Arista: {item['source']} -> {item['target']}",
                f"Trade-off: {item['tradeoff']}",
                *([f"Condición de realización: {item['condicion_de_realizacion']}"] if item.get("condicion_de_realizacion") else []),
                f"Límite: {item['limite']}",
                *_parameter_lines(item),
                f"efecto: {_effect(item['efecto'])} en esta observación",
                f"Estado de la regla: {item['estado']}. {item['evidencia']}",
                "",
            ]
        )
    if report["recomendacion"]["silencio"]:
        lines.append("Silencio")
    for item in report["recomendacion"]["silencio"]:
        kind = f"Guarda {item['guarda']}" if item["guarda"] else "Requisito no cumplido"
        label = f" Etiqueta: {item['etiqueta']}." if item.get("etiqueta") else ""
        lines.append(
            f"{kind}: {item['motivo']}. {item['texto']}{label} Hueco: {item['hueco']}. k elegido: ninguno"
        )
    lines.append("")
    if "balance" in report:
        lines.extend(_balance_lines(report["balance"]))
        lines.append("")
    lines.append("Un disparo no aplica el cambio. Esta entrada no atribuye una reducción al diseño.")
    return "\n".join(lines)


def _balance_lines(balance):
    if balance["modo"] == "antes_despues":
        before, after = balance["antes"], balance["despues"]
        unit = f"por {balance['unidad_funcional']}"
        change = balance["cambio_relativo"]
        return [
            f"Balance antes/después de la intervención en {balance['source']} -> {balance['target']} "
            f"({balance['magnitud']}). Comprobación en lazo cerrado. No entra al disparo.",
            f"Antes: {unit} {_per_unit(before)}; peso del par {_percent(before['peso']['par'])}",
            f"Después: {unit} {_per_unit(after)}; peso del par {_percent(after['peso']['par'])}",
            "Cambio por unidad: "
            + ", ".join(f"{role} {_signed(change[role])}" for role in ("consumidor", "proveedor", "par"))
            + f" (tolerancia {balance['tolerancia'] * 100:.1f} %)",
            f"Veredicto: {balance['veredicto']}",
        ]
    lines = []
    for pair in balance["pares"]:
        if not lines:
            lines.append(
                f"Balance de recursos ({pair['magnitud']}, namespace {pair['namespace']}, "
                f"{pair['unidades']} {pair['unidad_funcional']}). No entra al disparo."
            )
        weight = pair["peso"]
        lines.append(
            f"Par {pair['source']} -> {pair['target']}: peso en el namespace {_percent(weight['par'])} "
            f"(consumidor {_percent(weight['consumidor'])}, proveedor {_percent(weight['proveedor'])}); "
            f"por {pair['unidad_funcional']} {_per_unit(pair)}, namespace {pair['por_unidad']['namespace']:.4g}"
        )
    if not lines:
        lines.append("Balance de recursos: ningún par con datos. No entra al disparo.")
    for edge in balance["pares_sin_datos"]:
        lines.append(f"Par {edge['source']} -> {edge['target']}: sin datos de pods.")
    return lines


def _effect(value):
    return {"no_medido": "no medido"}.get(value, value)


def _per_unit(pair):
    values = pair["por_unidad"]
    return f"consumidor {values['consumidor']:.4g}, proveedor {values['proveedor']:.4g}, par {values['par']:.4g}"


def _percent(value):
    return "no calculable" if value is None else f"{value * 100:.1f} %"


def _signed(value):
    return "no calculable" if value is None else f"{value * 100:+.1f} %"


def _json(path):
    file = Path(path)
    if not file.is_file():
        raise UsageError(f"No se puede leer {path}")
    try:
        return json.loads(file.read_text(encoding="utf-8"))
    except json.JSONDecodeError as exc:
        raise UsageError(f"JSON inválido en {path}: {exc.msg}") from exc
    except UnicodeDecodeError as exc:
        raise UsageError(f"{path} no es texto UTF-8: {exc.reason}") from exc


def _parameter_lines(item):
    if item.get("regla") == "R3":
        informed = item.get("q_informados") or []
        exceeded = item.get("q_superados") or []
        return [
            f"q informados: {', '.join(str(q) for q in informed)}",
            f"q superados: {', '.join(str(q) for q in exceeded)}",
            "q elegido: ninguno",
        ]
    informed = item.get("k_informados") or []
    exceeded = item.get("k_superados") or []
    return [
        f"k informados: {', '.join(str(k) for k in informed)}",
        f"k superados: {', '.join(str(k) for k in exceeded)}",
        "k elegido: ninguno",
    ]


def _text(path):
    file = Path(path)
    if not file.is_file():
        raise UsageError(f"No se puede leer {path}")
    try:
        return file.read_text(encoding="utf-8")
    except UnicodeDecodeError as exc:
        raise UsageError(f"{path} no es texto UTF-8: {exc.reason}") from exc


class UsageError(Exception):
    pass


if __name__ == "__main__":
    raise SystemExit(main())
