"""Lo que el arnés guarda por ventana y por censo para el motor de diagnóstico, y su comprobación.

    python3 plataforma/entorno/captura.py comprobar --registro R.json   # qué falta en un registro

El arnés (`campana.py`) guardaba diferencias por servicio; la recolección (`plataforma recolectar
arnes`) necesita lecturas en los dos bordes de cada ventana y el contexto con que se tomaron. Este
módulo reúne las piezas puras de esa captura y una comprobación de completitud:

- `lecturas_ventana`: por pod, `cpu.stat` completo (`usage_usec`, `user_usec`, `system_usec`,
  `nr_periods`, `nr_throttled`, `throttled_usec`, …), memoria (`memory.current`, `memory.stat`,
  `memory.events`, PSI) e instrucciones, ciclos y ciclos de referencia (escalados y crudos, con
  `time_enabled` y `time_running`) en la apertura y en el cierre, las muestras de `memory.current`
  dentro de la ventana, y el nodo, el uid, el cgroup, la clase QoS y el límite de CPU de cada pod;
  por nodo kind, su `cpu.stat` y su memoria; RAPL con `energy_uj` en los dos bordes y
  `max_energy_range_uj` por dominio;
- `volcar_manifiestos`: `kubectl get deploy,pods[,hpa,scaledobjects,vpa] -o json` de cada copia y
  `kubectl get nodes -o json`, en un solo documento `List`, comprimido de forma determinista y con
  su SHA-256;
- `estado_anfitrion`: `perf_event_paranoid`, `swappiness`, `nmi_watchdog`, núcleo, modelo de CPU,
  SMT, turbo, gobernador, EPP, perfil de plataforma y de energía, frecuencias límite y el cpuset
  aplicado a cada nodo kind y al arnés;
- `completitud`: lo que falta en un registro para cada ventana, censo y cabecera.

Las rutas de los archivos que acompañan al registro (volcados, trazas) se guardan relativas al
directorio del registro, para que la captura se pueda mover entera.
"""

import argparse
import gzip
import hashlib
import json
import os
import subprocess
import sys
import time
from pathlib import Path

VERSION_LECTURAS = 1
RECURSOS_AUTOESCALADO = ("horizontalpodautoscalers", "scaledobjects", "verticalpodautoscalers")


# Lectores puros -------------------------------------------------------------------------------

def parse_cpu_stat_completo(texto):
    """Todas las claves enteras de un `cpu.stat` (cgroup v2)."""
    out = {}
    for linea in texto.splitlines():
        partes = linea.split()
        if len(partes) == 2:
            try:
                out[partes[0]] = int(partes[1])
            except ValueError:
                continue
    return out


def leer_cpu_stat(ruta):
    return parse_cpu_stat_completo(Path(ruta).read_text())


def milinucleos(valor):
    """«300m» → 300, «1» → 1000; None si no hay valor o no se entiende."""
    if valor in (None, ""):
        return None
    texto = str(valor).strip()
    try:
        return int(texto[:-1]) if texto.endswith("m") else int(round(float(texto) * 1000))
    except ValueError:
        return None


def recursos_pod(pod):
    """(límite de CPU del pod en milinúcleos o None, {contenedor: resources}).

    El límite del pod es la suma de los de sus contenedores si todos lo tienen; si alguno no lo
    tiene, el pod no tiene cuota de CPU (None), como en `recoleccion/manifiestos.limite_cpu`.
    """
    contenedores = (pod.get("spec") or {}).get("containers") or []
    recursos = {c.get("name", f"c{i}"): c.get("resources") or {} for i, c in enumerate(contenedores)}
    limites = [milinucleos(((r.get("limits") or {}).get("cpu"))) for r in recursos.values()]
    limite = None if not limites or any(x is None for x in limites) else sum(limites)
    return limite, recursos


def info_pod(pod, ruta_cpu_stat):
    """Identidad de un pod para el registro: servicio, nodo, uid, cgroup, QoS, límites, imágenes."""
    limite, recursos = recursos_pod(pod)
    meta = pod.get("metadata") or {}
    return {
        "servicio": (meta.get("labels") or {}).get("name"),
        "nodo": (pod.get("spec") or {}).get("nodeName"),
        "uid": meta.get("uid"),
        "cgroup": str(Path(ruta_cpu_stat).parent) if ruta_cpu_stat else None,
        "qos": (pod.get("status") or {}).get("qosClass"),
        "limite_cpu_milinucleos": limite,
        "recursos": recursos,
        "imagenes": sorted(c.get("image") for c in (pod.get("spec") or {}).get("containers") or []),
        "ip": (pod.get("status") or {}).get("podIP"),
    }


