"""Instrucciones y ciclos por cgroup con perf_event_open (ctypes, sin perf ni DaemonSet en el clúster).

    python3 plataforma/entorno/contadores_perf.py --ns ss-x --segundos 30

Para cada cgroup de pod y cada CPU se abre un grupo de contadores de hardware en modo cgroup
(`PERF_FLAG_PID_CGROUP`, con el descriptor del directorio del cgroup en lugar de un pid): ciclos
como líder, instrucciones y, si se pide, ciclos de referencia como miembros. Se leen en los
bordes de la ventana, igual que `cpu.stat`, y la diferencia da instrucciones y ciclos del pod
en la ventana. Dividido por los pedidos de la ventana da instrucciones por pedido, una medida de
trabajo casi independiente de la frecuencia; ciclos entre instrucciones da el CPI.

Requisitos y límites, comprobados en el i7-9750H el 2026-11-14:

- `kernel.perf_event_paranoid` debe valer 0 o menos (el modo cgroup es por CPU, de sistema).
  Con -1 no hace falta ninguna capacidad. El ajuste no sobrevive a un reinicio.
- El modo cgroup cuenta las tareas del cgroup y de sus descendientes (los contenedores del pod).
- Los cgroups se abren desde el anfitrión, en
  `/sys/fs/cgroup/system.slice/docker-<nodo>.scope/kubelet.slice/…`; dentro de los nodos kind no
  hace falta nada.
- Ciclos e instrucciones van en contadores fijos de Skylake, y solo se programan los eventos del
  cgroup que corre en cada CPU; aun así se lee `time_enabled`/`time_running` y se escala si hubo
  multiplexado, y la razón mínima se informa.
- Un pod que se reinicia cambia de cgroup: hay que reabrir sus contadores (el arnés lo hace al
  refrescar los pods). Los contadores de un cgroup borrado dejan de avanzar.
- El costo es un cambio de contexto de PMU en cada cambio de cgroup en la CPU; es el mismo en
  todos los brazos y se declara.
- Descriptores: CPU × eventos × pods (12 × 2 × 14 = 336 para una copia de Sock Shop).

Validación en vivo (2026-11-14, copia ss-x a 20 viajes/s, 20 s, nodos confinados a 1-4,7-10,
turbo activo): 88,2·10⁹ ciclos y 46,3·10⁹ instrucciones para 24,9 s de CPU de los pods según
`cpu.stat`. Los ciclos por µs de CPU dan 3,55 GHz efectivos y los ciclos de referencia 2,72 GHz
(nominal 2,6 GHz), con razón de programación 1,0 en todos los grupos: los contadores siguen a
`cpu.stat` y no hubo multiplexado. Que los ciclos de referencia queden un 4 % por encima del
nominal es la diferencia entre la contabilidad de la PMU y la del planificador; no se corrige.
"""

import argparse
import ctypes
import json
import os
import struct
import subprocess
import sys
import time
from pathlib import Path

SYS_PERF_EVENT_OPEN = 298  # x86_64
PERF_TYPE_HARDWARE = 0
EVENTOS = {"cycles": 0, "instructions": 1, "ref_cycles": 9}
PERF_FORMAT_TOTAL_TIME_ENABLED = 1
PERF_FORMAT_TOTAL_TIME_RUNNING = 2
PERF_FORMAT_GROUP = 8
PERF_FLAG_PID_CGROUP = 1 << 2
PERF_FLAG_FD_CLOEXEC = 1 << 3
PERF_ATTR_SIZE_VER1 = 72
BIT_EXCLUDE_HV = 1 << 6
FORMATO = PERF_FORMAT_GROUP | PERF_FORMAT_TOTAL_TIME_ENABLED | PERF_FORMAT_TOTAL_TIME_RUNNING


class PerfEventAttr(ctypes.Structure):
    """Los primeros 72 bytes de struct perf_event_attr (PERF_ATTR_SIZE_VER1)."""

    _fields_ = [
        ("type", ctypes.c_uint32),
        ("size", ctypes.c_uint32),
        ("config", ctypes.c_uint64),
        ("sample_period", ctypes.c_uint64),
        ("sample_type", ctypes.c_uint64),
        ("read_format", ctypes.c_uint64),
        ("flags", ctypes.c_uint64),
        ("wakeup_events", ctypes.c_uint32),
        ("bp_type", ctypes.c_uint32),
        ("config1", ctypes.c_uint64),
        ("config2", ctypes.c_uint64),
    ]


def atributo(evento):
    attr = PerfEventAttr()
    attr.type = PERF_TYPE_HARDWARE
    attr.size = PERF_ATTR_SIZE_VER1
    attr.config = EVENTOS[evento]
    attr.read_format = FORMATO
    attr.flags = BIT_EXCLUDE_HV
    return attr


