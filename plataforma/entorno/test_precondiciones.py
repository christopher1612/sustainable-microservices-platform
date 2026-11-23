import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from entorno import precondiciones as pc

CAMPANA = pc.PERFILES["campana"]


def anfitrion(raiz, paranoid=-1, swappiness=1, epp="performance", no_turbo=1, temp=55000, bateria="Full",
              disponible_kb=8_000_000, psi="0.00", rapl=True):
    r = Path(raiz)

    def w(rel, texto):
        p = r / rel
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_text(texto)

    w("proc/sys/kernel/perf_event_paranoid", f"{paranoid}\n")
    w("proc/sys/vm/swappiness", f"{swappiness}\n")
    w("proc/meminfo", f"MemAvailable: {disponible_kb} kB\n")
    w("proc/vmstat", "pswpin 10\npswpout 20\n")
    w("proc/pressure/memory", f"some avg10=0.00 avg60={psi} avg300=0.00 total=1\nfull avg10=0.00 avg60=0.00 avg300=0.00 total=1\n")
    for cpu in range(2):
        w(f"sys/devices/system/cpu/cpu{cpu}/cpufreq/scaling_governor", "performance\n")
        w(f"sys/devices/system/cpu/cpu{cpu}/cpufreq/energy_performance_preference", f"{epp}\n")
        w(f"sys/devices/system/cpu/cpu{cpu}/cpufreq/scaling_cur_freq", "2600000\n")
    w("sys/devices/system/cpu/intel_pstate/no_turbo", f"{no_turbo}\n")
    w("sys/class/thermal/thermal_zone0/type", "x86_pkg_temp\n")
    w("sys/class/thermal/thermal_zone0/temp", f"{temp}\n")
    w("sys/class/power_supply/BAT0/type", "Battery\n")
    w("sys/class/power_supply/BAT0/status", f"{bateria}\n")
    if rapl:
        w("sys/class/powercap/intel-rapl:0/energy_uj", "123\n")
        w("sys/class/powercap/intel-rapl:0:0/energy_uj", "45\n")


def nombres_fallidos(filas):
    return {f["nombre"] for f in filas if not f["ok"]}


class Anfitrion(unittest.TestCase):
    def test_anfitrion_en_regla(self):
        with tempfile.TemporaryDirectory() as raiz:
            anfitrion(raiz)
            filas = pc.rapl(raiz) + [pc.paranoid(CAMPANA, raiz), pc.swappiness(CAMPANA, raiz)]
            filas += pc.frecuencia(CAMPANA, raiz) + [pc.temperatura(CAMPANA, raiz), pc.bateria(CAMPANA, raiz)]
            filas += pc.intercambio(CAMPANA, {"pswpin": 10, "pswpout": 20}, {"pswpin": 11, "pswpout": 900}, 3.0, raiz)
        self.assertEqual(nombres_fallidos(filas), set())

    def test_ajustes_perdidos_tras_un_reinicio(self):
        with tempfile.TemporaryDirectory() as raiz:
            anfitrion(raiz, paranoid=2, swappiness=60, rapl=False)
            filas = pc.rapl(raiz) + [pc.paranoid(CAMPANA, raiz), pc.swappiness(CAMPANA, raiz)]
        self.assertEqual(nombres_fallidos(filas), {"rapl:intel-rapl:0", "rapl:intel-rapl:0:0", "perf_event_paranoid", "swappiness"})
        comandos = {f["nombre"]: f.get("comando") for f in filas}
        self.assertEqual(comandos["perf_event_paranoid"], "sudo sysctl kernel.perf_event_paranoid=-1")
        self.assertEqual(comandos["swappiness"], "sudo sysctl vm.swappiness=1")

    def test_frecuencia_temperatura_y_bateria(self):
        with tempfile.TemporaryDirectory() as raiz:
            anfitrion(raiz, epp="balance_performance", no_turbo=0, temp=92000, bateria="Discharging")
            filas = pc.frecuencia(CAMPANA, raiz) + [pc.temperatura(CAMPANA, raiz), pc.bateria(CAMPANA, raiz)]
            humo = pc.frecuencia(pc.PERFILES["humo"], raiz)
        self.assertEqual(nombres_fallidos(filas), {"epp", "no_turbo", "temperatura_paquete_c", "bateria"})
        self.assertEqual(nombres_fallidos(humo), set())

    def test_intercambio_activo_y_poca_memoria(self):
        with tempfile.TemporaryDirectory() as raiz:
            anfitrion(raiz, disponible_kb=2_000_000, psi="3.50")
            filas = pc.intercambio(CAMPANA, {"pswpin": 0, "pswpout": 0}, {"pswpin": 300, "pswpout": 0}, 3.0, raiz)
        self.assertEqual(nombres_fallidos(filas), {"pswpin_por_s", "psi_memoria_some_avg60", "mem_disponible_gib"})


