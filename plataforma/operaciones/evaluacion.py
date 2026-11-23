"""Evaluación de las reglas R1–R5 sobre sus candidatos (01 §1.5, 02 §2.1–§2.8).

Por candidato: se evalúan los requisitos con término (``N_o ≥ N_min``, calidad, ``orf``, duración
del silencio, lecturas, muestra), se valoran las magnitudes del predicado (un requisito que falla
deja desconocidas las magnitudes que gobierna), se interpreta el predicado con lógica de Kleene y,
si es verdadero, se evalúan las guardas. Estados:

1. predicado falso → ``no_emitida``, con el término que falla y su margen;
2. predicado desconocido → ``abstenida``, con los requisitos de los términos desconocidos;
3. predicado verdadero → guarda activa → ``bloqueada``; evidencia de una guarda ausente →
   ``abstenida``; si no, ``emitida``.

Lecturas que la especificación fija con las enmiendas E7, E8 y E10 (02 §2.11):

- R1, ``existe_operacion`` (E7): una operación con pocas trazas da un término desconocido, y la
  existencia sobre {falso, desconocido} es desconocida (se abstiene, no afirma ``no_emitida``);
- G5 ``no_tolera`` (enmienda E8): sin tolerancia no hay τ ni ``h_inter``; la guarda decide antes que
  el predicado, el resultado es ``bloqueada`` y el predicado se informa como no evaluado
  (``estadisticos.predicado``); en toda otra ``bloqueada`` el predicado se informa como satisfecho;
- aristas con llamadas pero sin ningún candidato por operación (E10; solo en trazas huérfanas o ambiguas,
  u observación plana sin firma): se informa un candidato R1 y R2 sin operación, ``abstenida`` con
  el motivo, para que la ausencia no sea silenciosa (P9).
"""

import json
from collections import defaultdict
from dataclasses import dataclass, field
from fractions import Fraction
from pathlib import Path

if __package__ and "." in __package__:
    from ..modelo import archivos
    from ..modelo.observacion import NoTolera, ProyeccionMedida, ProyeccionMuestra, SinPoliticasOperacionales, ToleranciaDeclarada, no_registrado
else:
    from modelo import archivos
    from modelo.observacion import NoTolera, ProyeccionMedida, ProyeccionMuestra, SinPoliticasOperacionales, ToleranciaDeclarada, no_registrado

from .aritmetica import INF, exacto, med_sup
from .magnitudes import Valor, cociente_sondeo, regularidad, simular_cache, sin_cambio
from .predicados import Interprete, TerminoEvaluado, o, termino_para_informe

NO_APLICA = Valor(nota="no_aplica")
NIVEL_EVIDENCIA = {"efecto_propio_medido": 0, "verificacion_estructural": 1, "ninguna": 2}
SIN_TAU = "tolerancia_no_tolera_sin_tau"


@dataclass
class Candidato:
    """Un resultado en construcción, con lo que la prioridad y la presentación necesitan además del informe."""

    id: str
    regla: str
    alcance: dict
    estado: str
    terminos: list
    estadisticos: dict
    calificadores: dict
    requisitos_faltantes: list
    guarda: dict | None
    postcondicion: dict | None
    ficha: dict
    margen_relativo: object = None
    llamadas_alcance: int = 0
    predicado: bool | None = None
    guardas_evaluadas: list = field(default_factory=list)

    def para_informe(self):
        return {
            "id": self.id,
            "regla": self.regla,
            "alcance": self.alcance,
            "estado": self.estado,
            "terminos": [termino_para_informe(t) for t in self.terminos],
            "estadisticos": self.estadisticos,
            "calificadores": self.calificadores,
            "requisitos_faltantes": self.requisitos_faltantes,
            "guarda": self.guarda,
            "postcondicion": None if self.postcondicion is None else {k: v for k, v in self.postcondicion.items() if v is not None},
            "ficha": self.ficha,
        }


def alcance(operacion=None, u=None, v=None, punto_de_acceso=None, direccion=None):
    return {"operacion": operacion, "u": u, "v": v, "punto_de_acceso": punto_de_acceso, "direccion": direccion}


