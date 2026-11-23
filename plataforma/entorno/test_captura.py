"""Pruebas sin clúster de la captura completa: lecturas en los bordes, manifiestos, anfitrión, claves y censo."""

import gzip
import json
import os
import struct
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from entorno import campana as c
from entorno import captura as cap
from entorno import contadores_perf as cp
from entorno import generador_abierto as g
from entorno import precondiciones as pre
from entorno.frontend_trazas import censo

AQUI = Path(__file__).resolve().parent
RECORTE = AQUI / "datos" / "captura-recorte"

CPU_STAT = "usage_usec 5000\nuser_usec 3000\nsystem_usec 2000\nnr_periods 40\nnr_throttled 3\nthrottled_usec 900\nnr_bursts 0\nburst_usec 0\n"


def pod_json(nombre="user-1", limite="1000m", sin_limite=False):
    recursos = {} if sin_limite else {"limits": {"cpu": limite, "memory": "500Mi"}}
    return {
        "metadata": {"name": nombre, "uid": "u-1", "labels": {"name": nombre.split("-")[0]}},
        "spec": {"nodeName": "tesis-worker", "containers": [{"name": "c", "image": "img:1", "resources": recursos}]},
        "status": {"qosClass": "Burstable", "podIP": "10.0.0.1"},
    }


class LectoresPuros(unittest.TestCase):
    def test_cpu_stat_completo(self):
        d = cap.parse_cpu_stat_completo(CPU_STAT + "basura\n")
        self.assertEqual(d["nr_periods"], 40)
        self.assertEqual(d["throttled_usec"], 900)
        self.assertEqual(d["user_usec"], 3000)

    def test_limite_del_pod(self):
        self.assertEqual(cap.recursos_pod(pod_json())[0], 1000)
        self.assertEqual(cap.recursos_pod(pod_json(limite="1.5"))[0], 1500)
        self.assertIsNone(cap.recursos_pod(pod_json(sin_limite=True))[0])
        doble = pod_json()
        doble["spec"]["containers"].append({"name": "d", "resources": {"limits": {"cpu": "250m"}}})
        self.assertEqual(cap.recursos_pod(doble)[0], 1250)
        doble["spec"]["containers"].append({"name": "e"})
        self.assertIsNone(cap.recursos_pod(doble)[0])

    def test_info_pod(self):
        info = cap.info_pod(pod_json(), "/sys/fs/cgroup/x/pod.slice/cpu.stat")
        self.assertEqual(info["cgroup"], "/sys/fs/cgroup/x/pod.slice")
        self.assertEqual((info["servicio"], info["nodo"], info["uid"], info["qos"]), ("user", "tesis-worker", "u-1", "Burstable"))
        self.assertEqual(info["limite_cpu_milinucleos"], 1000)


class Archivos(unittest.TestCase):
    def test_gzip_determinista_y_huella(self):
        with tempfile.TemporaryDirectory() as d:
            a = cap.guardar(Path(d) / "x" / "a.json.gz", b'{"a":1}', d)
            b = cap.guardar(Path(d) / "x" / "b.json.gz", b'{"a":1}', d)
            self.assertEqual(a["sha256"], b["sha256"])
            self.assertEqual(a["archivo"], "x/a.json.gz")
            self.assertEqual(cap.sha256_archivo(Path(d) / "x" / "a.json.gz"), a["sha256"])
            self.assertEqual(gzip.decompress((Path(d) / "x" / "a.json.gz").read_bytes()), b'{"a":1}')

    def test_volcado_de_manifiestos(self):
        llamadas = []

        def ejecutar(args):
            llamadas.append(args)
            if args[:2] == ["get", "nodes"]:
                return json.dumps({"items": [{"kind": "Node", "metadata": {"name": "n1"}}]})
            return json.dumps({"items": [{"kind": "Deployment", "metadata": {"name": "user"}}, {"kind": "Pod", "metadata": {"name": "user-1"}}]})

        with tempfile.TemporaryDirectory() as d:
            meta = cap.volcar_manifiestos(["ss-x"], Path(d) / "v" / "m.json.gz", d, ["horizontalpodautoscalers"], ejecutar, reloj=lambda: 5.0)
            datos = json.loads(gzip.decompress((Path(d) / meta["archivo"]).read_bytes()))
        self.assertEqual([o["kind"] for o in datos["items"]], ["Deployment", "Pod", "Node"])
        self.assertEqual(llamadas[0], ["-n", "ss-x", "get", "deployments,pods,horizontalpodautoscalers", "-o", "json"])
        self.assertEqual(meta["recursos"][-1], "nodes")
        self.assertEqual(meta["t_inicio"], 5.0)

    def test_recursos_de_autoescalado_presentes(self):
        nombres = "pods\nhorizontalpodautoscalers.autoscaling\nscaledobjects.keda.sh\n"
        self.assertEqual(cap.recursos_autoescalado(lambda a: nombres), ["horizontalpodautoscalers.autoscaling", "scaledobjects.keda.sh"])


