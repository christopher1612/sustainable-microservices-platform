"""Captura completa del entorno → observación 1.2.0 → diagnóstico, sin pasos manuales.

Con el recorte versionado de la captura real (``entorno/datos/captura-recorte``): el volcado del censo, su
consulta, su límite y su huella salen del registro; la meseta del censo es su intervalo de carga; los
manifiestos de cada ventana y las precondiciones se leen solos; las métricas son lecturas por pod en los
dos bordes (``cpu.stat`` con ``nr_periods``, memoria, contadores) y la energía, RAPL en los bordes con su
rango; G1b y la prioridad se calculan con ese ``cpu.stat``. Con la captura completa (no versionada, en
``material-local/tmp/captura-completa``), si está, el diagnóstico de extremo a extremo.
"""

import copy
import gzip
import json
import shutil
import tempfile
import unittest
from collections import Counter
from datetime import datetime, timedelta
from fractions import Fraction
from pathlib import Path

if __package__ and "." in __package__:
    from ..catalogo import cargar_catalogo
    from ..modelo.observacion import leer_observacion
    from ..modelo.tipos import ErrorDeValidacion
    from ..operaciones.diagnostico import diagnosticar
    from ..operaciones.evaluacion import Evaluador
    from ..operaciones.magnitudes import Medidas, presentacion
    from ..operaciones.trazas import admitir
else:
    from catalogo import cargar_catalogo
    from modelo.observacion import leer_observacion
    from modelo.tipos import ErrorDeValidacion
    from operaciones.diagnostico import diagnosticar
    from operaciones.evaluacion import Evaluador
    from operaciones.magnitudes import Medidas, presentacion
    from operaciones.trazas import admitir

from . import arnes, flujos

RAIZ = Path(__file__).resolve().parents[2]
RECORTE = RAIZ / "plataforma" / "entorno" / "datos" / "captura-recorte"
COMPLETA = RAIZ / "material-local" / "tmp" / "captura-completa"
SOCK = RAIZ / "plataforma" / "entorno" / "campana" / "declaraciones" / "sock-shop.json"


def copiar_recorte(carpeta):
    destino = Path(carpeta) / "recorte"
    shutil.copytree(RECORTE, destino)
    return destino / "censo-captura.json"


def evaluador(leida):
    catalogo = cargar_catalogo()
    admision = admitir(leida)
    medidas = Medidas(leida.documento, admision, presentacion(catalogo), leida.metricas)
    return Evaluador(catalogo, catalogo.parametros_efectivos(None), medidas, leida.documento, admision)


class RecorteTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls._tmp = tempfile.TemporaryDirectory()
        cls.registro_ruta = copiar_recorte(cls._tmp.name)
        cls.registro = json.loads(cls.registro_ruta.read_text(encoding="utf-8"))
        cls.destino = Path(cls._tmp.name) / "obs"
        cls.leida, cls.avisos = flujos.desde_arnes(cls.destino, SOCK, cls.registro_ruta, censo="censo", incluir_invalidas=True)
        cls.documento = cls.leida.documento

    @classmethod
    def tearDownClass(cls):
        cls._tmp.cleanup()

    def test_el_censo_sale_del_registro_con_su_consulta_limite_y_huella(self):
        censo = self.registro["steps"]["censo"]
        fuente = next(f for f in self.documento.fuentes if f.id == "jaeger-censo")
        self.assertEqual((fuente.archivo, fuente.sha256), ("../recorte/censo-captura-viajes/censo-jaeger.json.gz", censo["sha256_trazas"]))
        self.assertEqual((fuente.consulta, fuente.limite, fuente.truncada), (censo["consulta"], 5000, False))
        self.assertEqual(self.documento.version, "1.2.0")
        self.assertEqual((self.documento.archivo_declaraciones.archivo, self.documento.archivo_declaraciones.version), ("sock-shop.json", "1.1.0"))

    def test_la_meseta_del_censo_es_su_intervalo_de_carga(self):
        ventanas = {v.id: v for v in self.documento.ventanas}
        inicio, fin = self.registro["steps"]["censo"]["carga_us"]
        self.assertEqual((ventanas["censo"].tramo, ventanas["censo"].inicio_us, ventanas["censo"].fin_us, ventanas["censo"].trazado), ("meseta", inicio, fin, True))
        self.assertEqual(ventanas["censo-silencio"].tramo, "silencio")
        self.assertTrue(all(s.ventana == "censo" for s in self.leida.spans))

    def test_los_spans_fuera_de_las_ventanas_se_descartan_con_motivo(self):
        """Una traza del volcado fuera de la carga y de toda ventana no hace rechazar la observación por solape."""
        with tempfile.TemporaryDirectory() as carpeta:
            registro = copiar_recorte(carpeta)
            volcado = registro.parent / "censo-captura-viajes" / "censo-jaeger.json.gz"
            datos = json.loads(gzip.decompress(volcado.read_bytes()))
            fuera, dentro = copy.deepcopy(datos["data"][0]), copy.deepcopy(datos["data"][0])
            fin_carga = self.registro["steps"]["censo"]["carga_us"][1]
            silencio = {v.id: v for v in self.documento.ventanas}["censo-silencio"]
            for traza, sufijo, instante in ((fuera, "f", fin_carga + 1_000_000), (dentro, "d", silencio.inicio_us + 1_000_000)):
                traza["traceID"] += sufijo
                for i, span in enumerate(traza["spans"]):
                    span["traceID"] = traza["traceID"]
                    span["startTime"] = instante + i
            datos["data"] += [fuera, dentro]
            volcado.write_bytes(gzip.compress(json.dumps(datos).encode(), mtime=0))
            contenido = json.loads(registro.read_text(encoding="utf-8"))
            contenido["steps"]["censo"]["sha256_trazas"] = __import__("hashlib").sha256(volcado.read_bytes()).hexdigest()
            registro.write_text(json.dumps(contenido), encoding="utf-8")
            leida, _ = flujos.desde_arnes(Path(carpeta) / "obs", SOCK, registro, censo="censo", incluir_invalidas=True)
            n = len(fuera["spans"])
            fuente = next(f for f in leida.documento.fuentes if f.id == "jaeger-censo")
            self.assertEqual(fuente.descartes, {"fuera_de_ventana": n})
            self.assertEqual(Counter(s.ventana for s in leida.spans)["censo-silencio"], n)

    def test_huella_del_volcado_alterado_es_una_entrada_rechazada(self):
        with tempfile.TemporaryDirectory() as carpeta:
            registro = copiar_recorte(carpeta)
            volcado = registro.parent / "censo-captura-viajes" / "v-L5-manifiestos-cierre.json.gz"
            volcado.write_bytes(volcado.read_bytes() + b"\0")
            with self.assertRaises(ErrorDeValidacion) as ctx:
                flujos.desde_arnes(Path(carpeta) / "obs", SOCK, registro, censo="censo", incluir_invalidas=True)
            self.assertEqual((ctx.exception.categoria, ctx.exception.campo), ("huella", "steps.v-L5.manifiestos.cierre.archivo"))

    def test_metricas_por_pod_en_los_dos_bordes(self):
        fila = self.registro["steps"]["v-L5"]["attempts"][-1]
        pod = fila["lecturas"]["pods"]["ss-x/user-6f67c4f649-nlpcd"]
        user = next(m for m in self.leida.metricas if m.ventana == "v-L5" and m.servicio == "user")
        self.assertEqual((user.pod, user.cgroup, user.limite_cpu_milinucleos), ("user-6f67c4f649-nlpcd", pod["cgroup"], 1000))
        self.assertEqual((user.lectura.nivel, user.lectura.bordes, user.lectura.no_registrados), ("pod", "lecturas", []))
        self.assertEqual((user.cpu.usage_usec.inicio, user.cpu.usage_usec.fin), (pod["cpu"]["inicio"]["usage_usec"], pod["cpu"]["fin"]["usage_usec"]))
        self.assertEqual((user.cpu.nr_periods.inicio, user.cpu.nr_periods.fin), (1072, 1570))
        self.assertEqual(user.memoria.current_muestras, [m[1] for m in pod["memoria"]["muestras_current"]])
        self.assertEqual(user.perf.time_running.fin, pod["perf"]["fin"]["time_running"])
        self.assertEqual(user.perf.ciclos_ref.inicio, pod["perf"]["inicio"]["ref_cycles"])
        self.assertFalse(user.reiniciado)
        self.assertEqual(len(self.leida.metricas), 4)  # user y orders, en el silencio y en la ventana medida

    def test_un_contador_que_baja_es_un_reinicio(self):
        fila = copy.deepcopy(self.registro["steps"]["v-L5"]["attempts"][-1])
        pod = fila["lecturas"]["pods"]["ss-x/user-6f67c4f649-nlpcd"]
        pod["cpu"]["fin"]["usage_usec"] = 5
        (user, _) = sorted(arnes.metricas_por_pod("v-L5", fila), key=lambda m: m["servicio"] != "user")
        self.assertTrue(user["reiniciado"])

    def test_rapl_en_los_bordes_con_su_rango_y_desborde(self):
        paquete = next(e for e in self.leida.energia if e.ventana == "v-L5" and e.dominio == "package")
        rapl = self.registro["steps"]["v-L5"]["attempts"][-1]["lecturas"]["rapl"]
        self.assertEqual((paquete.energia_uj_inicio, paquete.energia_uj_fin), (rapl["energy_uj"]["inicio"]["package"], rapl["energy_uj"]["fin"]["package"]))
        self.assertEqual((paquete.max_energy_range_uj, paquete.desbordes, paquete.lectura.bordes), (262143328850, 0, "lecturas"))
        vuelta = {"energy_uj": {"inicio": {"package": 262_000_000_000}, "fin": {"package": 1_000_000}}, "max_energy_range_uj": {"package": 262_143_328_850}}
        (registro,) = arnes.energia([("w", {"lecturas": {"rapl": vuelta}})])
        self.assertEqual(registro["desbordes"], 1)
        if __package__ and "." in __package__:
            from ..modelo.observacion import RegistroEnergia
            from ..modelo.tipos import desde_json
            from ..operaciones.carbono import energia_de_ventana
        else:
            from modelo.observacion import RegistroEnergia
            from modelo.tipos import desde_json
            from operaciones.carbono import energia_de_ventana
        julios, _ = energia_de_ventana([desde_json(RegistroEnergia, registro)], "w")
        self.assertAlmostEqual(julios, (262_143_328_850 - 262_000_000_000 + 1_000_000) / 1e6)
        sin_rango = dict(vuelta, max_energy_range_uj={})
        (registro,) = arnes.energia([("w", {"lecturas": {"rapl": sin_rango}})])
        self.assertEqual(sorted(registro["lectura"]["no_registrados"]), ["desbordes", "max_energy_range_uj"])
        self.assertEqual(energia_de_ventana([desde_json(RegistroEnergia, registro)], "w")[0], None)

    def test_manifiestos_de_cada_ventana_sin_pasarlos_a_mano(self):
        manifiestos = self.documento.manifiestos
        self.assertEqual([f.consulta for f in self.documento.fuentes if f.tipo == "manifiestos"], ["censo-silencio", "censo-silencio", "v-L5", "v-L5"])
        user = next(d for d in manifiestos.despliegues if d.servicio == "user")
        self.assertEqual(user.replicas_por_ventana, {"censo-silencio": [1, 1], "v-L5": [1, 1]})
        asignaciones = {(a.pod, a.nodo): a.ventanas for a in manifiestos.asignaciones}
        self.assertEqual(asignaciones[("user-6f67c4f649-nlpcd", "tesis-worker")], ["v-L5"])
        self.assertEqual(asignaciones[("user-59856df95f-j8s9h", "tesis-worker")], ["censo-silencio"])

    def test_anfitrion_de_la_cabecera_y_precondiciones_del_registro(self):
        anfitrion = self.documento.anfitrion
        self.assertEqual((anfitrion.no_turbo, anfitrion.gobernador, anfitrion.epp, anfitrion.perfil_energia), (True, "powersave", "balance_performance", "balanced"))
        self.assertEqual((anfitrion.perf_event_paranoid, anfitrion.swappiness, anfitrion.nmi_watchdog, anfitrion.kernel), (-1, 1, 1, "7.2.3-arch1-3"))
        self.assertEqual((anfitrion.smt, anfitrion.cpus_en_linea, anfitrion.frecuencia_min_khz, anfitrion.frecuencia_max_khz), (1, "0-11", 800000, 2600000))
        self.assertEqual(anfitrion.cpuset_nodos["tesis-worker"].efectivo, "0-11")
        self.assertEqual((anfitrion.afinidad_arnes, anfitrion.cpuset_generador), ("0-11", "0-11"))
        self.assertEqual(arnes.lista_cpus([0, 1, 2, 5, 7, 8]), "0-2,5,7-8")

    def test_carga_del_censo_y_cardinalidad_de_claves(self):
        self.assertEqual(self.documento.carga.cardinalidad_claves, {"cuentas": 40, "productos": 1})
        self.assertIsNone(self.documento.carga.tasa)  # 1,5 viajes/s en el censo y 5 en la ventana medida
        self.assertTrue(any("tasas distintas" in a for a in self.avisos))
        with tempfile.TemporaryDirectory() as carpeta:
            leida, _ = flujos.desde_arnes(Path(carpeta) / "obs", SOCK, self.registro_ruta, censo="censo", solo_censo=True)
            carga = leida.documento.carga
            self.assertEqual((carga.modelo, carga.tasa, carga.semilla, carga.cardinalidad_claves), ("abierto", 1.5, 20261114, {"cuentas": 40, "productos": 1}))
            self.assertEqual([v.id for v in leida.documento.ventanas], ["censo"])

    def test_conteo_externo_con_la_huella_del_registro_del_generador(self):
        conteos = {c.ventana: c for c in self.documento.unidad_funcional.conteo_externo}
        fila = self.registro["steps"]["v-L5"]["attempts"][-1]
        self.assertEqual((conteos["v-L5"].conteo, conteos["v-L5"].sha256, conteos["v-L5"].archivo), (316, fila["generator_log_sha256"], None))
        self.assertTrue(any("registro del generador" in a for a in self.avisos))  # el recorte no trae el registro
        self.assertEqual(conteos["censo"].conteo, 150)

    def test_imagenes_con_digest_de_los_volcados(self):
        imagenes = {(i.servicio, i.imagen): i.digest for i in self.documento.sistema.imagenes}
        self.assertEqual(imagenes[("user", "tesis-user-x:0.4.7")], "sha256:c3cd83dd7bcdecff8f2d3c5f9602b11cbaf4ac06abc15b42fde674831fce44f9")
        self.assertIsNone(imagenes[("carts", "weaveworksdemos/carts:0.4.8")])  # el recorte solo guarda los pods de user y orders

    def test_resolucion_temporal_de_las_trazas(self):
        self.assertEqual(self.documento.trazado.resolucion_us, {"front-end": 1})

    def test_g1b_se_evalua_con_el_cpu_stat_real(self):
        """θ = Δnr_throttled / Δnr_periods en la meseta medida, con el límite del pod: deja de ser no_evaluada."""
        g1b = evaluador(self.leida).guardas.g1b
        resultado = g1b(None, None, ["orders"])
        self.assertEqual(resultado["estado"], "activa")  # 45 de 493 periodos ≥ θ_sat = 1/20
        self.assertEqual(resultado["evidencia"], [f"θ(orders) = {Fraction(45, 493)} ≥ 1/20"])
        self.assertEqual(g1b(None, None, ["user"])["estado"], "inactiva")
        # El mismo registro sin las lecturas por pod (diferencias por servicio): no evaluable.
        with tempfile.TemporaryDirectory() as carpeta:
            registro = copiar_recorte(carpeta)
            contenido = json.loads(registro.read_text(encoding="utf-8"))
            for sid in ("v-L5", "censo-silencio"):
                del contenido["steps"][sid]["attempts"][-1]["lecturas"]
            registro.write_text(json.dumps(contenido), encoding="utf-8")
            leida, _ = flujos.desde_arnes(Path(carpeta) / "obs", SOCK, registro, censo="censo", incluir_invalidas=True)
            self.assertEqual(evaluador(leida).guardas.g1b(None, None, ["orders"])["estado"], "no_evaluada")

    def test_prioridad_con_cpu_stat_real_en_tres_ventanas(self):
        """Tres copias desplazadas de la ventana medida real: la prioridad se calcula con Δusage_usec por pod."""
        with tempfile.TemporaryDirectory() as carpeta:
            registro = copiar_recorte(carpeta)
            contenido = json.loads(registro.read_text(encoding="utf-8"))
            original = contenido["steps"].pop("v-L5")
            for k in range(3):
                paso = copy.deepcopy(original)
                fila = paso["attempts"][-1]
                for campo in ("utc_open", "utc_close"):
                    instante = datetime.fromisoformat(fila[campo].replace("Z", "+00:00")) + timedelta(seconds=300 * k)
                    fila[campo] = instante.strftime("%Y-%m-%dT%H:%M:%S.%fZ")
                fila["step_id"] = f"v-L5-{k}"
                fila["manifiestos"] = {}
                contenido["steps"][f"v-L5-{k}"] = paso
            registro.write_text(json.dumps(contenido), encoding="utf-8")
            destino = Path(carpeta) / "obs"
            leida, _ = flujos.desde_arnes(destino, SOCK, registro, censo="censo", incluir_invalidas=True)
            informe = diagnosticar(leida, cargar_catalogo(), commit=None, base=destino)
            self.assertEqual((informe.prioridad.estado, informe.prioridad.ventanas_diagnostico), ("calculada", ["v-L5-0", "v-L5-1", "v-L5-2"]))
            # El recorte solo trae tres trazas del censo: ninguna emitida que ordenar, pero C_{s,j} sale de los bordes.
            if __package__ and "." in __package__:
                from ..operaciones.prioridad import _cpu_por_unidad
            else:
                from operaciones.prioridad import _cpu_por_unidad
            ventanas = informe.prioridad.ventanas_diagnostico
            cpu = _cpu_por_unidad(leida.metricas, ventanas, {v: 316 for v in ventanas}, leida.documento)
            pod = original["attempts"][-1]["lecturas"]["pods"]["ss-x/user-6f67c4f649-nlpcd"]["cpu"]
            esperado = Fraction(pod["fin"]["usage_usec"] - pod["inicio"]["usage_usec"], 316)
            self.assertEqual({cpu[("user", v)] for v in ventanas}, {esperado})