class Evaluador:
    def __init__(self, catalogo, parametros, medidas, documento, admision, base=None):
        self.catalogo = catalogo
        self.p = parametros
        self.m = medidas
        self.documento = documento
        self.admision = admision
        self.base = Path(base) if base is not None else None
        self.declaraciones = documento.declaraciones
        self.guardas = Guardas(self)

    # ------------------------------------------------------------ comunes

    def ficha(self, regla):
        return {
            "transformacion": regla.transformacion.descripcion,
            "compromisos": list(regla.compromisos),
            "alcance_metrologico": regla.alcance_metrologico,
            "evidencia": regla.evidencia.resumen,
        }

    def requisitos_con_termino(self, regla, valorar, operacion=None, solo=None):
        """[(id, TerminoEvaluado, cumple)] de los requisitos de la regla que llevan términos."""
        interprete = Interprete(self.p, valorar)
        evaluados = []
        for requisito in regla.requisitos:
            if not requisito.terminos or (solo is not None and requisito.id not in solo):
                continue
            for nodo in requisito.terminos:
                termino = interprete.termino(nodo, operacion)
                valor = valorar(nodo.magnitud, {}, operacion)
                if valor is NO_APLICA:
                    continue
                evaluados.append((requisito.id, termino))
        return evaluados

    @staticmethod
    def fallidos(evaluados):
        """Requisitos cuyo término no se cumple (o no se puede calcular), con su detalle."""
        salida = []
        for id_, termino in evaluados:
            if termino.verdad is True:
                continue
            prefijo = f"[{termino.operacion}] " if termino.operacion else ""
            if termino.valor is None:
                detalle = f"{id_} ({prefijo}{termino.magnitud} no calculable)"
            else:
                signo = {">=": "<", "<=": ">", "=": "≠"}[termino.comparador]
                detalle = f"{id_} ({prefijo}{termino.magnitud} = {exacto(termino.valor)} {signo} {exacto(termino.umbral)})"
            if detalle not in salida:
                salida.append(detalle)
        return salida

    @staticmethod
    def requisitos_informe(evaluados):
        return [
            {
                "id": id_,
                "nombre": t.nombre,
                "valor": exacto(t.valor),
                "umbral": exacto(t.umbral),
                "margen": exacto(t.margen),
                "cumple": t.verdad,
            }
            for id_, t in evaluados
        ]

    def _decide_no_tolera(self, regla, alcance_):
        """La regla tiene G5 y su alcance declara «no_tolera» (enmienda E8)."""
        if "G5" not in regla.guardas or not alcance_.get("v") or not alcance_.get("punto_de_acceso"):
            return False
        return isinstance(self._tolerancia(alcance_["v"], alcance_["punto_de_acceso"]), NoTolera)

    def cerrar(self, regla, id_, alcance_, evaluacion, requisitos, estadisticos, calificadores, postcondicion, servicios_guarda, extra_faltan=()):
        """Estado del candidato a partir del predicado y de las guardas (01 §1.5)."""
        estadisticos = dict(estadisticos)
        estadisticos["requisitos"] = self.requisitos_informe(requisitos)
        faltan = list(extra_faltan)
        guarda = None
        guardas_evaluadas = []
        if self._decide_no_tolera(regla, alcance_):
            # Enmienda E8: G5 «no_tolera» impide emitir sin evaluar el predicado (sin τ no hay h_inter).
            resultado = self.guardas.g5(regla, alcance_, servicios_guarda)
            self.guardas.vistas["G5"].append(resultado)
            guardas_evaluadas = [("G5", resultado)]
            estado = "bloqueada"
            guarda = {"id": "G5", "origen": resultado["origen"], "evidencia": resultado["evidencia"]}
            estadisticos["predicado"] = "no_evaluado"
        elif evaluacion.verdad is False:
            estado = "no_emitida"
        elif evaluacion.verdad is None:
            estado = "abstenida"
            faltan = _union(faltan, _detallar(evaluacion.faltan, requisitos))
        else:
            estado, guarda, faltan_guarda, guardas_evaluadas = self.guardas.decidir(regla, alcance_, servicios_guarda)
            faltan = _union(faltan, faltan_guarda)
            if estado == "abstenida" and not faltan:
                faltan = ["guarda_sin_evidencia"]
            if estado == "bloqueada":
                estadisticos["predicado"] = "satisfecho"
        return Candidato(
            id=id_,
            regla=regla.id,
            alcance=alcance_,
            estado=estado,
            terminos=evaluacion.terminos,
            estadisticos=estadisticos,
            calificadores=calificadores,
            requisitos_faltantes=faltan if estado == "abstenida" else [],
            guarda=guarda,
            postcondicion=postcondicion if estado in ("emitida", "bloqueada") else None,
            ficha=self.ficha(regla),
            predicado=evaluacion.verdad,
            guardas_evaluadas=guardas_evaluadas,
        )

    # ------------------------------------------------------------ R2 (02 §2.2)

    def r2(self):
        regla = self.catalogo.regla("R2")
        salida = []
        con_operacion = set()
        for op, u, v in self.m.candidatos_operacion():
            con_operacion.add((u, v))
            salida.append(self._r2(regla, op, u, v))
        for u, v in self._aristas_sin_operacion(con_operacion):
            salida.append(self._sin_operacion(regla, u, v))
        return salida

    def _valorar_operacion(self, op, u, v, multiplicidad=None):
        """Valoración de N_o, inc_o, inc_W, orf, f_rep y f_tx para (o, u → v)."""
        operacion = self.m.operaciones[op]

        def valorar(magnitud, argumentos, operacion_=None):
            if magnitud == "N_o":
                return Valor(Fraction(operacion.N))
            if magnitud == "inc_o":
                return Valor(operacion.inc, () if operacion.inc is not None else ("calidad_de_trazas",))
            if magnitud == "inc_W":
                inc = self.m.inc_W_max()
                return Valor(inc, () if inc is not None else ("calidad_de_trazas",))
            if magnitud == "orf":
                orf = self.m.orf(u, v)
                return Valor(orf if orf is not None else Fraction(0))
            if magnitud in ("f_rep", "f_tx"):
                return self._fraccion(magnitud, argumentos["m"], multiplicidad, operacion)
            return Valor(None, (f"magnitud_no_calculada:{magnitud}",))

        return valorar

    def _fraccion(self, magnitud, m, multiplicidad, operacion):
        valores = multiplicidad.M if magnitud == "f_rep" else multiplicidad.R
        if magnitud == "f_rep" and valores is None:
            return Valor(None, ("referencia_al_padre",))
        if not operacion.T:
            return Valor(None, ("pocas_trazas",))
        return Valor(Fraction(sum(1 for x in valores if x >= m), len(valores)))

    def _gobernada(self, valor, fallidos):
        """La magnitud de un predicado queda desconocida si falla un requisito que la gobierna."""
        if fallidos:
            return Valor(valor.valor, tuple(_union([f.split(" ")[0] for f in fallidos], valor.faltan)))
        return valor

    def _r2(self, regla, op, u, v):
        multiplicidad = self.m.multiplicidad(op, u, v)
        base = self._valorar_operacion(op, u, v, multiplicidad)
        requisitos = self.requisitos_con_termino(regla, base)
        fallidos = self.fallidos(requisitos)

        def valorar(magnitud, argumentos, operacion=None):
            valor = base(magnitud, argumentos, operacion)
            return self._gobernada(valor, fallidos) if magnitud == "f_rep" else valor

        evaluacion = Interprete(self.p, valorar, alcance(op, u, v)).evaluar(regla.predicado)
        resumen = self.m.resumen_multiplicidad(multiplicidad.M, self.p["m_min"], self.p["phi_rep"])
        operacion = self.m.operaciones[op]
        estadisticos = {
            "N_o": operacion.N,
            "m_tilde": resumen.get("m_tilde"),
            "margen_m": resumen.get("margen_m"),
            "distribucion_M_t": resumen.get("distribucion"),
            "distribucion_R_t": self.m.resumen_multiplicidad(multiplicidad.R, self.p["m_min"], self.p["phi_rep"]).get("distribucion"),
            "wilson_f_rep": resumen.get("wilson"),
            "frontera_incierta": resumen.get("frontera_incierta"),
            "orf": exacto(self.m.orf(u, v)),
        }
        calificadores = {
            "variante": self.m.variante(multiplicidad.grupos),
            "clase_temporal": self.m.clase_temporal(multiplicidad.grupos, u),
            "lecturas_identicas_intra": self.m.lecturas_identicas_intra(multiplicidad.grupos),
            "huerfanas": self.m.trazas_huerfanas_con(u, v),
            "incluye_escritura": self.m.incluye_escritura(multiplicidad.grupos),
            "por_declaracion": operacion.por_declaracion,
        }
        postcondicion = {"magnitud": f"M_t({u}->{v})", "comparador": "<=", "valor": "1", "en_toda_transaccion": True}
        candidato = self.cerrar(regla, f"R2|{op}|{u}->{v}", alcance(op, u, v), evaluacion, requisitos, estadisticos, calificadores, postcondicion, ())
        if resumen.get("m_tilde") is not None:
            candidato.margen_relativo = Fraction(resumen["m_tilde"]) / self.p["m_min"]
        candidato.llamadas_alcance = sum(len(g) for g in multiplicidad.por_traza)
        return candidato

    def _aristas_sin_operacion(self, con_operacion):
        return sorted(e for e in self.m.conteo_aristas if e not in con_operacion)

    def _motivo_sin_operacion(self, u, v):
        orf = self.m.orf(u, v)
        if orf is not None and orf > self.p["eps_cal"]:
            return f"propagacion_rota (orf = {exacto(orf)} > {exacto(self.p['eps_cal'])})"
        if self.admision.sin_operacion_observable:
            return "referencia_al_padre (observación plana sin operacion_por_firma)"
        return "calidad_de_trazas (llamadas solo en trazas sin operación)"

    def _sin_operacion(self, regla, u, v):
        """Candidato sin operación para una arista que no tiene ninguno por operación (P9)."""
        motivo = self._motivo_sin_operacion(u, v)
        evaluacion = Interprete(self.p, lambda *a: Valor(None, (motivo.split(" ")[0],))).evaluar(regla.predicado)
        id_ = f"R2|-|{u}->{v}" if regla.id == "R2" else f"R1|{u}->{v}"
        alcance_ = alcance(None, u, v)
        estadisticos = {"llamadas": self.m.conteo_aristas.get((u, v), 0), "orf": exacto(self.m.orf(u, v))}
        return Candidato(
            id=id_,
            regla=regla.id,
            alcance=alcance_,
            estado="abstenida",
            terminos=evaluacion.terminos,
            estadisticos=estadisticos,
            calificadores={"huerfanas": self.m.trazas_huerfanas_con(u, v)},
            requisitos_faltantes=[motivo],
            guarda=None,
            postcondicion=None,
            ficha=self.ficha(regla),
            predicado=None,
        )

    # ------------------------------------------------------------ R1 (02 §2.1)

    def r1(self):
        regla = self.catalogo.regla("R1")
        por_arista = defaultdict(list)
        for op, u, v in self.m.candidatos_operacion():
            por_arista[(u, v)].append(op)
        salida = [self._r1(regla, u, v, ops) for (u, v), ops in sorted(por_arista.items())]
        for u, v in self._aristas_sin_operacion(set(por_arista)):
            salida.append(self._sin_operacion(regla, u, v))
        return salida

    def _r1(self, regla, u, v, ops):
        multiplicidades = {op: self.m.multiplicidad(op, u, v) for op in ops}
        requisitos_por_op = {}
        for op in ops:
            base = self._valorar_operacion(op, u, v, multiplicidades[op])
            requisitos_por_op[op] = self.requisitos_con_termino(regla, base, op)
        sin_estado = self._sin_estado(v)
        almacenes = self.m.almacenes(v)

        def valorar(magnitud, argumentos, operacion=None):
            if magnitud == "f_tx":
                base = self._valorar_operacion(operacion, u, v, multiplicidades[operacion])
                valor = base(magnitud, argumentos, operacion)
                return self._gobernada(valor, self.fallidos(requisitos_por_op[operacion]))
            if magnitud == "ex":
                return self.m.exclusividad(u, v, self.p["eps_cob"])
            if magnitud == "sin_estado":
                return sin_estado
            if magnitud == "n_almacenes":
                if almacenes is None:
                    return Valor(None, ("cobertura_de_llamadores",))
                return Valor(Fraction(len(almacenes)), decisivo=bool(almacenes))
            return Valor(None, (f"magnitud_no_calculada:{magnitud}",))

        evaluacion = Interprete(self.p, valorar, alcance(None, u, v), ops).evaluar(regla.predicado)
        requisitos = [(id_, t) for op in ops for id_, t in requisitos_por_op[op]]
        variante = None
        if evaluacion.verdad is not False:
            variante = "fusion" if "fusion" in evaluacion.variantes else ("biblioteca" if "biblioteca" in evaluacion.variantes else None)
        consumidores = self.m.consumidores(v)
        ex = self.m.exclusividad(u, v, self.p["eps_cob"])
        grupos = [g for op in evaluacion.testigos for g in multiplicidades[op].por_traza]
        estadisticos = {
            "operaciones": ops,
            "operaciones_con_repeticion": evaluacion.testigos,
            "m_tilde_T": {op: med_sup(multiplicidades[op].R) for op in ops},
            "cob_v": exacto(self.m.cobertura(v)),
            "orf": exacto(self.m.orf(u, v)),
            "almacenes_v": almacenes,
        }
        calificadores = {
            "variante": variante,
            "exclusividad": {"ex": exacto(ex.valor), "consumidores": consumidores, "cota_superior": bool(ex.faltan)},
            "clase_temporal": self.m.clase_temporal(grupos, u),
            "consumidores_biblioteca": len(consumidores) if variante == "biblioteca" else None,
            "por_declaracion": any(self.m.operaciones[op].por_declaracion for op in ops),
        }
        postcondicion = {"magnitud": f"c({u}->{v})", "comparador": "=", "valor": "0", "en_toda_transaccion": None}
        candidato = self.cerrar(regla, f"R1|{u}->{v}", alcance(None, u, v), evaluacion, requisitos, estadisticos, calificadores, postcondicion, (u, v))
        medianas = [med_sup(multiplicidades[op].R) for op in evaluacion.testigos]
        if medianas:
            candidato.margen_relativo = Fraction(max(medianas)) / self.p["m_min"]
        candidato.llamadas_alcance = self.m.conteo_aristas.get((u, v), 0)
        return candidato

    def _sin_estado(self, v):
        for entrada in (self.declaraciones.sin_estado if self.declaraciones else None) or []:
            if entrada.servicio == v:
                return Valor(Fraction(int(entrada.declarado)))
        return Valor(None, ("declaracion_sin_estado",))

    # ------------------------------------------------------------ R3 (02 §2.3)

    def r3(self):
        regla = self.catalogo.regla("R3")
        silencio = self.m.silencio
        salida = []
        satisfechos = set()
        for (u, v, ep), (meseta, silencios) in self.m.alcances_sondeo().items():
            candidato = self._r3(regla, u, v, ep, meseta, silencios, silencio)
            if candidato.predicado:
                satisfechos.add((u, v, ep))
            salida.append(candidato)
        return salida, satisfechos

    def _r3(self, regla, u, v, ep, meseta, silencios, silencio):
        hay_silencio = bool(silencio.pares)
        D_m, D_s = silencio.D_m, silencio.D_s
        n_m, n_s = len(meseta), len(silencios)

        def base(magnitud, argumentos, operacion=None):
            if magnitud == "D_s":
                return Valor(Fraction(D_s, 10**6)) if hay_silencio else Valor(None, ("sin_silencio",))
            return Valor(None, (f"magnitud_no_calculada:{magnitud}",))

        requisitos = self.requisitos_con_termino(regla, base)
        fallidos = self.fallidos(requisitos) if hay_silencio else ["sin_silencio"]

        def valorar(magnitud, argumentos, operacion=None):
            if magnitud == "n_s":
                return self._gobernada(Valor(Fraction(n_s)), fallidos)
            if magnitud == "q_hat":
                q = cociente_sondeo(n_m, n_s, D_m, D_s) if hay_silencio else None
                return self._gobernada(Valor(q), fallidos) if q is not None else Valor(None, tuple(fallidos) or ("sin_llamadas",))
            return base(magnitud, argumentos, operacion)

        evaluacion = Interprete(self.p, valorar, alcance(None, u, v, ep)).evaluar(regla.predicado)
        lambda_s = None if not hay_silencio or D_s == 0 else round(n_s * 10**6 / D_s, 4)
        estadisticos = {"n_m": n_m, "n_s": n_s, "D_m_s": exacto(Fraction(D_m, 10**6)), "D_s_s": exacto(Fraction(D_s, 10**6)) if hay_silencio else None}
        calificadores = {
            "tasa_silencio": lambda_s,
            "sin_cambio": {"silencio": exacto(sin_cambio(silencios)), "meseta": exacto(sin_cambio(meseta))},
            "regularidad": regularidad(silencios),
        }
        postcondicion = {"magnitud": f"n_s({u}->{v}, {ep})", "comparador": "=", "valor": "0", "en_toda_transaccion": None}
        candidato = self.cerrar(regla, f"R3|{u}->{v}|{ep}", alcance(None, u, v, ep), evaluacion, requisitos, estadisticos, calificadores, postcondicion, (u, v))
        q = cociente_sondeo(n_m, n_s, D_m, D_s) if hay_silencio else None
        if q is not None:
            candidato.margen_relativo = q if q == INF else q / self.p["q_min"]
        candidato.llamadas_alcance = n_m
        return candidato

    # ------------------------------------------------------------ R4 (02 §2.4)

    def r4(self):
        regla = self.catalogo.regla("R4")
        salida = []
        for (u, v, ep), llamadas in self.m.alcances_punto().items():
            for direccion in ("respuesta", "peticion"):
                candidato = self._r4(regla, u, v, ep, direccion, llamadas)
                if candidato is not None:
                    salida.append(candidato)
        return salida

    def _r4(self, regla, u, v, ep, direccion, llamadas):
        valores = [ll.tamanos[direccion] for ll in llamadas]
        faltan_tam = sum(1 for x in valores if x is None)
        beta = None if faltan_tam else med_sup(valores)
        if beta == 0:
            return None  # sin carga útil: no es candidato (01 §1.4.6)
        proyeccion = self._proyeccion(u, v, ep, direccion)
        muestra = None
        if isinstance(proyeccion, ProyeccionMuestra):
            muestra = self._muestra(proyeccion, ep)

        def base(magnitud, argumentos, operacion=None):
            if magnitud == "S":
                if not isinstance(proyeccion, ProyeccionMuestra):
                    return NO_APLICA
                return Valor(Fraction(muestra["S"])) if muestra else Valor(None, ("muestra_de_cuerpos",))
            return Valor(None, (f"magnitud_no_calculada:{magnitud}",))

        requisitos = self.requisitos_con_termino(regla, base)
        fallidos = self.fallidos(requisitos)
        tamanos_falta = (f"tamanos_incompletos ({faltan_tam} de {len(valores)})",) if faltan_tam else ()

        def valorar(magnitud, argumentos, operacion=None):
            if magnitud == "beta":
                return Valor(None, tamanos_falta) if faltan_tam else Valor(Fraction(beta))
            if magnitud == "u_frac":
                return self._gobernada(self._u_frac(proyeccion, muestra, beta, tamanos_falta), fallidos)
            return base(magnitud, argumentos, operacion)

        evaluacion = Interprete(self.p, valorar, alcance(None, u, v, ep, direccion)).evaluar(regla.predicado)
        contraria = "peticion" if direccion == "respuesta" else "respuesta"
        otros = [ll.tamanos[contraria] for ll in llamadas]
        estadisticos = {
            "llamadas": len(llamadas),
            "beta": beta,
            "min": min(valores) if not faltan_tam else None,
            "max": max(valores) if not faltan_tam else None,
            "tamanos_faltantes": faltan_tam,
        }
        calificadores = {
            "bytes_por_operacion": self._bytes_por_operacion(u, v),
            "direccion_contraria": med_sup(otros) if all(x is not None for x in otros) else None,
        }
        u_frac = self._u_frac(proyeccion, muestra, beta, tamanos_falta).valor
        postcondicion = None
        if beta is not None and u_frac is not None:
            cota = Fraction(beta) * (1 - u_frac) + self.p["delta_post"] * beta
            postcondicion = {"magnitud": f"beta({u}->{v}, {ep}, {direccion})", "comparador": "<=", "valor": exacto(cota), "en_toda_transaccion": None}
        candidato = self.cerrar(regla, f"R4|{u}->{v}|{ep}|{direccion}", alcance(None, u, v, ep, direccion), evaluacion, requisitos, estadisticos, calificadores, postcondicion, ())
        if u_frac is not None:
            candidato.margen_relativo = u_frac / self.p["u_min"]
        candidato.llamadas_alcance = len(llamadas)
        return candidato

    def _proyeccion(self, u, v, ep, direccion):
        for entrada in (self.declaraciones.proyecciones if self.declaraciones else None) or []:
            if (entrada.consumidor, entrada.proveedor, entrada.punto_de_acceso, entrada.direccion) == (u, v, ep, direccion):
                return entrada
        return None

    def _muestra(self, proyeccion, ep):
        """S y u_frac = med⁺{1 − b_proy/b} desde la muestra JSON Lines declarada (01 §1.4.6).

        Cada fila es un cuerpo o lleva sus tamaños ya medidos: ``{bytes, bytes_proyectado}`` (con
        ``punto_de_acceso`` si la muestra mezcla varios; se toman las filas del alcance). Para un cuerpo
        (un objeto, o el texto JSON en ``cuerpo``), el tamaño es el de su codificación JSON compacta y el
        proyectado el del objeto reducido a los campos declarados con la misma codificación.
        """
        if self.base is None:
            return None
        try:
            filas = [valor for _, valor in archivos.leer_jsonl(self.base / proyeccion.muestra, proyeccion.sha256)]
        except (OSError, ValueError):
            return None
        fracciones = []
        for fila in filas:
            if not isinstance(fila, dict):
                return None
            if fila.get("punto_de_acceso", ep) != ep:
                continue
            tamanos = _tamanos_de_cuerpo(fila, proyeccion.campos)
            if tamanos is None:
                return None
            total, reducido = tamanos
            fracciones.append(1 - Fraction(reducido, total))
        return {"S": len(fracciones), "u_frac": med_sup(fracciones)}

    def _u_frac(self, proyeccion, muestra, beta, tamanos_falta):
        if proyeccion is None:
            return Valor(None, ("proyeccion_no_declarada",))
        if isinstance(proyeccion, ProyeccionMedida):
            if beta is None:
                return Valor(None, tamanos_falta or ("tamanos_incompletos",))
            return Valor(1 - Fraction(proyeccion.bytes_usados, beta))
        if muestra is None or muestra["u_frac"] is None:
            return Valor(None, ("muestra_de_cuerpos",))
        return Valor(muestra["u_frac"])

    def _bytes_por_operacion(self, u, v):
        """B(o, u → v): mediana superior de los bytes por transacción en ambas direcciones (01 §1.4.6)."""
        salida = {}
        for op in self.m.operaciones:
            if (op, u, v) not in self.m._por_operacion_arista:
                continue
            multiplicidad = self.m.multiplicidad(op, u, v)
            por_traza = []
            for llamadas in multiplicidad.por_traza:
                if any(ll.tamanos["peticion"] is None or ll.tamanos["respuesta"] is None for ll in llamadas):
                    por_traza = None
                    break
                por_traza.append(sum(ll.tamanos["peticion"] + ll.tamanos["respuesta"] for ll in llamadas))
            salida[op] = med_sup(por_traza) if por_traza else None
        return salida

    # ------------------------------------------------------------ R5 (02 §2.5)

    def r5(self, satisfechos_r3):
        regla = self.catalogo.regla("R5")
        salida = []
        for (u, v, ep), llamadas in self.m.alcances_punto().items():
            lecturas = [ll for ll in llamadas if ll.lectura]
            if not lecturas:
                continue
            candidato = self._r5(regla, u, v, ep, lecturas)
            if (u, v, ep) in satisfechos_r3:
                candidato = self._excluida_por_r3(candidato)
            salida.append(candidato)
        return salida

    def _tolerancia(self, v, ep):
        for entrada in (self.declaraciones.tolerancia_obsolescencia if self.declaraciones else None) or []:
            if entrada.proveedor == v and entrada.punto_de_acceso == ep:
                return entrada
        return None

    def _replicas(self, servicio):
        """Réplicas conocidas del servicio desde los manifiestos (máximo observado), o None."""
        manifiestos = self.documento.manifiestos
        if manifiestos is None:
            return None
        maximos = []
        for despliegue in manifiestos.despliegues:
            if despliegue.servicio != servicio:
                continue
            if despliegue.replicas_por_ventana:
                maximos.append(max(maximo for _, maximo in despliegue.replicas_por_ventana.values()))
            elif despliegue.replicas_declaradas is not None:
                maximos.append(despliegue.replicas_declaradas)
        return max(maximos) if maximos else None

    def _r5(self, regla, u, v, ep, lecturas):
        n = len(lecturas)
        declaracion = self._tolerancia(v, ep)
        faltan_h = []
        if any(ll.clave is None for ll in lecturas):
            faltan_h.append(f"clave_de_lectura ({sum(1 for ll in lecturas if ll.clave is None)} de {n})")
        if any(ll.span.instancia is None for ll in lecturas) and self._replicas(u) != 1:
            faltan_h.append("instancia_del_consumidor")
        tau = None
        if isinstance(declaracion, ToleranciaDeclarada):
            tau = Fraction(str(declaracion.tolerancia_s)) * 10**6
        elif isinstance(declaracion, NoTolera):
            faltan_h.append(SIN_TAU)
        else:
            faltan_h.append("tolerancia_no_declarada")
        simulacion = simular_cache(lecturas, tau) if tau is not None and not any(ll.clave is None for ll in lecturas) else None
        faltan_d = list(faltan_h)
        sin_huella = sum(1 for ll in lecturas if ll.huella is None)
        if sin_huella:
            faltan_d.append(f"huella_de_respuesta ({sin_huella} de {n})")

        def base(magnitud, argumentos, operacion=None):
            if magnitud == "n_lecturas":
                return Valor(Fraction(n))
            return Valor(None, (f"magnitud_no_calculada:{magnitud}",))

        requisitos = self.requisitos_con_termino(regla, base)
        fallidos = self.fallidos(requisitos)
        escrituras = self.m.escrituras(v, ep, self._relacionados(v, ep))
        cobertura = self.m.cobertura_verificada(v, self.p["eps_cob"])

        def valorar(magnitud, argumentos, operacion=None):
            if magnitud == "h_inter":
                if faltan_h or simulacion is None:
                    return Valor(None, tuple(faltan_h) or ("clave_de_lectura",), nota="sin τ: G5 declara no_tolera" if SIN_TAU in faltan_h else None)
                return self._gobernada(Valor(simulacion["h_inter"]), fallidos)
            if magnitud == "delta":
                if faltan_d or simulacion is None:
                    return Valor(None, tuple(faltan_d) or ("clave_de_lectura",))
                if simulacion["delta"] is None:
                    return Valor(None, ("sin_aciertos",))
                return self._gobernada(Valor(simulacion["delta"]), fallidos)
            if magnitud == "W":
                if cobertura.faltan:
                    return Valor(Fraction(escrituras), cobertura.faltan, decisivo=escrituras > 0)
                return Valor(Fraction(escrituras))
            return base(magnitud, argumentos, operacion)

        evaluacion = Interprete(self.p, valorar, alcance(None, u, v, ep)).evaluar(regla.predicado)
        tipos = sorted({ll.huella[0] for ll in lecturas if ll.huella is not None})
        estadisticos = {
            "lecturas": n,
            "tau_s": None if tau is None else exacto(tau / 10**6),
            "W": escrituras,
            "cob_v": exacto(cobertura.valor),
        }
        calificadores = {
            "aciertos": None if simulacion is None else {"h": exacto(simulacion["h"]), "h_inter": exacto(simulacion["h_inter"])},
            "aciertos_intra": None if simulacion is None else simulacion["aciertos_intra"],
            "claves_distintas": len({ll.clave for ll in lecturas}) if not any(ll.clave is None for ll in lecturas) else None,
            "tipo_de_huella": tipos[0] if len(tipos) == 1 else (tipos or None),
            "estabilidad": "no_refutada" if tipos == ["tamano"] else ("verificada" if tipos == ["hash"] else None),
            "cardinalidad_claves": dict(self.documento.carga.cardinalidad_claves),
        }
        postcondicion = None
        if simulacion is not None:
            cota = 1 - simulacion["h_inter"] + self.p["delta_post"]
            postcondicion = {"magnitud": f"llamadas_por_uf({u}->{v}, {ep}) / previas", "comparador": "<=", "valor": exacto(cota), "en_toda_transaccion": None}
        candidato = self.cerrar(regla, f"R5|{u}->{v}|{ep}", alcance(None, u, v, ep), evaluacion, requisitos, estadisticos, calificadores, postcondicion, (u,))
        if simulacion is not None:
            candidato.margen_relativo = simulacion["h_inter"] / self.p["h_min"]
        candidato.llamadas_alcance = n
        return candidato

    def _relacionados(self, v, ep):
        for recurso in self.documento.puntos_de_acceso.recursos_relacionados or []:
            if recurso.proveedor == v and recurso.punto_de_acceso == ep:
                return recurso.escrituras
        return None

    @staticmethod
    def _excluida_por_r3(candidato):
        """R3–R5, exclusión (02 §2.7): si el alcance satisface R3, R5 queda no_emitida con alcance_de_R3."""
        termino = TerminoEvaluado(
            nombre="alcance_de_R3 = 0", magnitud="alcance_de_R3", comparador="=", valor=Fraction(1), umbral=Fraction(0), margen=Fraction(-1), verdad=False
        )
        candidato.terminos = [*candidato.terminos, termino]
        candidato.estado = "no_emitida"
        candidato.requisitos_faltantes = []
        candidato.guarda = None
        candidato.postcondicion = None
        candidato.calificadores = {**candidato.calificadores, "excluida_por": "alcance_de_R3"}
        return candidato


