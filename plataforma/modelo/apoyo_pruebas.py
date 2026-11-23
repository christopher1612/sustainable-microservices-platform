"""Documentos mínimos válidos para las pruebas del modelo (no es una prueba)."""

import copy

SHA = "0" * 64


def observacion_minima():
    """Observación 1.0.0 válida con dos ventanas y ninguna tabla, en forma JSON."""
    return copy.deepcopy(
        {
            "esquema": "plataforma/observacion",
            "version": "1.0.0",
            "sistema": {"nombre": "sintetico", "version": None, "namespace": None, "imagenes": []},
            "protocolo": {
                "id": None,
                "archivo": None,
                "sha256": None,
                "commit": None,
                "condicion": None,
                "nivel_carga": None,
                "repeticion": None,
                "bloque": None,
            },
            "anfitrion": {
                "no_turbo": None,
                "perf_event_paranoid": None,
                "nmi_watchdog": None,
                "swappiness": None,
                "gobernador": None,
                "cpuset_generador": None,
                "kernel": None,
                "modelo": None,
            },
            "ventanas": [
                {"id": "meseta", "tramo": "meseta", "inicio_us": 1000, "fin_us": 2000, "trazado": True},
                {"id": "silencio", "tramo": "silencio", "inicio_us": 2000, "fin_us": 3000, "trazado": True},
            ],
            "unidad_funcional": {
                "nombre": "pedido",
                "operacion": {"servicio_entrada": "front", "metodo": "POST", "ruta_plantilla": "/orders"},
                "criterio_exito": 201,
                "conteo_externo": [],
            },
            "fuentes": [
                {
                    "id": "trazas",
                    "tipo": "jaeger",
                    "archivo": "jaeger.json",
                    "sha256": SHA,
                    "consulta": None,
                    "limite": 20000,
                    "truncada": False,
                    "descartes": {},
                }
            ],
            "trazado": {"muestreo": {"politica": "completo", "tasa": 1}, "resolucion_us": {}, "estructura": "arbol"},
            "clasificacion_servicios": {
                "clases": {"orders-db": "almacen"},
                "servicio_entrada": "front",
                "servicios_con_actividad_propia": [],
                "almacenes_de": {},
            },
            "puntos_de_acceso": {"plantillas_ruta": [], "rutas_salud": ["/health"], "metodos_lectura": []},
            "carga": {
                "generador": None,
                "modelo": "cerrado",
                "tasa": None,
                "usuarios": 10,
                "cardinalidad_claves": {},
                "semilla": None,
            },
            "tablas": {},
        }
    )


def span(traza="t1", ident="s1", tipo="server", servicio="front", inicio=1100, ventana="meseta", **extra):
    """Un span JSON válido; los campos de extra se añaden o reemplazan."""
    registro = {
        "traza": traza,
        "span": ident,
        "padre": None,
        "servicio": servicio,
        "instancia": None,
        "tipo": tipo,
        "nombre": "op",
        "inicio_us": inicio,
        "duracion_us": 10,
        "ventana": ventana,
        "estado": {"error": False, "http": 200, "rpc": None},
    }
    registro.update(extra)
    return registro


def informe_minimo(evaluable=True):
    """Informe 1.0.0 válido sin candidatos."""
    informe = {
        "esquema": "plataforma/informe",
        "version": "1.0.0",
        "entradas": {
            "observacion_sha256": SHA,
            "catalogo": {"version": "1.0.0", "sha256": SHA},
            "plataforma": {"version": "0.2.0", "commit": None},
            "parametros": {"m_min": {"valor": "2", "inscrito": "2", "desviado": False, "en_rejilla": True}},
            "enmiendas_aplicadas": ["E1", "E2", "E3"],
        },
        "evaluable": {"valor": evaluable, "motivos": [] if evaluable else ["fuente_truncada:trazas"]},
        "guardas": [
            {"id": "G1a", "estado": "satisfecha_por_construccion", "origen": "catalogo", "conflicto": False, "evidencia": []}
        ],
        "advertencias": [],
    }
    if evaluable:
        informe.update(
            {
                "calidad": {
                    "trazas": {
                        "leidas": 0,
                        "admitidas": 0,
                        "ambiguas": 0,
                        "huerfanas": 0,
                        "incompletas": 0,
                        "no_nominales": 0,
                    },
                    "spans_leidos": 0,
                    "raices_extra_hoja": 0,
                    "descartes": {},
                    "inc_W": None,
                    "orf": [],
                    "resolucion_us": {},
                },
                "operaciones": [],
                "aristas": [],
                "linea_base": {"k_n": [], "ingenua": {"elige": [], "eleccion_unica": False}},
                "resultados": [],
            }
        )
    return copy.deepcopy(informe)


def resultado(estado="emitida", **extra):
    """Un resultado de R2 válido en el estado pedido (ejemplo de 05 §5.4.1)."""
    registro = {
        "id": "R2|POST /orders|orders->user",
        "regla": "R2",
        "alcance": {"operacion": "POST /orders", "u": "orders", "v": "user", "punto_de_acceso": None, "direccion": None},
        "estado": estado,
        "terminos": [
            {"nombre": "f_rep(m_min) >= phi_rep", "valor": "1/1", "umbral": "1/2", "margen": "1/2", "verdad": True}
        ],
        "estadisticos": {"m_tilde": 3},
        "calificadores": {"variante": "composicion"},
        "requisitos_faltantes": [],
        "guarda": None,
        "postcondicion": {"magnitud": "M_t(orders->user)", "comparador": "<=", "valor": 1, "en_toda_transaccion": True},
        "ficha": {"transformacion": "...", "compromisos": ["..."], "alcance_metrologico": "...", "evidencia": "..."},
    }
    registro.update(extra)
    return copy.deepcopy(registro)
