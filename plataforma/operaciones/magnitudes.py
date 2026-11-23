"""Magnitudes de la especificación sobre una observación admitida (01 §1.2.5 y §1.4).

Cada magnitud se calcula sobre las ventanas que la especificación indica y devuelve, junto a su
valor, los requisitos que faltan cuando no es calculable: nunca un valor por defecto. Los valores
que deciden son ``Fraction``; los que solo se muestran (latencias, coeficientes de variación) son
coma flotante y se rotulan como descriptivos.
"""

from collections import Counter, defaultdict
from dataclasses import dataclass, field
from fractions import Fraction

from .aritmetica import INF, distribucion, fraccion_que_alcanza, med_sup, wilson


def presentacion(catalogo):
    """Parámetros de presentación del catálogo (no deciden): clase temporal, resolución, Wilson."""
    return {p.id: Fraction(p.valor) for p in catalogo.documento.parametros_presentacion}


@dataclass
class Valor:
    """Una magnitud: su valor, o None con los requisitos que faltan para calcularla.

    ``decisivo`` marca un valor que, aun sin todos sus requisitos, decide el término (una cota que ya
    lo falsea: un segundo consumidor observado hace ex < 1 con o sin llamadores sin trazar).
    """

    valor: object = None
    faltan: tuple = ()
    decisivo: bool = False
    nota: str | None = None

    @property
    def conocido(self):
        return self.valor is not None and (not self.faltan or self.decisivo)


@dataclass
class Operacion:
    id: str
    raiz: list  # trazas de la operación con raíz identificada, en meseta
    T: list  # transacciones completas y nominales
    por_declaracion: bool

    @property
    def N(self):
        return len(self.T)

    @property
    def inc(self):
        if not self.raiz:
            return None
        return Fraction(len(self.raiz) - len(self.T), len(self.raiz))


@dataclass
class Multiplicidad:
    """M_t y R_t de (o, u → v) sobre T_o (01 §1.4.1) y sus calificadores."""

    M: list | None  # None: activaciones no observables
    R: list
    grupos: list  # llamadas por activación (listas), en T_o
    por_traza: list  # llamadas por transacción (listas), en T_o


@dataclass
class Silencio:
    """Pares (meseta, silencio inmediato posterior) de la observación (01 §1.4.5)."""

    pares: list = field(default_factory=list)  # [(Ventana meseta, Ventana silencio)]

    @property
    def D_m(self):
        return sum(m.fin_us - m.inicio_us for m, _ in self.pares)

    @property
    def D_s(self):
        return sum(s.fin_us - s.inicio_us for _, s in self.pares)