class RegistroGeneralizadoTests(unittest.TestCase):
    """Registro del arnés generalizado (Online Boutique): generador y sistema de la cabecera, arranque y consultas del censo."""

    def recolectar(self, carpeta, cambiar, solo_censo=False):
        registro = copiar_recorte(carpeta)
        contenido = json.loads(registro.read_text(encoding="utf-8"))
        cambiar(contenido)
        registro.write_text(json.dumps(contenido), encoding="utf-8")
        leida, avisos = flujos.desde_arnes(Path(carpeta) / "obs", SOCK, registro, censo="censo", incluir_invalidas=True, solo_censo=solo_censo)
        return leida.documento, avisos

    def test_el_generador_sale_de_la_cabecera_y_del_emisor_del_censo(self):
        def cambiar(c):
            c["meta"]["generador"] = {"ruta": "plataforma/entorno/viaje_boutique.py", "opciones": {}, "sha256": "0" * 64}
            c["steps"]["censo"]["generador"]["emisor"] = "viaje_boutique"
        with tempfile.TemporaryDirectory() as carpeta:
            documento, _ = self.recolectar(carpeta, cambiar)
            self.assertEqual(documento.carga.generador, "viaje_boutique")
        with tempfile.TemporaryDirectory() as carpeta:
            documento, avisos = self.recolectar(carpeta, lambda c: c["steps"]["censo"]["generador"].update(emisor="viaje_boutique"))
            self.assertIsNone(documento.carga.generador)  # ventanas con generador_abierto (sin meta.generador) y censo con otro
            self.assertTrue(any("generadores distintos" in a for a in avisos))
        with tempfile.TemporaryDirectory() as carpeta:
            documento, _ = self.recolectar(carpeta, lambda c: c["steps"]["censo"]["generador"].update(emisor="viaje_boutique"), solo_censo=True)
            self.assertEqual(documento.carga.generador, "viaje_boutique")
        self.assertEqual(arnes.nombre_generador({"meta": {}}), "generador_abierto")

    def test_el_sistema_del_registro_se_contrasta_con_las_declaraciones(self):
        with tempfile.TemporaryDirectory() as carpeta:
            documento, avisos = self.recolectar(carpeta, lambda c: c["meta"].update(sistema="online-boutique"))
            self.assertEqual(documento.sistema.nombre, "sock-shop")
            self.assertTrue(any("del sistema 'online-boutique'" in a for a in avisos))
        with tempfile.TemporaryDirectory() as carpeta:
            _, avisos = self.recolectar(carpeta, lambda c: c["meta"].update(sistema="sock-shop"))
            self.assertFalse(any("del sistema" in a for a in avisos))

    def test_arranque_y_consultas_separadas_del_censo(self):
        consultas = ["JAEGER/api/traces?service=frontend&limit=5000", "JAEGER/api/traces?service=checkoutservice&limit=5000"]

        def cambiar(c):
            c["steps"]["censo"].update(arranque_s=30.0, viajes_arranque=45, consultas=consultas, consulta=" ; ".join(consultas))
        with tempfile.TemporaryDirectory() as carpeta:
            documento, _ = self.recolectar(carpeta, cambiar)
            fuente = next(f for f in documento.fuentes if f.id == "jaeger-censo")
            self.assertEqual((fuente.consulta, fuente.consultas), (None, consultas))
            self.assertEqual((documento.carga.arranque_s, documento.carga.viajes_arranque), (30.0, 45))
            self.assertEqual(documento.version, "1.4.0")
            conteos = {c.ventana: c.conteo for c in documento.unidad_funcional.conteo_externo}
            self.assertEqual(conteos["censo"], 150)  # el arranque no cuenta
            escrito = json.loads((Path(carpeta) / "obs" / "observacion.json").read_text(encoding="utf-8"))
            self.assertEqual(next(f for f in escrito["fuentes"] if f["id"] == "jaeger-censo")["consultas"], consultas)
        # Una sola consulta en la lista: sigue en «consulta» y la observación no sube de versión.
        with tempfile.TemporaryDirectory() as carpeta:
            documento, _ = self.recolectar(carpeta, lambda c: c["steps"]["censo"].update(consultas=consultas[:1], consulta=consultas[0]))
            fuente = next(f for f in documento.fuentes if f.id == "jaeger-censo")
            self.assertEqual((fuente.consulta, fuente.consultas, documento.version), (consultas[0], None, "1.2.0"))
            self.assertIsNone(documento.carga.arranque_s)


