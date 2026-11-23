"""Observaciones sintéticas para las pruebas del motor por operación (no es una prueba).

``Sintetica`` construye una observación 1.0.0 con estructura de árbol: cada transacción es un span
servidor del servicio de entrada y un árbol de llamadas (span cliente del llamador y span servidor
del llamado, hijo del cliente). Las marcas de tiempo son enteros en µs y deterministas. ``plana()``
la convierte en una observación sin referencia al padre (solo spans cliente con destino), como las
capturas guardadas.
"""

import copy
import itertools
from dataclasses import dataclass, field

if __package__ and "." in __package__:
    from ..modelo.apoyo_pruebas import observacion_minima
    from ..modelo.observacion import ObservacionLeida, Observacion, Span
    from ..modelo.tipos import desde_json
else:
    from modelo.apoyo_pruebas import observacion_minima
    from modelo.observacion import ObservacionLeida, Observacion, Span
    from modelo.tipos import desde_json

MESETA = (1_000_000, 601_000_000)
DRENAJE = (601_000_000, 611_000_000)
SILENCIO = (611_000_000, 671_000_000)
SHA = "0" * 64


@dataclass
class Llamada:
    """Una llamada de un servicio a ``v`` en ``ep`` («GET /x/1» o «pkg.Servicio/Metodo»), con sus hijas."""

    v: str
    ep: str
    hijas: list = field(default_factory=list)
    veces: int = 1
    paralelo: bool = False
    error: bool = False
    respuesta: int | None = None
    peticion: int | None = None
    huella: str | None = None
    clave: str | None = None
    duracion: int = 1000