_libc = None


def _syscall():
    global _libc
    if _libc is None:
        _libc = ctypes.CDLL(None, use_errno=True)
        _libc.syscall.restype = ctypes.c_long
    return _libc.syscall


def perf_event_open(attr, pid, cpu, group_fd, flags):
    fd = _syscall()(ctypes.c_long(SYS_PERF_EVENT_OPEN), ctypes.byref(attr), ctypes.c_int(pid),
                    ctypes.c_int(cpu), ctypes.c_int(group_fd), ctypes.c_ulong(flags))
    if fd < 0:
        err = ctypes.get_errno()
        raise OSError(err, f"perf_event_open: {os.strerror(err)}")
    return fd


def parse_grupo(buf, n):
    """(time_enabled, time_running, [valores]) de una lectura con PERF_FORMAT_GROUP."""
    nr, enabled, running = struct.unpack_from("QQQ", buf, 0)
    if nr != n:
        raise ValueError(f"el grupo trae {nr} valores y se esperaban {n}")
    return enabled, running, list(struct.unpack_from(f"{n}Q", buf, 24))


def escalar(valor, enabled, running):
    """Valor estimado si el grupo no estuvo programado todo el tiempo."""
    if running == 0:
        return 0
    if running >= enabled:
        return valor
    return int(round(valor * enabled / running))


def cpus_en_linea(root="/"):
    texto = (Path(root) / "sys/devices/system/cpu/online").read_text().strip()
    out = []
    for parte in texto.split(","):
        a, _, b = parte.partition("-")
        out.extend(range(int(a), int(b or a) + 1))
    return out


class ContadoresCgroup:
    """Un grupo de eventos por CPU sobre un directorio de cgroup v2."""

    def __init__(self, ruta, cpus=None, eventos=("cycles", "instructions")):
        self.ruta = str(ruta)
        self.cpus = list(cpus) if cpus is not None else cpus_en_linea()
        self.eventos = tuple(eventos)
        self.lideres = []
        self.fds = []

    def abrir(self):
        dfd = os.open(self.ruta, os.O_RDONLY | os.O_DIRECTORY | os.O_CLOEXEC)
        try:
            for cpu in self.cpus:
                lider = perf_event_open(atributo(self.eventos[0]), dfd, cpu, -1, PERF_FLAG_PID_CGROUP | PERF_FLAG_FD_CLOEXEC)
                self.lideres.append(lider)
                self.fds.append(lider)
                for evento in self.eventos[1:]:
                    self.fds.append(perf_event_open(atributo(evento), dfd, cpu, lider, PERF_FLAG_PID_CGROUP | PERF_FLAG_FD_CLOEXEC))
        except OSError:
            self.cerrar()
            raise
        finally:
            os.close(dfd)
        return self

    def leer(self):
        """Suma sobre las CPU, escalada por grupo; con la razón mínima running/enabled.

        Además de los valores escalados (claves con el nombre del evento) devuelve los crudos
        (`crudos`, sin escalar) y `time_enabled` y `time_running` sumados sobre las CPU (ns), que
        son lo que permite comprobar el multiplexado a partir de las lecturas de los bordes.
        """
        totales = dict.fromkeys(self.eventos, 0)
        crudos = dict.fromkeys(self.eventos, 0)
        habilitado = corriendo = 0
        razon = 1.0
        for lider in self.lideres:
            enabled, running, valores = parse_grupo(os.read(lider, 24 + 8 * len(self.eventos)), len(self.eventos))
            if enabled:
                razon = min(razon, running / enabled)
            habilitado += enabled
            corriendo += running
            for evento, valor in zip(self.eventos, valores):
                totales[evento] += escalar(valor, enabled, running)
                crudos[evento] += valor
        totales["razon_programado_min"] = round(razon, 6)
        totales["crudos"] = crudos
        totales["time_enabled"] = habilitado
        totales["time_running"] = corriendo
        return totales

    def cerrar(self):
        for fd in self.fds:
            try:
                os.close(fd)
            except OSError:
                pass
        self.fds, self.lideres = [], []

    def __enter__(self):
        return self.abrir()

    def __exit__(self, *exc):
        self.cerrar()