def _texto(ruta):
    try:
        return Path(ruta).read_text().strip()
    except OSError:
        return None


def _entero(ruta):
    valor = _texto(ruta)
    try:
        return None if valor is None else int(valor)
    except ValueError:
        return None


def estado_anfitrion(root="/", ids_nodos=None, perfil_energia=None):
    """Estado del anfitrión que la observación declara (05 §5.2, `anfitrion`) y algo más.

    `perfil_energia` es una función que devuelve el perfil de power-profiles-daemon (o None); por
    omisión se pregunta a `powerprofilesctl get` y, si no está, queda None.
    """
    base = Path(root)
    cpus = sorted((base / "sys/devices/system/cpu").glob("cpu[0-9]*"))
    modelo = None
    for linea in (_texto(base / "proc/cpuinfo") or "").splitlines():
        if linea.startswith("model name"):
            modelo = linea.split(":", 1)[1].strip()
            break
    kernel = _texto(base / "proc/sys/kernel/osrelease")
    if kernel is None and str(root) == "/":
        kernel = os.uname().release
    cpuset = {}
    for nodo, ident in (ids_nodos or {}).items():
        scope = base / f"sys/fs/cgroup/system.slice/docker-{ident}.scope"
        cpuset[nodo] = {"cpus": _texto(scope / "cpuset.cpus") or "", "efectivo": _texto(scope / "cpuset.cpus.effective")}
    if perfil_energia is None:
        perfil_energia = _powerprofilesctl
    try:
        afinidad = sorted(os.sched_getaffinity(0)) if str(root) == "/" else None
    except OSError:
        afinidad = None
    return {
        "perf_event_paranoid": _entero(base / "proc/sys/kernel/perf_event_paranoid"),
        "swappiness": _entero(base / "proc/sys/vm/swappiness"),
        "nmi_watchdog": _entero(base / "proc/sys/kernel/nmi_watchdog"),
        "kernel": kernel,
        "modelo": modelo,
        "cpus_en_linea": _texto(base / "sys/devices/system/cpu/online"),
        "smt": _entero(base / "sys/devices/system/cpu/smt/active"),
        "no_turbo": _entero(base / "sys/devices/system/cpu/intel_pstate/no_turbo"),
        "gobernador": sorted({_texto(c / "cpufreq/scaling_governor") for c in cpus} - {None}),
        "epp": sorted({_texto(c / "cpufreq/energy_performance_preference") for c in cpus} - {None}),
        "frecuencia_min_khz": sorted({_entero(c / "cpufreq/scaling_min_freq") for c in cpus} - {None}),
        "frecuencia_max_khz": sorted({_entero(c / "cpufreq/scaling_max_freq") for c in cpus} - {None}),
        "perfil_plataforma": _texto(base / "sys/firmware/acpi/platform_profile"),
        "perfil_energia": perfil_energia(),
        "cpuset_nodos": cpuset,
        "afinidad_arnes": afinidad,
    }


def _powerprofilesctl():
    try:
        r = subprocess.run(["powerprofilesctl", "get"], capture_output=True, text=True, timeout=5)
    except (OSError, subprocess.SubprocessError):
        return None
    return r.stdout.strip() or None if r.returncode == 0 else None


# Archivos con huella --------------------------------------------------------------------------

def gzip_determinista(datos):
    """gzip sin fecha ni nombre: los mismos bytes dan el mismo archivo y la misma huella."""
    return gzip.compress(datos, compresslevel=6, mtime=0)


def sha256_bytes(datos):
    return hashlib.sha256(datos).hexdigest()


