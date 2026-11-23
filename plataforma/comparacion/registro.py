"""Efecto en recursos desde un registro de campaña con bloques pareados (04 §4.5).

Lee el registro del arnés (``plataforma/entorno/campana.py``: ``{meta, steps}``) y aplica el análisis
inscrito de las campañas 2 y 3 (``entorno/analisis_campana2.py`` y ``analisis_campana3.py``), sin
modificarlo, generalizado a cualquier métrica por unidad funcional:

- un bloque es un nivel de carga con todas las ventanas de cada brazo válidas (el último intento de cada
  ventana): dos por brazo en el diseño ABBA de las campañas 2 y 3, una por brazo en un diseño de
  Williams como el de S4; el número por brazo es el máximo que el registro tiene en un bloque. La
  diferencia del bloque es la media del brazo «después» menos la del brazo «antes»
  (``analisis_campana3.block_differences``, misma agrupación, mismo orden y mismo filtro con dos por brazo);
- los niveles sin carga (``"sin_carga": true`` en el plan; ``idle_level`` en cada ventana) no tienen
  unidades funcionales: sus métricas son por segundo (``cpu_por_segundo``), para el efecto de R3 en
  reposo (02 §2.3, enmienda E17);
- estimador ``diferencia`` (el inscrito en las campañas 2 y 3): Wilcoxon exacto de rangos con signo,
  Hodges–Lehmann con su intervalo y efecto relativo sobre la mediana del brazo «antes»
  (``analisis_campana2.paired_summary``, llamado tal cual: las cifras son las mismas);
- estimador ``razon_logaritmica`` (el inscrito para las campañas nuevas, 04-evaluacion-experimental
  §4.6): las mismas pruebas sobre ``log(b/a)`` por bloque, con el efecto ``exp(HL) − 1``;
- Holm entre niveles para la métrica principal (``analisis_campana2.holm``), como en las campañas;
- equivalencia, si se declara un margen relativo: el intervalo del efecto relativo dentro de ±margen.

Las métricas de las campañas (``cpu_namespace``, ``rapl_package``, latencias, productividad) se toman de
``analisis_campana3.window_metrics``; las que dependen del alcance de la recomendación (CPU del par y de
los servicios afectados) y las de cada servicio se calculan con la misma fórmula (suma de los segundos
de CPU de ``cpu.stat`` de la copia que corrió la ventana, dividida por los pedidos de la ventana).
"""

import math
import sys
from datetime import datetime
from pathlib import Path

if __package__ and "." in __package__:
    from ..modelo import archivos
    from ..modelo.tipos import ErrorDeValidacion
else:
    from modelo import archivos
    from modelo.tipos import ErrorDeValidacion

ALFA = 0.05  # nivel de las pruebas de los protocolos de las campañas 2 y 3 (Holm entre niveles)
UNIDAD_FUNCIONAL = {
    "nombre": "pedido",
    "operacion": {"servicio_entrada": "front-end", "metodo": "POST", "ruta_plantilla": "/orders"},
    "criterio_exito": 201,
}


def analisis():
    """(analisis_campana2, analisis_campana3, estadistica) tal como los importan los guiones de recálculo.

    Como paquete (``plataforma.comparacion``) se importan del paquete, sin tocar ``sys.path``; como módulo de
    primer nivel (descubrimiento de pruebas con ``plataforma/`` en la ruta), de primer nivel, como antes.
    """
    if __package__ and "." in __package__:
        from ..entorno import analisis_campana2, analisis_campana3
        from ..metricas import estadistica

        return analisis_campana2, analisis_campana3, estadistica
    raiz = str(Path(__file__).resolve().parents[1])
    if raiz not in sys.path:
        sys.path.insert(0, raiz)
    from entorno import analisis_campana2, analisis_campana3  # noqa: E402
    from metricas import estadistica  # noqa: E402

    return analisis_campana2, analisis_campana3, estadistica