class Medidas:
    """Magnitudes de una observación admitida, calculadas una vez y consultadas por candidato."""

    def __init__(self, documento, admision, presentacion, metricas=()):
        self.documento = documento
        self.metricas = tuple(metricas)
        self.admision = admision
        self.presentacion = presentacion
        self.ventanas = {v.id: v for v in documento.ventanas}
        self.meseta = {v.id for v in documento.ventanas if v.tramo == "meseta"}
        self.llamadas_meseta = [ll for ll in admision.llamadas if ll.ventana in self.meseta]
        self.trazas_meseta = [t for t in admision.trazas.values() if t.ventana in self.meseta]
        self.operaciones = self._operaciones()
        self._por_operacion_arista = self._agrupar_por_operacion()
        self.conteo_aristas = Counter((ll.u, ll.v) for ll in self.llamadas_meseta)
        self.huerfanas_por_arista = self._huerfanas()
        self.silencio = self._silencio()

    # ------------------------------------------------------------ operaciones y calidad (§1.2.5)

    def _operaciones(self):
        raiz = defaultdict(list)
        for traza in self.trazas_meseta:
            if traza.estado in ("funcional", "propia") and traza.operacion is not None:
                raiz[traza.operacion].append(traza)
        return {
            op: Operacion(
                id=op,
                raiz=trazas,
                T=[t for t in trazas if t.completa and t.nominal],
                por_declaracion=any(t.por_declaracion for t in trazas),
            )
            for op, trazas in sorted(raiz.items())
        }

    def _agrupar_por_operacion(self):
        """{(o, u, v): llamadas en trazas con raíz de o} y, aparte, los índices de T_o."""
        grupos = defaultdict(list)
        for op in self.operaciones.values():
            for traza in op.raiz:
                for llamada in traza.llamadas:
                    grupos[(op.id, llamada.u, llamada.v)].append(llamada)
        return grupos

    def candidatos_operacion(self):
        """(o, u, v) con al menos una llamada en las trazas de o con raíz identificada, en orden."""
        return sorted(self._por_operacion_arista)

    def inc_W(self):
        """{ventana de meseta: trazas ambiguas / trazas de la ventana}."""
        por_ventana = defaultdict(lambda: [0, 0])
        for traza in self.trazas_meseta:
            fila = por_ventana[traza.ventana]
            fila[1] += 1
            fila[0] += traza.estado == "ambigua"
        return {v: Fraction(a, n) for v, (a, n) in sorted(por_ventana.items()) if n}

    def inc_W_max(self):
        valores = self.inc_W()
        return max(valores.values()) if valores else None

    def _huerfanas(self):
        huerfanas = {t.id for t in self.trazas_meseta if t.estado == "huerfana"}
        return Counter((ll.u, ll.v) for ll in self.llamadas_meseta if ll.traza in huerfanas)

    def orf(self, u, v):
        total = self.conteo_aristas.get((u, v), 0)
        return None if total == 0 else Fraction(self.huerfanas_por_arista.get((u, v), 0), total)

    def trazas_huerfanas_con(self, u, v):
        return len({ll.traza for ll in self.llamadas_meseta if (ll.u, ll.v) == (u, v)} & {
            t.id for t in self.trazas_meseta if t.estado == "huerfana"
        })

    def peso(self, op):
        """w(o) = N_o / Σ N_o' sobre las operaciones de entrada (01 §1.4.2)."""
        entrada = [o for o in self.operaciones.values() if not o.id.startswith("propia ")]
        total = sum(o.N for o in entrada)
        operacion = self.operaciones[op]
        if operacion.id.startswith("propia ") or total == 0:
            return None
        return Fraction(operacion.N, total)

    def unidades(self, ventanas=None):
        """U: conteo externo de la ventana si existe; si no, transacciones nominales de la unidad funcional."""
        ventanas = sorted(self.meseta) if ventanas is None else ventanas
        externos = {c.ventana: c.conteo for c in self.documento.unidad_funcional.conteo_externo}
        uf = self._operacion_uf()
        total = 0
        for ventana in ventanas:
            if ventana in externos:
                total += externos[ventana]
            elif uf is not None:
                total += sum(
                    1
                    for t in self.admision.trazas.values()
                    if t.ventana == ventana and t.operacion == uf and t.nominal and t.estado == "funcional"
                )
            else:
                return None
        return total

    def unidades_por_ventana(self, ventana):
        return self.unidades([ventana])

    def _operacion_uf(self):
        operacion = self.documento.unidad_funcional.operacion
        if operacion.metodo is None and operacion.ruta_plantilla is None:
            return None
        return f"{(operacion.metodo or '?').upper()} {operacion.ruta_plantilla}"

    def frecuencia(self, op):
        """ν(o) = N_o / U (01 §1.4.2); None si U no se conoce o es cero."""
        unidades = self.unidades()
        if not unidades:
            return None
        return Fraction(self.operaciones[op].N, unidades)

    # ------------------------------------------------------------ multiplicidad (§1.4.1)

    def multiplicidad(self, op, u, v):
        operacion = self.operaciones[op]
        en_T = {t.id for t in operacion.T}
        llamadas = [ll for ll in self._por_operacion_arista.get((op, u, v), ()) if ll.traza in en_T]
        por_traza = defaultdict(list)
        for llamada in llamadas:
            por_traza[llamada.traza].append(llamada)
        R = [len(por_traza.get(t.id, ())) for t in operacion.T]
        observable = all(ll.activacion is not None for ll in llamadas)
        if operacion.T and not llamadas:
            observable = True  # M_t = 0 en toda transacción
        grupos = []
        M = [] if observable else None
        for traza in operacion.T:
            activaciones = defaultdict(list)
            for llamada in por_traza.get(traza.id, ()):
                activaciones[llamada.activacion].append(llamada)
            grupos.extend(activaciones.values())
            if M is not None:
                M.append(max((len(g) for g in activaciones.values()), default=0))
        if not observable:
            grupos = []
        return Multiplicidad(M=M, R=R, grupos=grupos, por_traza=[por_traza[t.id] for t in operacion.T if t.id in por_traza])

    def resumen_multiplicidad(self, valores, m_min, phi):
        """Estadísticos de lectura de M_t o R_t: distribución, m̃, márgenes, Wilson y frontera incierta."""
        if valores is None or not valores:
            return {}
        n = len(valores)
        exitos = sum(1 for x in valores if x >= m_min)
        intervalo = wilson(exitos, n, self.presentacion["confianza_wilson"])
        mediana = med_sup(valores)
        return {
            "N": n,
            "distribucion": distribucion(valores),
            "m_tilde": mediana,
            "margen_m": mediana - int(m_min) if Fraction(m_min).denominator == 1 else None,
            "f": fraccion_que_alcanza(valores, m_min),
            "wilson": intervalo,
            "frontera_incierta": intervalo[0] <= float(phi) <= intervalo[1],
        }

    def variante(self, grupos):
        """Lote, composición o mixta: la modal entre activaciones con r ≥ 2 (01 §1.4.1); empates por orden alfabético."""
        clases = []
        for grupo in grupos:
            if len(grupo) < 2:
                continue
            distintos = len({ll.ep for ll in grupo})
            clases.append("lote" if distintos == 1 else "composicion" if distintos == len(grupo) else "mixta")
        if not clases:
            return None
        cuenta = Counter(clases)
        maximo = max(cuenta.values())
        return sorted(c for c, n in cuenta.items() if n == maximo)[0]

    def clase_temporal(self, grupos, u):
        """Clases de las activaciones con r ≥ 2 y la predominante (≥ 9/10) o «variable» (01 §1.3.2)."""
        epsilon = self.admision.resolucion.get(u, (1, "inferida"))[0]
        clases = [clase_de_activacion(g, epsilon) for g in grupos if len(g) >= 2]
        if not clases:
            return None
        cuenta = Counter(c for c, _ in clases)
        umbral = self.presentacion["umbral_clase_temporal"]
        predominantes = [c for c, n in cuenta.items() if Fraction(n, len(clases)) >= umbral]
        return {
            "activaciones": len(clases),
            "por_clase": dict(sorted(cuenta.items())),
            "predominante": predominantes[0] if predominantes else "variable",
            "concurrencia_maxima": max(k for _, k in clases),
            "resolucion_us": epsilon,
        }

    @staticmethod
    def lecturas_identicas_intra(grupos):
        """Parejas de llamadas de una misma activación con la misma clave de lectura (nota, 01 §1.4.1)."""
        parejas = 0
        for grupo in grupos:
            claves = Counter(ll.clave for ll in grupo if ll.lectura and ll.clave is not None)
            parejas += sum(n * (n - 1) // 2 for n in claves.values())
        return parejas

    @staticmethod
    def incluye_escritura(grupos):
        """True si alguna llamada agregable no es de lectura; None si alguna no se sabe (E3)."""
        lecturas = [ll.lectura for g in grupos if len(g) >= 2 for ll in g]
        if any(x is False for x in lecturas):
            return True
        if any(x is None for x in lecturas):
            return None
        return False

    # ------------------------------------------------------------ exclusividad y cobertura (§1.4.3)

    def entrantes(self, v):
        """{x: c(x → v)} síncronas y {x: c_a(x ⇒ v)} asíncronas, sobre las ventanas de meseta."""
        sincronas = Counter(ll.u for ll in self.llamadas_meseta if ll.v == v)
        asincronas = Counter()
        for (ventana, productor, consumidor), n in self.admision.asincronas.items():
            if ventana in self.meseta and consumidor == v:
                asincronas[productor] += n
        return sincronas, asincronas

    def servidores(self, v):
        return sum(n for (ventana, servicio), n in self.admision.servidores.items() if ventana in self.meseta and servicio == v)

    def cobertura(self, v):
        """cob(v) = Σ_x c(x → v) / S(v); None sin spans servidor de v."""
        sincronas, _ = self.entrantes(v)
        servidores = self.servidores(v)
        return None if servidores == 0 else Fraction(sum(sincronas.values()), servidores)

    def cobertura_verificada(self, v, eps_cob):
        """Valor con los requisitos de la cobertura: cobertura_de_llamadores o llamadores_no_trazados."""
        cob = self.cobertura(v)
        if cob is None:
            return Valor(None, ("cobertura_de_llamadores",))
        if abs(cob - 1) > eps_cob:
            return Valor(cob, ("llamadores_no_trazados",))
        return Valor(cob)

    def consumidores(self, v):
        sincronas, asincronas = self.entrantes(v)
        return sorted(x for x in set(sincronas) | set(asincronas) if sincronas[x] + asincronas[x] > 0)

    def exclusividad(self, u, v, eps_cob):
        """ex(u, v); con otro consumidor observado el valor ya decide ex < 1 aunque falte cobertura."""
        sincronas, asincronas = self.entrantes(v)
        total = sum(sincronas.values()) + sum(asincronas.values())
        if total == 0:
            return Valor(None, ("cobertura_de_llamadores",))
        ex = Fraction(sincronas.get(u, 0), total)
        cobertura = self.cobertura_verificada(v, eps_cob)
        if cobertura.faltan:
            return Valor(ex, cobertura.faltan, decisivo=ex < 1, nota="cota superior de ex" if ex == 1 else None)
        return Valor(ex)

    def almacenes(self, v):
        """Alm(v): accesos observados de v a almacenes e intermediarios, más los declarados; None si v no emite spans y no hay declaración."""
        declarados = self.documento.clasificacion_servicios.almacenes_de.get(v)
        observados = self.admision.accesos.get(v, set())
        if v not in self.admision.emisores and declarados is None:
            return None
        return sorted(set(observados) | set(declarados or ()))

    # ------------------------------------------------------------ sondeo (§1.4.5)

    def _silencio(self):
        """Cada meseta con el primer silencio que la sigue antes de otra meseta (el drenaje no cuenta)."""
        ordenadas = sorted(self.documento.ventanas, key=lambda v: v.inicio_us)
        pares = []
        for i, actual in enumerate(ordenadas):
            if actual.tramo != "meseta":
                continue
            for siguiente in ordenadas[i + 1 :]:
                if siguiente.tramo == "meseta":
                    break
                if siguiente.tramo == "silencio":
                    pares.append((actual, siguiente))
                    break
        return Silencio(pares)

    def alcances_sondeo(self):
        """{(u, v, ep): (llamadas en meseta, llamadas en silencio)} sobre los pares meseta–silencio."""
        mesetas = {m.id for m, _ in self.silencio.pares} or self.meseta
        silencios = {s.id for _, s in self.silencio.pares}
        alcances = defaultdict(lambda: ([], []))
        for llamada in self.admision.llamadas:
            if llamada.ep is None:
                continue
            if llamada.ventana in mesetas:
                alcances[(llamada.u, llamada.v, llamada.ep)][0].append(llamada)
            elif llamada.ventana in silencios:
                alcances[(llamada.u, llamada.v, llamada.ep)][1].append(llamada)
        return dict(sorted(alcances.items()))

    # ------------------------------------------------------------ lecturas y bytes por punto de acceso

    def alcances_punto(self):
        """{(u, v, ep): llamadas en meseta}."""
        alcances = defaultdict(list)
        for llamada in self.llamadas_meseta:
            if llamada.ep is not None:
                alcances[(llamada.u, llamada.v, llamada.ep)].append(llamada)
        return dict(sorted(alcances.items()))

    def escrituras(self, v, ep, relacionados):
        """W: llamadas de cualquier servicio a v con método no de lectura al mismo recurso (01 §1.4.4)."""
        if relacionados is not None:
            objetivo = set(relacionados)
            mismo = lambda e: e in objetivo  # noqa: E731
        else:
            raiz = recurso(ep)
            mismo = lambda e: recurso(e) == raiz  # noqa: E731
        return sum(1 for ll in self.llamadas_meseta if ll.v == v and ll.lectura is False and ll.ep and mismo(ll.ep))

    # ------------------------------------------------------------ línea base (§1.4.7)

    def linea_base(self, ks):
        """k/n por llamadas (y por bytes si todos los tamaños de la meseta son admisibles) y regla ingenua."""
        filas = []
        vivos = {e: c for e, c in self.conteo_aristas.items() if c > 0}
        n = len(vivos)
        total = sum(vivos.values())
        for (u, v), c in sorted(vivos.items()):
            p = Fraction(c, total)
            filas.append(("llamadas", u, v, p, p * n, [k for k in ks if p * n >= k]))
        bytes_por = self._bytes_por_arista()
        if bytes_por is not None and sum(bytes_por.values()) > 0:
            total_b = sum(bytes_por.values())
            for (u, v), b in sorted(bytes_por.items()):
                r = Fraction(b, total_b)
                filas.append(("bytes", u, v, r, r * n, [k for k in ks if r * n >= k]))
        maximo = max(vivos.values()) if vivos else 0
        elegidas = sorted(e for e, c in vivos.items() if c == maximo)
        return filas, elegidas

    def _bytes_por_arista(self):
        totales = Counter()
        for llamada in self.llamadas_meseta:
            tamanos = llamada.tamanos
            if tamanos["motivo"] or tamanos["peticion"] is None or tamanos["respuesta"] is None:
                return None
            totales[(llamada.u, llamada.v)] += tamanos["peticion"] + tamanos["respuesta"]
        return totales


# ---------------------------------------------------------------- piezas sin estado


def clase_de_activacion(llamadas, epsilon):
    """(clase, concurrencia máxima) de una activación con r ≥ 2 llamadas (01 §1.3.2)."""
    orden = sorted(llamadas, key=lambda ll: (ll.inicio, ll.id))
    tipos = []
    fin_maximo = orden[0].fin
    for llamada in orden[1:]:
        hueco = llamada.inicio - fin_maximo
        tipos.append("secuencial" if hueco >= epsilon else "solapado" if hueco <= -epsilon else "indeciso")
        fin_maximo = max(fin_maximo, llamada.fin)
    if all(t == "secuencial" for t in tipos):
        clase = "secuencial"
    elif all(t == "solapado" for t in tipos):
        clase = "paralela"
    elif "secuencial" in tipos and "solapado" in tipos:
        clase = "mixta"
    else:
        clase = "indeterminada"
    return clase, _concurrencia(orden)


def _concurrencia(orden):
    eventos = sorted([(ll.inicio, 1) for ll in orden] + [(ll.fin, -1) for ll in orden], key=lambda e: (e[0], e[1]))
    abiertas = maximo = 0
    for _, delta in eventos:
        abiertas += delta
        maximo = max(maximo, abiertas)
    return maximo


def simular_cache(lecturas, tau_us):
    """Caché ideal por instancia, llenado en fallo y caducidad fija desde el llenado (01 §1.4.4).

    lecturas: Llamadas con clave, huella e instancia (``span.instancia``). tau_us: racional exacto.
    Devuelve h, h_inter, δ (None sin aciertos), aciertos intra y claves distintas.
    """
    por_instancia = defaultdict(list)
    for lectura in lecturas:
        por_instancia[lectura.span.instancia].append(lectura)
    aciertos = inter = distintos = 0
    for instancia in sorted(por_instancia, key=lambda x: (x is None, x)):
        entradas = {}
        for lectura in sorted(por_instancia[instancia], key=lambda ll: (ll.inicio, ll.id)):
            entrada = entradas.get(lectura.clave)
            if entrada is not None and lectura.inicio < entrada[0]:
                aciertos += 1
                inter += entrada[1].traza != lectura.traza
                distintos += entrada[1].huella != lectura.huella
            else:
                entradas[lectura.clave] = (lectura.fin + tau_us, lectura)
    n = len(lecturas)
    return {
        "lecturas": n,
        "claves_distintas": len({ll.clave for ll in lecturas}),
        "aciertos": aciertos,
        "aciertos_intra": aciertos - inter,
        "h": Fraction(aciertos, n) if n else None,
        "h_inter": Fraction(inter, n) if n else None,
        "delta": Fraction(distintos, aciertos) if aciertos else None,
    }


def recurso(ep):
    """Primer segmento estático de la plantilla (HTTP) o el servicio gRPC: identifica el recurso de W."""
    if ep is None:
        return None
    if " " in ep:
        ruta = ep.split(" ", 1)[1]
        for segmento in ruta.split("/"):
            if segmento and not segmento.startswith("{"):
                return segmento
        return ruta
    return ep.rsplit("/", 1)[0]


def cociente_sondeo(n_m, n_s, D_m, D_s):
    """q̂ = (n_s / D_s) / (n_m / D_m), o +∞ con la meseta vacía y llamadas en el silencio (01 §1.4.5)."""
    if n_m == 0:
        return INF if n_s > 0 else None
    return Fraction(n_s * D_m, D_s * n_m)


def sin_cambio(llamadas):
    """φ_nc: entre pares consecutivos con la misma clave, fracción con la misma huella; None sin pares."""
    por_clave = defaultdict(list)
    for llamada in sorted(llamadas, key=lambda ll: (ll.inicio, ll.id)):
        if llamada.clave is None or llamada.huella is None:
            return None
        por_clave[llamada.clave].append(llamada)
    pares = iguales = 0
    for serie in por_clave.values():
        for a, b in zip(serie, serie[1:]):
            pares += 1
            iguales += a.huella == b.huella
    return Fraction(iguales, pares) if pares else None


def regularidad(llamadas):
    """Coeficiente de variación de los intervalos entre llamadas (descriptivo, coma flotante)."""
    inicios = sorted(ll.inicio for ll in llamadas)
    huecos = [b - a for a, b in zip(inicios, inicios[1:])]
    if len(huecos) < 2:
        return None
    media = sum(huecos) / len(huecos)
    if media == 0:
        return None
    varianza = sum((h - media) ** 2 for h in huecos) / (len(huecos) - 1)
    return round(varianza**0.5 / media, 4)