def guardar(ruta, datos, base=None, comprimir=None):
    """Escribe `datos` (comprimidos si la ruta termina en .gz) y devuelve {archivo, sha256, bytes}.

    La huella es la del archivo escrito; `archivo` es relativo a `base` si se da.
    """
    ruta = Path(ruta)
    if comprimir is None:
        comprimir = ruta.suffix == ".gz"
    contenido = gzip_determinista(datos) if comprimir else datos
    ruta.parent.mkdir(parents=True, exist_ok=True)
    tmp = ruta.with_name(ruta.name + ".tmp")
    tmp.write_bytes(contenido)
    tmp.replace(ruta)
    archivo = os.path.relpath(ruta, base) if base is not None else str(ruta)
    return {"archivo": Path(archivo).as_posix(), "sha256": sha256_bytes(contenido), "bytes": len(contenido), "bytes_sin_comprimir": len(datos)}


def sha256_archivo(ruta):
    h = hashlib.sha256()
    with open(ruta, "rb") as f:
        for trozo in iter(lambda: f.read(1 << 20), b""):
            h.update(trozo)
    return h.hexdigest()


# Manifiestos ----------------------------------------------------------------------------------

def _kubectl(args, timeout=60):
    return subprocess.run(["kubectl", *args], capture_output=True, text=True, check=True, timeout=timeout).stdout


def recursos_autoescalado(ejecutar=_kubectl):
    """Los tipos de autoescalado que el servidor conoce (HPA siempre; KEDA y VPA si están instalados)."""
    try:
        nombres = set(ejecutar(["api-resources", "-o", "name"]).split())
    except (subprocess.SubprocessError, OSError):
        return ["horizontalpodautoscalers"]
    out = []
    for recurso in RECURSOS_AUTOESCALADO:
        if any(n == recurso or n.startswith(recurso + ".") for n in nombres):
            out.append(next(n for n in sorted(nombres) if n == recurso or n.startswith(recurso + ".")))
    return out


def documento_manifiestos(por_ns, nodos):
    """Un `List` de Kubernetes con los objetos de cada copia y los nodos."""
    items = []
    for ns in sorted(por_ns):
        items.extend(por_ns[ns].get("items") or [])
    items.extend(nodos.get("items") or [])
    return {"apiVersion": "v1", "kind": "List", "items": items}


def volcar_manifiestos(namespaces, ruta, base=None, autoescalado=None, ejecutar=_kubectl, reloj=time.time):
    """Vuelca deploy, pods y autoescalado de cada copia y los nodos; {archivo, sha256, t, recursos, …}."""
    autoescalado = list(autoescalado if autoescalado is not None else recursos_autoescalado(ejecutar))
    recursos = ["deployments", "pods", *autoescalado]
    t0 = reloj()
    por_ns = {ns: json.loads(ejecutar(["-n", ns, "get", ",".join(recursos), "-o", "json"])) for ns in namespaces}
    nodos = json.loads(ejecutar(["get", "nodes", "-o", "json"]))
    t1 = reloj()
    datos = json.dumps(documento_manifiestos(por_ns, nodos), sort_keys=True, separators=(",", ":")).encode()
    meta = guardar(ruta, datos, base)
    meta.update({"t_inicio": round(t0, 3), "t_fin": round(t1, 3), "recursos": recursos + ["nodes"], "copias": list(namespaces)})
    return meta


# Lecturas de una ventana -------------------------------------------------------------------------

def _bordes(a, b):
    return {"inicio": a, "fin": b}