class Anfitrion(unittest.TestCase):
    def test_estado_desde_una_raiz_falsa(self):
        with tempfile.TemporaryDirectory() as d:
            r = Path(d)
            for rel, texto in {
                "proc/sys/kernel/perf_event_paranoid": "-1", "proc/sys/vm/swappiness": "1", "proc/sys/kernel/nmi_watchdog": "0",
                "proc/sys/kernel/osrelease": "7.2.3", "proc/cpuinfo": "processor: 0\nmodel name\t: CPU X @ 2.60GHz\n",
                "sys/devices/system/cpu/intel_pstate/no_turbo": "1", "sys/devices/system/cpu/cpu0/cpufreq/scaling_governor": "powersave",
                "sys/devices/system/cpu/cpu0/cpufreq/energy_performance_preference": "performance",
                "sys/fs/cgroup/system.slice/docker-abc.scope/cpuset.cpus": "1-4,7-10",
                "sys/fs/cgroup/system.slice/docker-abc.scope/cpuset.cpus.effective": "1-4,7-10",
            }.items():
                (r / rel).parent.mkdir(parents=True, exist_ok=True)
                (r / rel).write_text(texto + "\n")
            e = cap.estado_anfitrion(d, {"tesis-worker": "abc"}, perfil_energia=lambda: "performance")
            filas = pre.informativas(d)
        self.assertEqual((e["perf_event_paranoid"], e["swappiness"], e["nmi_watchdog"], e["no_turbo"]), (-1, 1, 0, 1))
        self.assertEqual((e["kernel"], e["modelo"]), ("7.2.3", "CPU X @ 2.60GHz"))
        self.assertEqual(e["cpuset_nodos"]["tesis-worker"], {"cpus": "1-4,7-10", "efectivo": "1-4,7-10"})
        self.assertEqual((e["gobernador"], e["epp"], e["perfil_energia"]), (["powersave"], ["performance"], "performance"))
        self.assertEqual({f["nombre"]: f["valor"] for f in filas}, {"nmi_watchdog": 0, "kernel": "7.2.3", "modelo": "CPU X @ 2.60GHz"})
        self.assertTrue(all(f["ok"] for f in filas))