class Sintetica:
    def __init__(self, entrada="front", ventanas=None, resolucion=None):
        self.entrada = entrada
        self.spans = []
        self.documento = observacion_minima()
        self.documento["ventanas"] = ventanas or [
            {"id": "meseta", "tramo": "meseta", "inicio_us": MESETA[0], "fin_us": MESETA[1], "trazado": True},
            {"id": "drenaje", "tramo": "drenaje", "inicio_us": DRENAJE[0], "fin_us": DRENAJE[1], "trazado": True},
            {"id": "silencio", "tramo": "silencio", "inicio_us": SILENCIO[0], "fin_us": SILENCIO[1], "trazado": True},
        ]
        self.documento["clasificacion_servicios"]["servicio_entrada"] = entrada
        self.documento["unidad_funcional"]["operacion"] = {"servicio_entrada": entrada, "metodo": "POST", "ruta_plantilla": "/orders"}
        self.documento["trazado"]["resolucion_us"] = resolucion or {}
        self._ids = itertools.count(1)
        self._reloj = MESETA[0] + 1000
        self.metricas = []

    # ------------------------------------------------------------ construcción

    def _id(self):
        return f"{next(self._ids):016x}"

    def transaccion(self, ruta="POST /orders", llamadas=(), error=False, inicio=None, traza=None, http=None, instancia=None):
        """Añade una transacción; devuelve su id de traza."""
        traza = traza or self._id()
        inicio = self._reloj if inicio is None else inicio
        metodo, camino = ruta.split(" ", 1)
        raiz = self._span(traza, None, self.entrada, "server", inicio, 0, error, metodo=metodo, ruta=camino, http=http or (500 if error else 200), instancia=instancia)
        fin = self._llamadas(traza, raiz, self.entrada, list(llamadas), inicio + 10, instancia)
        raiz["duracion_us"] = fin - inicio + 10
        self._reloj = max(self._reloj, raiz["inicio_us"] + raiz["duracion_us"]) + 1000
        return traza

    def _llamadas(self, traza, padre, u, llamadas, t, instancia):
        fin = t
        for llamada in llamadas:
            for repeticion in range(llamada.veces):
                inicio = t if llamada.paralelo else fin
                fin = max(fin, self._llamada(traza, padre, u, llamada, inicio, instancia, repeticion))
                fin += 0 if llamada.paralelo else 10
        return fin

    def _llamada(self, traza, padre, u, llamada, inicio, instancia, repeticion):
        if " " in llamada.ep:
            metodo, camino = llamada.ep.split(" ", 1)
            camino = camino.replace("{id}", str(repeticion + 1))
            rpc = None
        else:
            metodo, camino, rpc = None, None, llamada.ep
        cliente = self._span(traza, padre["span"], u, "client", inicio, llamada.duracion, llamada.error, metodo=metodo, ruta=camino, rpc=rpc, v=llamada.v, instancia=instancia)
        if llamada.respuesta is not None or llamada.peticion is not None:
            cliente["tamanos"] = {"peticion": llamada.peticion, "respuesta": llamada.respuesta, "unidad": "carga_util", "comprimido": False}
        if llamada.huella is not None:
            cliente["huella_respuesta"] = {"tipo": "hash", "valor": llamada.huella}
        if llamada.clave is not None:
            cliente["clave_lectura"] = llamada.clave
        servidor = self._span(traza, cliente["span"], llamada.v, "server", inicio + 1, llamada.duracion - 2, llamada.error, metodo=metodo, ruta=camino, rpc=rpc)
        hijas_fin = self._llamadas(traza, servidor, llamada.v, llamada.hijas, inicio + 2, None)
        fin = max(inicio + llamada.duracion, hijas_fin + 2)
        cliente["duracion_us"] = fin - inicio
        servidor["duracion_us"] = fin - inicio - 2
        return fin

    def _span(self, traza, padre, servicio, tipo, inicio, duracion, error, metodo=None, ruta=None, rpc=None, v=None, http=None, instancia=None):
        span = {
            "traza": traza,
            "span": self._id(),
            "padre": padre,
            "servicio": servicio,
            "instancia": instancia,
            "tipo": tipo,
            "nombre": f"{metodo} {ruta}" if metodo else (rpc or "op"),
            "inicio_us": inicio,
            "duracion_us": max(duracion, 0),
            "ventana": self.ventana_de(inicio),
            "estado": {"error": error, "http": http if http is not None else (None if rpc else (500 if error else 200)), "rpc": None},
        }
        if metodo is not None:
            host = v or servicio
            span["http"] = {"metodo": metodo, "url": f"http://{host}{ruta}", "ruta": ruta, "ruta_plantilla": None}
        if rpc is not None:
            servicio_rpc, _, metodo_rpc = rpc.rpartition("/")
            span["rpc"] = {"sistema": "grpc", "servicio": servicio_rpc, "metodo": metodo_rpc}
        if tipo == "client" and v is not None:
            span["destino"] = {"servicio": v, "por": "anfitrion"}
        self.spans.append(span)
        return span

    def ventana_de(self, inicio):
        for ventana in self.documento["ventanas"]:
            if ventana["inicio_us"] <= inicio < ventana["fin_us"]:
                return ventana["id"]
        return None

    def sondeo(self, u, v, ep, periodo_us, desde, hasta):
        """Llamadas periódicas de u a v en ep entre desde y hasta, cada una en su propia traza (actividad propia)."""
        t = desde
        while t < hasta:
            traza = self._id()
            metodo, camino = ep.split(" ", 1)
            raiz = self._span(traza, None, u, "internal", t, 300, False, instancia=None)
            raiz["nombre"] = "temporizador"
            cliente = self._span(traza, raiz["span"], u, "client", t + 10, 200, False, metodo=metodo, ruta=camino, v=v)
            self._span(traza, cliente["span"], v, "server", t + 11, 198, False, metodo=metodo, ruta=camino)
            t += periodo_us
        servicios = self.documento["clasificacion_servicios"]["servicios_con_actividad_propia"]
        if u not in servicios:
            servicios.append(u)

    # ------------------------------------------------------------ declaraciones y métricas

    def declarar(self, **declaraciones):
        actuales = self.documento.get("declaraciones") or {}
        actuales.update(declaraciones)
        self.documento["declaraciones"] = actuales

    def manifiestos(self, despliegues, objetos=()):
        self.documento["manifiestos"] = {"archivo": "manifiestos.json", "sha256": SHA, "objetos_autoescalado": list(objetos), "despliegues": despliegues, "nodos": []}

    def metrica(self, ventana, servicio, usage_us, limite=None, periodos=(0, 100), estrangulados=(0, 0), instrucciones=None):
        bordes = lambda a, b: {"inicio": a, "fin": b}  # noqa: E731
        cero = bordes(0, 0)
        self.metricas.append(
            {
                "ventana": ventana,
                "servicio": servicio,
                "pod": f"{servicio}-0",
                "contenedor": servicio,
                "cgroup": f"/{servicio}",
                "cpu": {"usage_usec": bordes(0, usage_us), "nr_periods": bordes(*periodos), "nr_throttled": bordes(*estrangulados), "throttled_usec": cero},
                "memoria": {
                    "current_muestras": [],
                    **{k: cero for k in ("pgfault", "pgmajfault", "workingset_refault_anon", "workingset_refault_file", "pswpin", "pswpout", "psi_some_total_us", "psi_full_total_us")},
                },
                "perf": None if instrucciones is None else {k: bordes(0, instrucciones) for k in ("instrucciones", "ciclos", "ciclos_ref", "time_enabled", "time_running")},
                "red": None,
                "limite_cpu_milinucleos": limite,
                "reiniciado": False,
            }
        )

    # ------------------------------------------------------------ salida

    def leida(self, spans=None, documento=None):
        """ObservacionLeida en memoria (sin escribir a disco), validada por el modelo."""
        if __package__ and "." in __package__:
            from ..modelo.observacion import MetricaServicio, comprobar_referencias
        else:
            from modelo.observacion import MetricaServicio, comprobar_referencias
        documento = desde_json(Observacion, documento or self.documento)
        tabla = tuple(desde_json(Span, s) for s in (self.spans if spans is None else spans))
        metricas = tuple(desde_json(MetricaServicio, m) for m in self.metricas)
        leida = ObservacionLeida(documento, tabla, metricas, (), None)
        comprobar_referencias(leida)
        return leida

    def plana(self):
        """La misma observación sin referencia al padre ni spans servidor (01 §1.2.6)."""
        documento = copy.deepcopy(self.documento)
        documento["trazado"]["estructura"] = "plana"
        spans = [{**s, "padre": None} for s in self.spans if s["tipo"] == "client"]
        return self.leida(spans, documento)