def lecturas_ventana(s0, s1, p0, p1, m0, m1, pods, muestras_memoria=None):
    """El bloque `lecturas` de una fila de ventana.

    `s0`/`s1` son las instantáneas de `campana.Cluster.snapshot` (con `cpu_stat` por pod, `nodes_cpu_stat`
    y `rapl`), `p0`/`p1` las lecturas de `ContadoresPods`, `m0`/`m1` las de `MemoriaCluster`, `pods`
    {ns/pod: info_pod} y `muestras_memoria` {ns/pod: [[t, bytes], …]}.
    """
    muestras_memoria = muestras_memoria or {}
    filas = {}
    for clave, info in sorted(pods.items()):
        cpu0 = (s0.get("cpu_stat") or {}).get(clave)
        cpu1 = (s1.get("cpu_stat") or {}).get(clave)
        mem0 = ((m0 or {}).get("pods") or {}).get(clave)
        mem1 = ((m1 or {}).get("pods") or {}).get(clave)
        perf0 = ((p0 or {}).get("pods") or {}).get(clave)
        perf1 = ((p1 or {}).get("pods") or {}).get(clave)
        filas[clave] = {
            **{k: info.get(k) for k in ("servicio", "nodo", "uid", "cgroup", "qos", "limite_cpu_milinucleos", "recursos", "imagenes")},
            "cpu": _bordes(cpu0, cpu1),
            "memoria": {**_bordes(_sin_servicio(mem0), _sin_servicio(mem1)), "muestras_current": muestras_memoria.get(clave, [])},
            "perf": None if perf0 is None and perf1 is None else _bordes(_sin_servicio(perf0), _sin_servicio(perf1)),
        }
    nodos = {}
    for nodo in sorted(set(s0.get("nodes_cpu_stat") or {}) | set(((m0 or {}).get("nodos") or {}))):
        nodos[nodo] = {
            "cpu": _bordes((s0.get("nodes_cpu_stat") or {}).get(nodo), (s1.get("nodes_cpu_stat") or {}).get(nodo)),
            "memoria": _bordes(((m0 or {}).get("nodos") or {}).get(nodo), ((m1 or {}).get("nodos") or {}).get(nodo)),
        }
    r0, r1 = s0.get("rapl") or {}, s1.get("rapl") or {}
    rango = dict(r1.get("range") or r0.get("range") or {})
    ilegibles = rango.pop("_ilegibles", [])
    rapl = {
        "energy_uj": _bordes({k: v for k, v in r0.items() if k != "range"}, {k: v for k, v in r1.items() if k != "range"}),
        "max_energy_range_uj": rango,
        "ilegibles": ilegibles,
    }
    return {
        "version": VERSION_LECTURAS,
        "t": {"inicio": s0.get("t"), "inicio_fin_lectura": s0.get("t_end_read"), "fin": s1.get("t"), "fin_fin_lectura": s1.get("t_end_read"),
              "perf": _bordes((p0 or {}).get("t"), (p1 or {}).get("t")), "memoria": _bordes((m0 or {}).get("t"), (m1 or {}).get("t"))},
        "pods": filas,
        "nodos": nodos,
        "rapl": rapl,
        "anfitrion_memoria": _bordes((m0 or {}).get("host"), (m1 or {}).get("host")),
    }


def _sin_servicio(fila):
    if fila is None:
        return None
    return {k: v for k, v in fila.items() if k != "servicio"}


def muestrear_memoria(pods, reloj=time.time):
    """{ns/pod: [t, memory.current]} de los cgroups de los pods (los que ya no existen se omiten)."""
    t = round(reloj(), 3)
    out = {}
    for clave, info in pods.items():
        cgroup = info.get("cgroup")
        if not cgroup:
            continue
        valor = _entero(Path(cgroup) / "memory.current")
        if valor is not None:
            out[clave] = [t, valor]
    return out


# Completitud ------------------------------------------------------------------------------------

CAMPOS_CPU = ("usage_usec", "nr_periods", "nr_throttled", "throttled_usec")
CAMPOS_PERF = ("instructions", "cycles", "ref_cycles", "time_enabled", "time_running")
CAMPOS_ANFITRION = ("perf_event_paranoid", "swappiness", "nmi_watchdog", "kernel", "modelo", "no_turbo", "gobernador", "epp",
                    "perfil_energia", "cpuset_nodos")
CAMPOS_CENSO = ("consulta", "limite", "inicio_us", "fin_us", "archivo_trazas", "sha256_trazas")


def _falta_bordes(bordes, campos):
    if not isinstance(bordes, dict):
        return list(campos)
    faltan = []
    for campo in campos:
        for lado in ("inicio", "fin"):
            valor = bordes.get(lado)
            if not isinstance(valor, dict) or valor.get(campo) is None:
                faltan.append(f"{campo}.{lado}")
    return faltan