class ContadoresPods:
    """Contadores de un conjunto de pods: {pod: {"servicio", "ruta"}} -> lecturas por pod."""

    def __init__(self, pods, cpus=None, eventos=("cycles", "instructions")):
        self.cpus, self.eventos = cpus, eventos
        self.abiertos = {}
        self.servicios = {}
        self.actualizar(pods)

    def actualizar(self, pods):
        """Abre los pods nuevos y cierra los que ya no están (reinicio, otro brazo)."""
        for nombre in list(self.abiertos):
            if nombre not in pods or str(pods[nombre]["ruta"]) != self.abiertos[nombre].ruta:
                self.abiertos.pop(nombre).cerrar()
                self.servicios.pop(nombre, None)
        for nombre, info in pods.items():
            if nombre not in self.abiertos:
                self.abiertos[nombre] = ContadoresCgroup(info["ruta"], self.cpus, self.eventos).abrir()
                self.servicios[nombre] = info.get("servicio")

    def leer(self):
        return {"t": time.time(), "pods": {n: {"servicio": self.servicios[n], **c.leer()} for n, c in self.abiertos.items()}}

    def cerrar(self):
        for c in self.abiertos.values():
            c.cerrar()
        self.abiertos = {}

    def __enter__(self):
        return self

    def __exit__(self, *exc):
        self.cerrar()


def delta(antes, despues, eventos=("cycles", "instructions")):
    """Diferencias por servicio y total entre dos lecturas; los pods que faltan se listan."""
    out = {"por_servicio": {}, "total": dict.fromkeys(eventos, 0), "faltan": [], "razon_programado_min": 1.0}
    for pod, a in antes["pods"].items():
        b = despues["pods"].get(pod)
        if b is None:
            out["faltan"].append(pod)
            continue
        fila = out["por_servicio"].setdefault(a["servicio"], dict.fromkeys(eventos, 0))
        for evento in eventos:
            d = b[evento] - a[evento]
            fila[evento] += d
            out["total"][evento] += d
        out["razon_programado_min"] = min(out["razon_programado_min"], b["razon_programado_min"])
    for fila in list(out["por_servicio"].values()) + [out["total"]]:
        if fila.get("instructions"):
            fila["cpi"] = fila["cycles"] / fila["instructions"]
    out["duracion_s"] = despues["t"] - antes["t"]
    return out


def por_pedido(d, pedidos):
    """Instrucciones y ciclos por pedido del total y de cada servicio."""
    if not pedidos:
        return None
    filas = {"_total": d["total"], **d["por_servicio"]}
    return {k: {e: v / pedidos for e, v in fila.items() if e in ("cycles", "instructions", "ref_cycles")} for k, fila in filas.items()}


def pods_de_ns(ns, ids_nodos):
    """{pod: {"servicio", "ruta"}} con el directorio del cgroup de cada pod en marcha."""
    if __package__ and "." in __package__:
        from .lectores_host import find_pod_cgroup
    else:
        sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
        from entorno.lectores_host import find_pod_cgroup

    datos = json.loads(subprocess.run(["kubectl", "-n", ns, "get", "pods", "-o", "json"], capture_output=True, text=True, check=True).stdout)
    out = {}
    for pod in datos["items"]:
        if pod["status"].get("phase") != "Running" or pod["metadata"].get("deletionTimestamp"):
            continue
        ruta = find_pod_cgroup(ids_nodos[pod["spec"]["nodeName"]], pod["metadata"]["uid"])
        if ruta is not None:
            out[pod["metadata"]["name"]] = {"servicio": pod["metadata"]["labels"].get("name"), "ruta": ruta.parent}
    return out


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--ns", required=True)
    parser.add_argument("--segundos", type=float, default=10)
    parser.add_argument("--ref-cycles", action="store_true")
    args = parser.parse_args(argv)
    if __package__ and "." in __package__:
        from .lectores_host import read_cpu_stat
    else:
        sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
        from entorno.lectores_host import read_cpu_stat
    nodos = ("tesis-control-plane", "tesis-worker", "tesis-worker2")
    ids = {n: subprocess.run(["docker", "inspect", "-f", "{{.Id}}", n], capture_output=True, text=True, check=True).stdout.strip() for n in nodos}
    pods = pods_de_ns(args.ns, ids)
    eventos = ("cycles", "instructions", "ref_cycles") if args.ref_cycles else ("cycles", "instructions")
    with ContadoresPods(pods, eventos=eventos) as cont:
        cpu0 = {n: read_cpu_stat(Path(i["ruta"]) / "cpu.stat")["usage_usec"] for n, i in pods.items()}
        a = cont.leer()
        time.sleep(args.segundos)
        b = cont.leer()
        cpu1 = {n: read_cpu_stat(Path(i["ruta"]) / "cpu.stat")["usage_usec"] for n, i in pods.items()}
    d = delta(a, b, eventos)
    usec = sum(cpu1[n] - cpu0[n] for n in pods)
    d["cpu_s"] = usec / 1e6
    d["ghz_efectivos"] = d["total"]["cycles"] / usec / 1000 if usec else None
    print(json.dumps(d, indent=1))
    return 0


if __name__ == "__main__":
    sys.exit(main())