def _us(texto):
    return int(round(datetime.fromisoformat(texto.replace("Z", "+00:00")).timestamp() * 1e6))


class Registro:
    """Un registro de campaña: las ventanas de bloque (último intento) con su identificador de paso."""

    def __init__(self, ruta, brazo_antes="A", brazo_despues="B"):
        self.ruta = Path(ruta)
        self.datos, self.sha256 = archivos.leer_json(self.ruta)
        if not isinstance(self.datos, dict) or not isinstance(self.datos.get("steps"), dict):
            raise ErrorDeValidacion("se espera un registro del arnés con «steps»", "steps", str(ruta), categoria="formato")
        self.antes, self.despues = brazo_antes, brazo_despues
        self.filas = []  # (paso, fila)
        for paso, step in self.datos["steps"].items():
            if step.get("type") != "window" or not step.get("attempts"):
                continue
            fila = step["attempts"][-1]
            if fila.get("block") is not None:
                self.filas.append((paso, fila))
        if not self.filas:
            raise ErrorDeValidacion("el registro no tiene ventanas de bloque", "steps", str(ruta), categoria="dato")
        brazos = {f.get("copy") for _, f in self.filas}
        for brazo, opcion in ((brazo_antes, "--brazo-antes"), (brazo_despues, "--brazo-despues")):
            if brazo not in brazos:
                raise ErrorDeValidacion(f"brazo {brazo!r} ausente del registro (hay {sorted(map(str, brazos))})", opcion, str(ruta), categoria="dato")
        if brazo_antes == brazo_despues:
            raise ErrorDeValidacion("los dos brazos deben ser distintos", "--brazo-despues", str(ruta), categoria="dato")
        self.a2, self.a3, self.estadistica = analisis()
        conteo = {}
        for _, fila in self.filas:
            if fila.get("copy") in (brazo_antes, brazo_despues):
                clave = (fila["level"], fila["block"], fila["copy"])
                conteo[clave] = conteo.get(clave, 0) + 1
        self.por_brazo = max(conteo.values())
        por_nivel = {}
        for _, fila in self.filas:
            por_nivel.setdefault(fila["level"], []).append(fila.get("idle_level") is True)
        self.sin_carga = {nivel for nivel, marcas in por_nivel.items() if all(marcas)}
        self.completos = self._completos()
        if not any(self.completos.values()):
            raise ErrorDeValidacion(f"ningún bloque completo ({self.por_brazo} ventanas válidas de cada brazo)", "steps", str(ruta), categoria="dato")

    # ------------------------------------------------------------ bloques

    def _completos(self):
        """{nivel: [bloque]} con ``por_brazo`` ventanas válidas de cada brazo."""
        grupos = {}
        for _, fila in self.filas:
            grupos.setdefault((fila["level"], fila["block"]), []).append(fila)
        salida = {}
        for (nivel, bloque), filas in sorted(grupos.items()):
            validas = [f for f in filas if f.get("valid")]
            n = self.por_brazo
            completo = sum(1 for f in validas if f["copy"] == self.antes) == n and sum(1 for f in validas if f["copy"] == self.despues) == n
            salida.setdefault(nivel, [])
            if completo:
                salida[nivel].append(bloque)
        return salida

    def usadas(self, brazo=None):
        """[(paso, fila)] válidas de los bloques completos, del brazo pedido o de los dos."""
        salida = []
        for paso, fila in self.filas:
            if not fila.get("valid") or fila["block"] not in self.completos.get(fila["level"], ()):
                continue
            if brazo is None or fila["copy"] == brazo:
                salida.append((paso, fila))
        return salida

    def ventanas(self, brazo):
        return [paso for paso, _ in self.usadas(brazo)]

    def intervalos(self, brazo=None):
        """[(paso, inicio_us, fin_us)] de las ventanas usadas, desde ``utc_open`` y ``utc_close``."""
        salida = []
        for paso, fila in self.usadas(brazo):
            if fila.get("utc_open") and fila.get("utc_close"):
                salida.append((paso, _us(fila["utc_open"]), _us(fila["utc_close"])))
        return salida

    def niveles(self, sin_carga=False):
        """Niveles con algún bloque completo: los de carga o, con ``sin_carga``, los de reposo."""
        return sorted(n for n, bloques in self.completos.items() if bloques and (n in self.sin_carga) == sin_carga)

    def diferencias(self, valor):
        """{nivel: [{block, a, b, diff}]} como ``analisis_campana3.block_differences``, para una función por ventana."""
        grupos = {}
        for _, fila in self.filas:
            grupos.setdefault((fila["level"], fila["block"]), []).append(fila)
        salida = {}
        for (nivel, bloque), filas in sorted(grupos.items()):
            validas = [f for f in filas if f.get("valid")]
            a = [valor(f) for f in validas if f["copy"] == self.antes]
            b = [valor(f) for f in validas if f["copy"] == self.despues]
            n = self.por_brazo
            if len(a) != n or len(b) != n or None in a or None in b:
                continue
            media_a, media_b = sum(a) / n, sum(b) / n
            salida.setdefault(nivel, []).append({"block": bloque, "a": media_a, "b": media_b, "diff": media_b - media_a})
        return salida

    # ------------------------------------------------------------ métricas por ventana

    def de_campana(self, clave):
        return lambda fila: self.a3.window_metrics(fila)[clave]

    @staticmethod
    def cpu(servicios):
        """CPU por pedido de un conjunto de servicios (segundos de cpu.stat de la copia que corrió la ventana)."""

        def valor(fila):
            pedidos = fila["journeys"]["orders_in_window"]
            cpu = fila["counters"]["cpu"][fila["namespace"]]
            valores = [(cpu.get(s) or {}).get("cpu_s") for s in servicios]
            if any(v is None for v in valores) or not pedidos:
                return None
            total = valores[0]
            for v in valores[1:]:
                total = total + v
            return total / pedidos

        return valor

    @staticmethod
    def terceros(afectados):
        def valor(fila):
            pedidos = fila["journeys"]["orders_in_window"]
            cpu = fila["counters"]["cpu"][fila["namespace"]]
            total = cpu["_total"]["cpu_s"]
            propios = [(cpu.get(s) or {}).get("cpu_s") for s in afectados]
            if any(v is None for v in propios) or not pedidos:
                return None
            return (total - sum(propios)) / pedidos

        return valor

    @staticmethod
    def cpu_por_segundo(servicios):
        """CPU por segundo (núcleos) de un conjunto de servicios en una ventana sin carga; None bajo carga.

        ``servicios = None`` es el espacio de nombres entero (``_total``)."""

        def valor(fila):
            if fila.get("idle_level") is not True:
                return None
            cpu = fila["counters"]["cpu"][fila["namespace"]]
            segundos = fila["counters"].get("duration_s")
            nombres = ["_total"] if servicios is None else servicios
            valores = [(cpu.get(s) or {}).get("cpu_s") for s in nombres]
            if any(v is None for v in valores) or not segundos:
                return None
            return sum(valores) / segundos

        return valor

    @staticmethod
    def memoria_reposo():
        """``memory.current`` del espacio de nombres (bytes) en una ventana sin carga; None bajo carga o sin muestras.

        Suma, sobre los pods de la copia que corrió la ventana, la media de sus muestras de ``memory.current``
        (``lecturas.pods[ns/pod].memoria.muestras_current``, cada ``muestreo_memoria_s``), como el lado de las
        observaciones (``efecto._memoria_reposo``). Todos los pods de la copia, como el ``_total`` del CPU del
        registro. Un pod sin muestras deja la ventana sin valor: una muestra ausente no es cero.
        """

        def valor(fila):
            if fila.get("idle_level") is not True:
                return None
            pods = ((fila.get("lecturas") or {}).get("pods")) or {}
            propios = [p for clave, p in pods.items() if clave.startswith(f"{fila.get('namespace')}/")]
            if not propios:
                return None
            total = 0
            for pod in propios:
                muestras = [m[1] for m in ((pod.get("memoria") or {}).get("muestras_current") or []) if isinstance(m, (list, tuple)) and len(m) == 2 and isinstance(m[1], (int, float))]
                if not muestras:
                    return None
                total += sum(muestras) / len(muestras)
            return total

        return valor

    @staticmethod
    def terceros_por_segundo(afectados):
        def valor(fila):
            total = Registro.cpu_por_segundo(None)(fila)
            propios = Registro.cpu_por_segundo(afectados)(fila)
            return None if total is None or propios is None else total - propios

        return valor

    def servicios(self):
        nombres = set()
        for _, fila in self.usadas():
            nombres.update(k for k in fila["counters"]["cpu"][fila["namespace"]] if not k.startswith("_"))
        return sorted(nombres)

    def con_dram(self):
        return all(self.a3.window_metrics(f)["rapl_dram"] is not None for _, f in self.usadas() if f["level"] not in self.sin_carga)

    # ------------------------------------------------------------ anfitrión, réplicas y nodos

    def anfitrion(self, brazo):
        """{aspecto: [valores distintos]} del estado del anfitrión en las ventanas usadas del brazo."""
        valores = {"turbo": set(), "gobernador": set(), "epp": set()}
        for _, fila in self.usadas(brazo):
            host = fila.get("host") or {}
            valores["turbo"].update(host.get("no_turbo") or [])
            valores["gobernador"].update(host.get("governor") or [])
            valores["epp"].update(host.get("epp") or [])
        return {k: sorted(v, key=str) for k, v in valores.items()}

    def pods(self, brazo):
        """Pods ausentes y reinicios registrados por el arnés en las ventanas usadas del brazo."""
        ausentes, reinicios = set(), set()
        for _, fila in self.usadas(brazo):
            ausentes.update(map(str, fila.get("missing_pods") or []))
            reinicios.update(map(str, fila.get("restart_problems") or []))
        return sorted(ausentes), sorted(reinicios)

    # ------------------------------------------------------------ análisis pareado

    def resumen_pareado(self, filas, estimador):
        """Resumen de una métrica en un nivel con el estimador pedido."""
        difs = [f["diff"] for f in filas]
        a = [f["a"] for f in filas]
        b = [f["b"] for f in filas]
        if estimador == "diferencia":
            resumen = self.a2.paired_summary(difs, a)
            relativo, ic = resumen["relative"], resumen["relative_ci95"]
            diferencia = resumen["hl"]
        else:
            if any(x <= 0 for x in a + b):
                return None
            logs = [math.log(y / x) for x, y in zip(a, b)]
            prueba = self.estadistica.wilcoxon_signed_rank(logs)
            hl = self.estadistica.hodges_lehmann(logs)
            relativo = math.exp(hl["estimate"]) - 1
            ic = [math.exp(x) - 1 for x in hl["ci"]] if hl["ci"] else None
            diferencia = self.estadistica.hodges_lehmann(difs)["estimate"]
            resumen = {
                "n": len(logs),
                "w_plus": prueba["w_plus"],
                "p": prueba["p"],
                "hl_log": hl["estimate"],
                "hl_log_ci95": hl["ci"],
                "hl_confidence": hl["confidence"],
                "median_a": self.estadistica.resumen(a)["mediana"],
            }
        return {
            "n": len(difs),
            "antes": self.estadistica.resumen(a)["mediana"],
            "despues": self.estadistica.resumen(b)["mediana"],
            "diferencia": diferencia,
            "relativo": relativo,
            "ic95_relativo": ic,
            "p": resumen["p"],
            "detalle": resumen,
        }

    def holm(self, pvalores):
        return self.a2.holm(pvalores)