# ---------------------------------------------------------------- guardas (02 §2.8)


class Guardas:
    """G1b, G4 y G5 por candidato; y su resumen para el informe."""

    def __init__(self, evaluador):
        self.e = evaluador
        self.vistas = defaultdict(list)  # id -> [(estado, origen, conflicto, evidencia)]

    def decidir(self, regla, alcance_, servicios):
        """(estado, guarda, faltan, evaluadas) para un predicado verdadero."""
        activas, faltan, evaluadas = [], [], []
        for id_ in regla.guardas:
            resultado = getattr(self, id_.lower())(regla, alcance_, servicios)
            evaluadas.append((id_, resultado))
            self.vistas[id_].append(resultado)
            if resultado["estado"] == "activa":
                activas.append((id_, resultado))
            elif resultado["estado"] == "no_evaluada":
                faltan.append(resultado["requisito"])
        if activas:
            id_, resultado = activas[0]
            return "bloqueada", {"id": id_, "origen": resultado["origen"], "evidencia": resultado["evidencia"]}, [], evaluadas
        if faltan:
            return "abstenida", None, faltan, evaluadas
        return "emitida", None, [], evaluadas

    def condicion(self, id_, valores):
        """Verdad de la condición de la guarda en el catálogo, con las magnitudes dadas (Kleene)."""
        guarda = self.e.catalogo.guarda(id_)
        valorar = lambda magnitud, argumentos, operacion=None: valores.get(magnitud, Valor(None, (guarda.requisito_si_falta,)))  # noqa: E731
        return Interprete(self.e.p, valorar).evaluar(guarda.condicion).verdad

    # G1b: saturación evidenciada por cpu.stat (solo R1)
    def g1b(self, regla, alcance_, servicios):
        umbral = self.e.p["theta_sat"]
        verdades, evidencia, sin_limite = [], [], []
        for servicio in servicios:
            theta = self._theta(servicio)
            if theta == "sin_limite":
                sin_limite.append(servicio)
                verdades.append(False)
                continue
            verdades.append(self.condicion("G1b", {"theta": Valor(theta) if theta is not None else Valor(None, ("saturacion_no_observada",))}))
            if theta is not None:
                evidencia.append(f"θ({servicio}) = {exacto(theta)} {'≥' if theta >= umbral else '<'} {exacto(umbral)}")
        verdad = o(verdades) if verdades else None
        if verdad is None:
            return {"estado": "no_evaluada", "requisito": self.e.catalogo.guarda("G1b").requisito_si_falta, "origen": "evidenciada", "evidencia": evidencia}
        if len(sin_limite) == len(servicios):
            return {"estado": "no_aplicable", "origen": "evidenciada", "evidencia": [f"sin límite de CPU: {', '.join(sin_limite)}"]}
        return {"estado": "activa" if verdad else "inactiva", "origen": "evidenciada", "evidencia": evidencia}

    def _theta(self, servicio):
        """max_j Δnr_throttled / Δnr_periods sobre las ventanas de meseta; «sin_limite» o None."""
        registros = [r for r in self.e.m.metricas if r.servicio == servicio and r.ventana in self.e.m.meseta]
        if not registros:
            return None
        valores, sin_limite = [], True
        for registro in registros:
            if registro.reiniciado or any(no_registrado(registro, c) for c in ("cpu.nr_periods", "cpu.nr_throttled", "limite_cpu_milinucleos")):
                return None
            if registro.limite_cpu_milinucleos is None:
                continue
            sin_limite = False
            periodos = registro.cpu.nr_periods.fin - registro.cpu.nr_periods.inicio
            estrangulados = registro.cpu.nr_throttled.fin - registro.cpu.nr_throttled.inicio
            if periodos <= 0 or estrangulados < 0:
                return None
            valores.append(Fraction(estrangulados, periodos))
        if sin_limite:
            return "sin_limite"
        return max(valores)

    # G4: política operacional, evidenciada desde manifiestos y declarada
    def g4(self, regla, alcance_, servicios):
        declaracion = self.e.declaraciones.operacional if self.e.declaraciones else None
        falta = Valor(None, ("evidencia_operacional",))
        objetos, variacion, detalles, serie, por_ausencia = (falta, falta, [], False, [])
        if self.e.documento.manifiestos is not None:
            objetos, variacion, detalles, serie = self._g4_evidencia(servicios)
        declarada, detalles_d = self._g4_declarada(declaracion, alcance_, servicios)
        detalles = detalles + detalles_d
        if declarada is not None:
            operacional = Valor(Fraction(int(declarada)))
        elif declaracion is None and serie and objetos.conocido and variacion.conocido:
            # Volcado de manifiestos y serie de réplicas completos y sin declaración operacional: el patrón
            # no está declarado operacional, (iii) es falsa y no desconocida (02 §2.8, enmienda E22).
            operacional = Valor(Fraction(0))
            por_ausencia = ["sin declaración operacional: el patrón no se declara operacional"]
        else:
            operacional = falta
        verdad = self.condicion(
            "G4",
            {"objetos_autoescalado": objetos, "variacion_replicas": variacion, "operacional_declarado": operacional},
        )
        activa_por_evidencia = any(v.conocido and v.valor >= 1 for v in (objetos, variacion))
        evidenciada = True if activa_por_evidencia else (False if objetos.conocido and variacion.conocido else None)
        if verdad is None and declarada is False:
            verdad = False  # la declaración explícita respalda la ausencia de políticas (02 §2.8)
        if verdad is None:
            return {"estado": "no_evaluada", "requisito": "evidencia_operacional", "origen": "evidenciada", "evidencia": detalles}
        fuentes = {"evidenciada": evidenciada, "declarada": declarada}
        que = [k for k, v in fuentes.items() if v is True] if verdad else [k for k, v in fuentes.items() if v is not None]
        origen = "ambas" if len(que) == 2 else que[0]
        conflicto = declarada is False and evidenciada is True
        return {"estado": "activa" if verdad else "inactiva", "origen": origen, "conflicto": conflicto, "evidencia": (detalles or ["ninguna política operacional encontrada"]) + por_ausencia}

    def _g4_evidencia(self, servicios):
        """(objetos de autoescalado, variación de réplicas en la meseta, detalles, serie completa) de los servicios
        del alcance. La serie es completa si cada despliegue de cada servicio tiene réplicas registradas en todas
        las ventanas de meseta (volcados atados a ellas)."""
        manifiestos = self.e.documento.manifiestos
        detalles, n_objetos, variacion, desconocida = [], 0, 0, False
        serie = bool(self.e.m.meseta)
        for servicio in servicios:
            despliegues = [d for d in manifiestos.despliegues if d.servicio == servicio]
            nombres = {d.nombre for d in despliegues}
            objetos = [o for o in manifiestos.objetos_autoescalado if o.objetivo in nombres]
            n_objetos += len(objetos)
            detalles += [f"{o.tipo} {o.nombre} -> {o.objetivo}" for o in objetos]
            if not despliegues:
                desconocida = True
                detalles.append(f"{servicio}: sin despliegue en el volcado de manifiestos")
            for despliegue in despliegues:
                if not self.e.m.meseta <= set(despliegue.replicas_por_ventana):
                    serie = False
                for ventana, (minimo, maximo) in sorted(despliegue.replicas_por_ventana.items()):
                    if ventana in self.e.m.meseta and maximo > minimo:
                        variacion = max(variacion, maximo - minimo)
                        detalles.append(f"réplicas de {despliegue.nombre} varían en {ventana}: [{minimo}, {maximo}]")
        variacion_valor = Valor(Fraction(variacion)) if not desconocida or variacion else Valor(None, ("evidencia_operacional",))
        return Valor(Fraction(n_objetos)), variacion_valor, detalles, serie and not desconocida

    def _g4_declarada(self, declaracion, alcance_, servicios):
        if declaracion is None:
            return None, []
        if isinstance(declaracion, SinPoliticasOperacionales):
            return False, ["declarado: sin políticas operacionales"]
        nombres = set(servicios) | {f"{alcance_['u']}->{alcance_['v']}"}
        if alcance_.get("punto_de_acceso"):
            nombres.add(f"{alcance_['u']}->{alcance_['v']}|{alcance_['punto_de_acceso']}")
        politicas = [d for d in declaracion if d.alcance in nombres]
        return bool(politicas), [f"declarado: {d.alcance} ({d.etiqueta})" for d in politicas]

    # G5: tolerancia a datos obsoletos (solo R5)
    def g5(self, regla, alcance_, servicios):
        declaracion = self.e._tolerancia(alcance_["v"], alcance_["punto_de_acceso"])
        if declaracion is None:
            return {"estado": "no_evaluada", "requisito": "tolerancia_no_declarada", "origen": "declarada", "evidencia": []}
        if isinstance(declaracion, NoTolera):
            valores = {"no_tolera": Valor(Fraction(1)), "clave_completa": Valor(None, ("tolerancia_no_declarada",))}
            evidencia = [f"{declaracion.proveedor} {declaracion.punto_de_acceso}: no_tolera"]
        else:
            valores = {"no_tolera": Valor(Fraction(0)), "clave_completa": Valor(Fraction(int(declaracion.clave_completa)))}
            evidencia = [f"{declaracion.proveedor} {declaracion.punto_de_acceso}: tolerancia {declaracion.tolerancia_s} s, clave_completa {'verdadero' if declaracion.clave_completa else 'falso'}"]
        verdad = self.condicion("G5", valores)
        return {"estado": "activa" if verdad else "inactiva", "origen": "declarada", "evidencia": evidencia}

    def resumen(self):
        """GuardaInforme por guarda (G1b, G3, G4, G5); G1a la añade el catálogo."""
        salida = []
        for id_ in ("G1b", "G3", "G4", "G5"):
            vistas = self.vistas.get(id_, [])
            if id_ == "G3":
                salida.append({"id": "G3", "estado": "no_aplicable", "origen": "catalogo", "conflicto": False, "evidencia": ["G3 es una guarda de comparar (02 §2.8)"]})
                continue
            if not vistas:
                salida.append({"id": id_, "estado": "no_evaluada", "origen": "evidenciada" if id_ != "G5" else "declarada", "conflicto": False, "evidencia": ["ningún candidato con el predicado satisfecho la requiere"]})
                continue
            estados = [v["estado"] for v in vistas]
            estado = next((e for e in ("activa", "no_evaluada", "inactiva", "no_aplicable") if e in estados), "no_evaluada")
            origenes = {v.get("origen") for v in vistas if v.get("origen")}
            origen = "ambas" if "ambas" in origenes or {"declarada", "evidenciada"} <= origenes else (sorted(origenes)[0] if origenes else "evidenciada")
            evidencia = []
            for v in vistas:
                for linea in v.get("evidencia", []):
                    if linea not in evidencia:
                        evidencia.append(linea)
            salida.append({"id": id_, "estado": estado, "origen": origen, "conflicto": any(v.get("conflicto") for v in vistas), "evidencia": evidencia[:20]})
        return salida