@unittest.skipUnless((COMPLETA / "censo-captura.json").is_file(), "captura completa no disponible (material-local no se versiona)")
class CapturaCompletaTests(unittest.TestCase):
    """La captura real completa, con el volcado crudo de Jaeger: la misma observación que con el volcado filtrado a mano."""

    @classmethod
    def setUpClass(cls):
        cls._tmp = tempfile.TemporaryDirectory()
        cls.destino = Path(cls._tmp.name) / "obs"
        cls.leida, cls.avisos = flujos.desde_arnes(cls.destino, SOCK, COMPLETA / "censo-captura.json", censo="censo", incluir_invalidas=True)
        cls.informe = diagnosticar(cls.leida, cargar_catalogo(), commit=None, base=cls.destino)

    @classmethod
    def tearDownClass(cls):
        cls._tmp.cleanup()

    def test_volcado_crudo_sin_rechazo_por_solape(self):
        fuente = next(f for f in self.leida.documento.fuentes if f.id == "jaeger-censo")
        self.assertEqual(fuente.descartes, {"fuera_de_ventana": 76})
        por_ventana = Counter(s.ventana for s in self.leida.spans)
        self.assertEqual((por_ventana["censo"], por_ventana["censo-silencio"]), (11625, 42))
        sondas = {(s.servicio, s.tipo, s.nombre, s.padre) for s in self.leida.spans if s.ventana == "censo-silencio"}
        self.assertEqual(sondas, {("front-end", "server", "GET /", None)})

    def test_diagnostico_con_las_mismas_emisiones(self):
        estados = Counter(r.estado for r in self.informe.resultados)
        self.assertEqual((estados["emitida"], estados["abstenida"], estados["no_emitida"]), (2, 10, 53))
        emitidas = {r.id for r in self.informe.resultados if r.estado == "emitida"}
        self.assertEqual(emitidas, {"R2|POST /orders|front-end->user", "R2|POST /orders|orders->user"})
        self.assertEqual(self.informe.calidad.trazas.admitidas, 1465)  # 1 423 del censo y 42 sondas en el silencio

    def test_todas_las_metricas_son_lecturas_por_pod(self):
        self.assertEqual(len(self.leida.metricas), 28)
        self.assertTrue(all((m.lectura.nivel, m.lectura.bordes, m.lectura.no_registrados) == ("pod", "lecturas", []) for m in self.leida.metricas))
        imagenes = self.leida.documento.sistema.imagenes
        self.assertTrue(all(i.digest for i in imagenes), [i for i in imagenes if not i.digest])
        conteo = next(c for c in self.leida.documento.unidad_funcional.conteo_externo if c.ventana == "v-L5")
        self.assertTrue(conteo.archivo.endswith("censo-captura-viajes/v-L5.jsonl.gz"))

    def test_huella_canonica_hacia_catalogue(self):
        hacia = [s for s in self.leida.spans if s.tipo == "client" and s.destino and s.destino.servicio == "catalogue"]
        self.assertEqual(len(hacia), 301)
        self.assertEqual(Counter(s.huella_respuesta.forma for s in hacia), Counter({"canonica": 301}))


class BuscarArchivoTests(unittest.TestCase):
    """Dos registros en el mismo directorio con archivos del mismo nombre en sus carpetas (V1, §6.4)."""

    def test_gana_el_candidato_que_cumple_la_huella(self):
        import hashlib
        with tempfile.TemporaryDirectory() as tmp:
            base = Path(tmp)
            for carpeta, contenido in (("a-viajes", b"de otro registro"), ("b-viajes", b"del registro")):
                (base / carpeta).mkdir()
                (base / carpeta / "gen.log").write_bytes(contenido)
            sha = hashlib.sha256(b"del registro").hexdigest()
            self.assertEqual(arnes.buscar_archivo("gen.log", base, sha), base / "b-viajes" / "gen.log")
            # Sin huella, o si ninguna coincide, el primero que existe: quien llama rechaza la huella.
            self.assertEqual(arnes.buscar_archivo("gen.log", base), base / "a-viajes" / "gen.log")
            self.assertEqual(arnes.buscar_archivo("gen.log", base, "0" * 64), base / "a-viajes" / "gen.log")
            self.assertIsNone(arnes.buscar_archivo("otro.log", base, sha))


if __name__ == "__main__":
    unittest.main()