def completitud_ventana(fila, registro_dir=None):
    """Campos que faltan en una fila de ventana para la recolección completa (lista vacía: nada)."""
    faltan = []
    lecturas = fila.get("lecturas")
    if not isinstance(lecturas, dict):
        return ["lecturas"]
    pods = lecturas.get("pods") or {}
    if not pods:
        faltan.append("lecturas.pods")
    for clave, pod in sorted(pods.items()):
        for campo in ("nodo", "uid", "cgroup"):
            if not pod.get(campo):
                faltan.append(f"{clave}: {campo}")
        if "limite_cpu_milinucleos" not in pod:
            faltan.append(f"{clave}: limite_cpu_milinucleos")
        faltan += [f"{clave}: cpu.{x}" for x in _falta_bordes(pod.get("cpu"), CAMPOS_CPU)]
        faltan += [f"{clave}: memoria.{x}" for x in _falta_bordes(pod.get("memoria"), ("current", "stat", "psi_full_us"))]
        if not (pod.get("memoria") or {}).get("muestras_current"):
            faltan.append(f"{clave}: memoria.muestras_current")
        perf = pod.get("perf") or {}
        for lado in ("inicio", "fin"):
            lectura = perf.get(lado) or {}
            for campo in CAMPOS_PERF:
                if lectura.get(campo) is None:
                    faltan.append(f"{clave}: perf.{campo}.{lado}")
            if not isinstance(lectura.get("crudos"), dict):
                faltan.append(f"{clave}: perf.crudos.{lado}")
    rapl = lecturas.get("rapl") or {}
    energia = rapl.get("energy_uj") or {}
    if not (energia.get("inicio") or {}).get("package") or not (energia.get("fin") or {}).get("package"):
        faltan.append("rapl.energy_uj.package")
    if not (rapl.get("max_energy_range_uj") or {}).get("package"):
        faltan.append("rapl.max_energy_range_uj.package")
    manifiestos = fila.get("manifiestos") or {}
    for momento in ("apertura", "cierre"):
        m = manifiestos.get(momento) or {}
        if not m.get("archivo") or not m.get("sha256"):
            faltan.append(f"manifiestos.{momento}")
        elif registro_dir is not None:
            ruta = Path(registro_dir) / m["archivo"]
            if not ruta.is_file():
                faltan.append(f"manifiestos.{momento}: no existe {m['archivo']}")
            elif sha256_archivo(ruta) != m["sha256"]:
                faltan.append(f"manifiestos.{momento}: la huella no coincide")
    if not fila.get("idle_level"):
        if not fila.get("generator_log_sha256"):
            faltan.append("generator_log_sha256")
        if not (fila.get("generator") or {}).get("keys"):
            faltan.append("generator.keys")
    if "tracing" not in fila:
        faltan.append("tracing")
    return faltan


def completitud_censo(paso, registro_dir=None):
    faltan = [c for c in CAMPOS_CENSO if paso.get(c) in (None, "")]
    if paso.get("jaeger_estable") is False:
        faltan.append("jaeger_estable: Jaeger se reinició durante el censo (guarda en memoria: faltan trazas)")
    if registro_dir is not None and paso.get("archivo_trazas"):
        ruta = Path(registro_dir) / paso["archivo_trazas"]
        if not ruta.is_file():
            faltan.append(f"archivo_trazas: no existe {paso['archivo_trazas']}")
        elif paso.get("sha256_trazas") and sha256_archivo(ruta) != paso["sha256_trazas"]:
            faltan.append("archivo_trazas: la huella no coincide")
    return faltan


def completitud(registro, registro_dir=None):
    """{"meta": [...], "ventanas": {id: [...]}, "censos": {id: [...]}} con lo que falta."""
    meta = registro.get("meta") or {}
    anfitrion = meta.get("anfitrion") or {}
    falta_meta = [f"anfitrion.{c}" for c in CAMPOS_ANFITRION if c not in anfitrion]
    if not meta.get("precondiciones_archivo"):
        falta_meta.append("precondiciones_archivo")
    ventanas, censos = {}, {}
    for sid, paso in (registro.get("steps") or {}).items():
        if not isinstance(paso, dict):
            continue
        if paso.get("type") == "window":
            fila = (paso.get("attempts") or [paso])[-1]
            ventanas[sid] = completitud_ventana(fila, registro_dir)
        elif paso.get("type") == "census":
            censos[sid] = completitud_censo(paso, registro_dir)
    return {"meta": falta_meta, "ventanas": ventanas, "censos": censos}


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("orden", choices=("comprobar",))
    parser.add_argument("--registro", required=True)
    args = parser.parse_args(argv)
    ruta = Path(args.registro)
    resultado = completitud(json.loads(ruta.read_text()), ruta.parent)
    print(json.dumps(resultado, indent=1, ensure_ascii=False))
    completo = not resultado["meta"] and not any(resultado["ventanas"].values()) and not any(resultado["censos"].values())
    return 0 if completo else 1


if __name__ == "__main__":
    sys.exit(main())