# ---------------------------------------------------------------- utilidades


def _union(a, b):
    salida = list(a)
    for x in b:
        if x not in salida:
            salida.append(x)
    return salida


def _detallar(faltan, requisitos):
    """Sustituye el id de un requisito con término por su detalle («pocas_trazas (N_o = 12 < 30)»)."""
    detalles = defaultdict(list)
    for id_, termino in requisitos:
        if termino.verdad is not True:
            for texto in Evaluador.fallidos([(id_, termino)]):
                if texto not in detalles[id_]:
                    detalles[id_].append(texto)
    salida = []
    for falta in faltan:
        for texto in detalles.get(falta, [falta]) if " " not in falta else [falta]:
            if texto not in salida:
                salida.append(texto)
    return salida


def _tamanos_de_cuerpo(fila, campos):
    """(b, b_proy) de una fila de la muestra de cuerpos, o None si no es interpretable."""
    medidos = fila.get("bytes"), fila.get("bytes_proyectado")
    if all(isinstance(x, int) and not isinstance(x, bool) for x in medidos):
        return medidos if medidos[0] > 0 else None
    cuerpo = fila.get("cuerpo", fila)
    if isinstance(cuerpo, str):
        try:
            cuerpo = json.loads(cuerpo)
        except ValueError:
            return None
    if not isinstance(cuerpo, dict):
        return None
    total = len(archivos.linea_json(cuerpo).encode("utf-8"))
    reducido = len(archivos.linea_json({k: cuerpo[k] for k in campos if k in cuerpo}).encode("utf-8"))
    return (total, reducido) if total else None


def evidencia_regla(catalogo, regla_id):
    return NIVEL_EVIDENCIA[catalogo.regla(regla_id).evidencia.nivel]