def instantanea(t, usage, periods, rapl):
    stat = dict(cap.parse_cpu_stat_completo(CPU_STAT), usage_usec=usage, nr_periods=periods)
    return {"t": t, "t_end_read": t + 0.001, "cpu_stat": {"ss-x/user-1": stat}, "nodes_cpu_stat": {"tesis-worker": {"usage_usec": usage * 3}},
            "rapl": {"package": rapl, "core": rapl // 2, "range": {"package": 262143328850, "core": 262143328850, "_ilegibles": ["uncore"]}}}


def perf_lectura(t, instr):
    return {"t": t, "pods": {"ss-x/user-1": {"servicio": "user", "instructions": instr, "cycles": 2 * instr, "ref_cycles": instr,
                                             "razon_programado_min": 1.0, "crudos": {"instructions": instr, "cycles": 2 * instr, "ref_cycles": instr},
                                             "time_enabled": t * 1e9, "time_running": t * 1e9}}}


def mem_lectura(t, current):
    return {"t": t, "pods": {"ss-x/user-1": {"servicio": "user", "current": current, "swap_current": 0, "stat": {"pgfault": 1}, "events": {},
                                             "psi_some_us": 0, "psi_full_us": 0}},
            "nodos": {"tesis-worker": {"current": 10 * current}}, "host": {"mem_available": 5 << 30}}


class LecturasVentana(unittest.TestCase):
    def setUp(self):
        info = cap.info_pod(pod_json(), "/cg/pod/cpu.stat")
        self.lecturas = cap.lecturas_ventana(instantanea(10, 1000, 5, 100), instantanea(70, 9000, 605, 900), perf_lectura(10, 50), perf_lectura(70, 950),
                                             mem_lectura(10, 1 << 20), mem_lectura(70, 2 << 20), {"ss-x/user-1": info},
                                             {"ss-x/user-1": [[15.0, 1 << 20], [20.0, 3 << 19]]})

    def test_bordes_por_pod(self):
        pod = self.lecturas["pods"]["ss-x/user-1"]
        self.assertEqual((pod["cpu"]["inicio"]["nr_periods"], pod["cpu"]["fin"]["nr_periods"]), (5, 605))
        self.assertEqual(pod["perf"]["fin"]["crudos"]["ref_cycles"], 950)
        self.assertEqual(pod["memoria"]["fin"]["current"], 2 << 20)
        self.assertNotIn("servicio", pod["memoria"]["inicio"])
        self.assertEqual(len(pod["memoria"]["muestras_current"]), 2)
        self.assertEqual((pod["nodo"], pod["uid"], pod["cgroup"], pod["limite_cpu_milinucleos"]), ("tesis-worker", "u-1", "/cg/pod", 1000))

    def test_rapl_en_los_dos_bordes_con_rango(self):
        rapl = self.lecturas["rapl"]
        self.assertEqual(rapl["energy_uj"], {"inicio": {"package": 100, "core": 50}, "fin": {"package": 900, "core": 450}})
        self.assertEqual(rapl["max_energy_range_uj"]["package"], 262143328850)
        self.assertEqual(rapl["ilegibles"], ["uncore"])
        self.assertEqual(self.lecturas["nodos"]["tesis-worker"]["cpu"]["fin"]["usage_usec"], 27000)

    def test_completa_si_hay_todo(self):
        fila = {"lecturas": self.lecturas, "tracing": False, "generator_log_sha256": "x", "generator": {"keys": {"spec": {}}},
                "manifiestos": {"apertura": {"archivo": "a", "sha256": "1"}, "cierre": {"archivo": "b", "sha256": "2"}}}
        self.assertEqual(cap.completitud_ventana(fila), [])
        del fila["manifiestos"]["cierre"]
        fila["lecturas"]["pods"]["ss-x/user-1"]["cpu"]["inicio"].pop("nr_periods")
        faltan = cap.completitud_ventana(fila)
        self.assertIn("manifiestos.cierre", faltan)
        self.assertIn("ss-x/user-1: cpu.nr_periods.inicio", faltan)

    def test_una_fila_antigua_no_tiene_lecturas(self):
        self.assertEqual(cap.completitud_ventana({"counters": {}}), ["lecturas"])

    def test_muestras_de_memoria(self):
        with tempfile.TemporaryDirectory() as d:
            (Path(d) / "memory.current").write_text("4096\n")
            out = cap.muestrear_memoria({"ss-x/a": {"cgroup": d}, "ss-x/b": {"cgroup": str(Path(d) / "no")}}, reloj=lambda: 3.0)
        self.assertEqual(out, {"ss-x/a": [3.0, 4096]})


class Perf(unittest.TestCase):
    def test_lectura_con_crudos_y_tiempos(self):
        cont = cp.ContadoresCgroup("/x", cpus=[0, 1], eventos=("cycles", "instructions", "ref_cycles"))
        cont.lideres = [10, 11]
        lecturas = {10: struct.pack("6Q", 3, 1000, 1000, 100, 50, 40), 11: struct.pack("6Q", 3, 1000, 500, 10, 5, 4)}
        with mock.patch.object(cp.os, "read", lambda fd, n: lecturas[fd]):
            r = cont.leer()
        self.assertEqual(r["crudos"], {"cycles": 110, "instructions": 55, "ref_cycles": 44})
        self.assertEqual((r["time_enabled"], r["time_running"]), (2000, 1500))
        self.assertEqual(r["instructions"], 60)  # 50 + 5 escalado por 1000/500
        self.assertEqual(r["razon_programado_min"], 0.5)


class Claves(unittest.TestCase):
    CATALOGO = [{"id": f"p{i}", "price": p} for i, p in enumerate((10, 20, 30, 45, 99, 120))]

    def test_por_omision_el_viaje_determinista(self):
        items, cuentas, r = g.asignar_claves(None, 6, self.CATALOGO, 4, "p0")
        self.assertEqual(items, ["p0"] * 6)
        self.assertEqual(cuentas, [0, 1, 2, 3, 0, 1])
        self.assertEqual((r["productos_distintos"], r["cuentas_distintas"]), (1, 4))

    def test_zipf_reproducible_e_independiente_del_orden_del_catalogo(self):
        spec = {"productos": {"distribucion": "zipf", "s": 1.0}, "cuentas": {"distribucion": "zipf", "s": 1.0}, "semilla": 9}
        a = g.asignar_claves(spec, 2000, self.CATALOGO, 40, "p0")
        b = g.asignar_claves(spec, 2000, list(reversed(self.CATALOGO)), 40, "p0")
        self.assertEqual(a[0], b[0])
        self.assertEqual(a[2]["asignacion_sha256"], b[2]["asignacion_sha256"])
        self.assertEqual(a[2]["productos_disponibles"], 4)  # precio menor que 50
        self.assertTrue(set(a[0]) <= {"p0", "p1", "p2", "p3"})
        frec = sorted(a[2]["frecuencias_productos"].values(), reverse=True)
        self.assertGreater(frec[0], 1.5 * frec[-1])
        otra = g.asignar_claves(dict(spec, semilla=10), 2000, self.CATALOGO, 40, "p0")
        self.assertNotEqual(otra[2]["asignacion_sha256"], a[2]["asignacion_sha256"])

    def test_distribucion_desconocida(self):
        with self.assertRaises(ValueError):
            g.asignar_claves({"productos": {"distribucion": "pareto"}}, 3, self.CATALOGO, 4, "p0")


class Censo(unittest.TestCase):
    def test_volcado_crudo_con_huella_estable(self):
        with tempfile.TemporaryDirectory() as d:
            a = censo.guardar_volcado(b'{"data": []}', Path(d) / "c" / "a-jaeger.json.gz", d)
            b = censo.guardar_volcado(b'{"data": []}', Path(d) / "c" / "b-jaeger.json.gz", d)
            self.assertEqual(a["sha256_trazas"], b["sha256_trazas"])
            self.assertEqual(a["archivo_trazas"], "c/a-jaeger.json.gz")
        self.assertEqual(censo.consulta_url(1, 2, limite=7, base="B"), "B/api/traces?service=front-end&start=1&end=2&limit=7")
        self.assertEqual(censo._bordes_us({"utc_open": "1970-01-01T00:00:01.5Z", "utc_close": "1970-01-01T00:00:02Z"}), [1_500_000, 2_000_000])
        self.assertIsNone(censo._bordes_us(None))

    def test_completitud_del_censo(self):
        paso = {"consulta": "q", "limite": 5000, "inicio_us": 1, "fin_us": 2, "archivo_trazas": "t.json.gz", "sha256_trazas": "s"}
        self.assertEqual(cap.completitud_censo(paso), [])
        self.assertEqual(cap.completitud_censo({"truncado": False}), list(cap.CAMPOS_CENSO))
        self.assertTrue(any("Jaeger" in f for f in cap.completitud_censo(dict(paso, jaeger_estable=False))))

    def test_reinicios_de_jaeger(self):
        pods = {"items": [{"metadata": {"name": "jaeger-1"}, "status": {"containerStatuses": [{"restartCount": 20}]}}]}
        r = censo.reinicios_jaeger(lambda cmd: json.dumps(pods))
        self.assertEqual(r, {"jaeger-1": 20})
        self.assertTrue(censo.jaeger_estable(r, {"jaeger-1": 20}))
        self.assertFalse(censo.jaeger_estable(r, {"jaeger-1": 21}))
        self.assertIsNone(censo.jaeger_estable(None, r))


class Plan(unittest.TestCase):
    def test_silencio_del_censo_debe_ser_sin_carga(self):
        plan = {"copias": {"ss-x": {"nodeport": 1}}, "brazos": {"A": {"copia": "ss-x"}},
                "niveles": [{"nombre": "L5", "tasa": 5}, {"nombre": "S0", "sin_carga": True}],
                "pasos": [{"id": "censo", "tipo": "censo", "copia": "ss-x", "silencio": "S0"}]}
        self.assertEqual(c.validar_plan(plan), [])
        plan["pasos"][0]["silencio"] = "L5"
        self.assertTrue(any("silencio" in e for e in c.validar_plan(plan)))

    def test_planes_versionados_siguen_validando(self):
        for ruta in sorted((AQUI / "campana").glob("*.json")):
            plan = json.loads(ruta.read_text())
            if "brazos" not in plan:
                continue  # planes de campana3 (e0-campana3.json), con su propio arnés
            self.assertEqual(c.validar_plan(plan), [], ruta.name)


@unittest.skipUnless(RECORTE.is_dir(), "falta el recorte de la captura real")
class RecorteReal(unittest.TestCase):
    """Recorte de la captura real de `campana/censo-captura.json` (documentacion/mejora/entorno/captura.md)."""

    def setUp(self):
        self.registro = json.loads((RECORTE / "censo-captura.json").read_text())

    def test_registro_recortado_completo(self):
        r = cap.completitud(self.registro, RECORTE)
        self.assertEqual(r["meta"], [])
        self.assertTrue(r["ventanas"])
        for sid, faltan in r["ventanas"].items():
            self.assertEqual(faltan, [], sid)
        self.assertEqual(r["censos"], {"censo": []})

    def test_silencio_trazado_y_ventana_sin_trazado(self):
        pasos = self.registro["steps"]
        silencio = pasos["censo-silencio"]["attempts"][-1]
        self.assertTrue(silencio["tracing"])
        self.assertTrue(silencio["idle_level"])
        self.assertFalse(pasos["v-L5"]["attempts"][-1]["tracing"])
        self.assertEqual(pasos["censo"]["silencio"], "censo-silencio")

    def test_analisis_campana3_lee_las_filas(self):
        from entorno import analisis_campana3 as a3

        fila = self.registro["steps"]["v-L5"]["attempts"][-1]
        m = a3.window_metrics(fila)
        self.assertGreater(m["cpu_namespace"], 0)
        self.assertIsNotNone(m["cpu_front_end"])


if __name__ == "__main__":
    unittest.main()