class TemperaturaYPerfil(unittest.TestCase):
    def test_mediana_de_las_muestras(self):
        self.assertTrue(pc.temperatura(CAMPANA, muestras=[95.0, 60.0, 62.0, None, 61.0])["ok"])
        self.assertFalse(pc.temperatura(CAMPANA, muestras=[95.0, 92.0, 62.0])["ok"])
        self.assertEqual(pc.temperatura(CAMPANA, muestras=[None])["valor"], None)

    def test_perfil_ajustado(self):
        p, nombre = pc.perfil_de({"base": "humo", "temp_max_c": 97})
        self.assertEqual((p["temp_max_c"], p["swappiness_max"], nombre), (97, 10, "humo ajustado"))
        self.assertEqual(pc.PERFILES["humo"]["temp_max_c"], 85.0)


class Procesos(unittest.TestCase):
    def test_parse_stat_con_espacios_en_el_nombre(self):
        texto = "123 (Web Content) S 1 2 3 4 5 6 7 8 9 10 250 50 0 0 20 0 1 0 100 0 0"
        self.assertEqual(pc.parse_stat_proceso(texto), ("Web Content", 300))

    def test_ajenos_excluye_cluster_y_arnes(self):
        antes = {1: ("navegador", 0, "0::/user.slice"), 2: ("java", 0, "0::/system.slice/docker-abc.scope/kubelet.slice"),
                 3: ("arnes", 0, "0::/user.slice"), 4: ("editor", 0, "0::/user.slice")}
        despues = {1: ("navegador", 300, "0::/user.slice"), 2: ("java", 900, "0::/system.slice/docker-abc.scope/kubelet.slice"),
                   3: ("arnes", 900, "0::/user.slice"), 4: ("editor", 3, "0::/user.slice"), 5: ("nuevo", 999, "0::/")}
        fila = pc.ajenos(CAMPANA, antes, despues, 3.0, ids_nodos=["abc"], excluir={3}, hz=100)
        self.assertFalse(fila["ok"])
        self.assertEqual(fila["valor"]["mayores"], [{"pid": 1, "comm": "navegador", "nucleos": 1.0}])
        self.assertIn("navegador(1)", fila["mensaje"])
        tranquilo = pc.ajenos(CAMPANA, antes, {**despues, 1: ("navegador", 30, "0::/user.slice")}, 3.0, ["abc"], {3}, hz=100)
        self.assertTrue(tranquilo["ok"])


class Conjunto(unittest.TestCase):
    def test_exigir_falla_con_mensaje_claro(self):
        with tempfile.TemporaryDirectory() as raiz:
            anfitrion(raiz, paranoid=2)
            (Path(raiz) / "proc/1").mkdir()
            with self.assertRaises(pc.PrecondicionFallida) as ctx:
                pc.exigir("campana", segundos=0.01, root=raiz)
        texto = str(ctx.exception)
        self.assertIn("perf_event_paranoid", texto)
        self.assertIn("comando: sudo sysctl kernel.perf_event_paranoid=-1", texto)

    def test_comprobar_en_regla(self):
        with tempfile.TemporaryDirectory() as raiz:
            anfitrion(raiz)
            resultado = pc.comprobar("campana", segundos=0.01, root=raiz)
        self.assertTrue(resultado["ok"], pc.mensaje(resultado))


if __name__ == "__main__":
    unittest.main()
