"""Volcados de manifiestos (``kubectl get hpa,scaledobject,vpa,deploy,pods,nodes -o json``) → ``manifiestos``.

Cada volcado puede atarse a las ventanas en que se tomó (``VENTANA[,VENTANA]:ARCHIVO`` en la línea de
comandos, o volcados tomados por la recolección en los bordes de cada ventana). De ellos salen:

- los objetos de autoescalado (HPA, ``ScaledObject`` de KEDA, VPA) y su despliegue objetivo (G4, i);
- por despliegue: las réplicas declaradas, las réplicas por ventana como ``[mín, máx]`` de
  ``status.replicas`` entre los volcados atados a esa ventana (G4, ii), los límites de los contenedores
  y si monta volúmenes persistentes;
- los nodos con su región y zona (G3 en ``comparar``);
- la asignación de cada pod a su nodo en las ventanas de los volcados que lo muestran (1.1.0);
- el digest de cada imagen en ejecución (``status.containerStatuses[].imageID``), por servicio (``digests``).

Un volcado sin ventanas da las réplicas declaradas y los objetos, pero no afirma nada sobre la variación
de réplicas dentro de una ventana. El límite de CPU de un pod (milinúcleos) es la suma de los límites de
sus contenedores si todos lo tienen; si alguno no lo tiene, el pod no tiene cuota de CPU (``null``).
"""

from collections import defaultdict

if __package__ and "." in __package__:
    from ..modelo.tipos import ErrorDeValidacion
else:
    from modelo.tipos import ErrorDeValidacion

ETIQUETAS_SERVICIO = ("name", "app", "app.kubernetes.io/name", "k8s-app")
TIPOS_AUTOESCALADO = {"HorizontalPodAutoscaler": "HorizontalPodAutoscaler", "ScaledObject": "ScaledObject", "VerticalPodAutoscaler": "VerticalPodAutoscaler"}


def objetos(datos):
    """Los objetos de un volcado: una lista de Kubernetes (``items``) o un objeto suelto."""
    if isinstance(datos, dict) and isinstance(datos.get("items"), list):
        return [o for o in datos["items"] if isinstance(o, dict)]
    if isinstance(datos, dict) and datos.get("kind"):
        return [datos]
    if isinstance(datos, list):
        return [o for x in datos for o in objetos(x)]
    raise ErrorDeValidacion("se espera un volcado de kubectl -o json (una lista con «items»)", categoria="formato")


def milinucleos(valor):
    """«300m» → 300, «1» → 1000, «0.5» → 500; None si no se puede leer."""
    if valor in (None, ""):
        return None
    texto = str(valor).strip()
    try:
        if texto.endswith("m"):
            return int(texto[:-1])
        return int(round(float(texto) * 1000))
    except ValueError:
        return None


def _servicio(metadata, alias):
    etiquetas = metadata.get("labels") or {}
    for clave in ETIQUETAS_SERVICIO:
        if etiquetas.get(clave):
            return alias.get(etiquetas[clave], etiquetas[clave])
    return alias.get(metadata.get("name"), metadata.get("name"))


def _contenedores(objeto):
    plantilla = ((objeto.get("spec") or {}).get("template") or {}).get("spec") or objeto.get("spec") or {}
    return plantilla.get("containers") or [], plantilla.get("volumes") or []


def limite_cpu(objeto):
    contenedores, _ = _contenedores(objeto)
    if not contenedores:
        return None
    limites = [milinucleos(((c.get("resources") or {}).get("limits") or {}).get("cpu")) for c in contenedores]
    return None if any(x is None for x in limites) else sum(limites)


def manifiestos(volcados, alias=None):
    """(manifiestos sin archivo ni huella, {servicio: límite de CPU}) de ``[(ventanas, datos)]``."""
    alias = alias or {}
    autoescalado, despliegues, nodos = {}, {}, {}
    replicas = defaultdict(lambda: defaultdict(list))
    asignaciones = {}
    for ventanas, datos in volcados:
        for objeto in objetos(datos):
            tipo = objeto.get("kind")
            metadata = objeto.get("metadata") or {}
            nombre = metadata.get("name")
            if not nombre:
                continue
            spec = objeto.get("spec") or {}
            if tipo in TIPOS_AUTOESCALADO:
                objetivo = (spec.get("scaleTargetRef") or spec.get("targetRef") or {}).get("name")
                if objetivo:
                    autoescalado[(tipo, nombre)] = {"tipo": TIPOS_AUTOESCALADO[tipo], "nombre": nombre, "objetivo": objetivo}
            elif tipo == "Deployment":
                contenedores, volumenes = _contenedores(objeto)
                despliegues[nombre] = {
                    "nombre": nombre,
                    "servicio": _servicio(metadata, alias),
                    "replicas_declaradas": spec.get("replicas"),
                    "limites": {c.get("name", f"c{i}"): (c.get("resources") or {}).get("limits") or {} for i, c in enumerate(contenedores)},
                    "volumenes_persistentes": any("persistentVolumeClaim" in v for v in volumenes),
                    "_limite": limite_cpu(objeto),
                }
                actuales = (objeto.get("status") or {}).get("replicas")
                for ventana in ventanas:
                    if isinstance(actuales, int):
                        replicas[nombre][ventana].append(actuales)
            elif tipo == "Node":
                etiquetas = metadata.get("labels") or {}
                nodos[nombre] = {"nombre": nombre, "region": etiquetas.get("topology.kubernetes.io/region"), "zona": etiquetas.get("topology.kubernetes.io/zone")}
            elif tipo == "Pod":
                nodo = spec.get("nodeName")
                if not nodo:
                    continue
                fila = asignaciones.setdefault((nombre, nodo), {"pod": nombre, "servicio": _servicio(metadata, alias), "nodo": nodo, "ventanas": set()})
                fila["ventanas"].update(ventanas)
    lista = []
    limites = {}
    for nombre in sorted(despliegues):
        fila = dict(despliegues[nombre])
        limites[fila["servicio"]] = fila.pop("_limite")
        fila["replicas_por_ventana"] = {v: [min(xs), max(xs)] for v, xs in sorted(replicas[nombre].items())}
        lista.append(fila)
    documento = {
        "objetos_autoescalado": [autoescalado[k] for k in sorted(autoescalado)],
        "despliegues": [
            {k: fila[k] for k in ("nombre", "servicio", "replicas_declaradas", "replicas_por_ventana", "limites", "volumenes_persistentes")}
            for fila in lista
        ],
        "nodos": [nodos[k] for k in sorted(nodos)],
        "asignaciones": [
            {**{k: v for k, v in fila.items() if k != "ventanas"}, "ventanas": sorted(fila["ventanas"])}
            for _, fila in sorted(asignaciones.items())
        ],
    }
    return documento, limites


def nombre_imagen(imagen):
    """«docker.io/library/mongo:4.4» → «mongo:4.4»: el nombre con que el arnés registra la imagen (la
    especificación del pod); la etiqueta implícita ``:latest`` que Kubernetes añade en el estado se quita."""
    texto = str(imagen or "")
    for prefijo in ("docker.io/", "library/"):
        texto = texto.removeprefix(prefijo)
    return texto.removesuffix(":latest") or None


def digest_de(image_id):
    """«…@sha256:abc» o «sha256:abc» (imagen local) → «sha256:abc»; None si no trae digest."""
    texto = str(image_id or "")
    if "@" in texto:
        texto = texto.rsplit("@", 1)[1]
    return texto if texto.startswith("sha256:") and len(texto) > len("sha256:") else None


def digests(volcados, alias=None):
    """{(servicio, imagen): {digest}} de los pods de ``[(ventanas, datos)]``."""
    alias = alias or {}
    salida = defaultdict(set)
    for _, datos in volcados:
        for objeto in objetos(datos):
            if objeto.get("kind") != "Pod":
                continue
            servicio = _servicio(objeto.get("metadata") or {}, alias)
            estado = objeto.get("status") or {}
            for contenedor in (estado.get("containerStatuses") or []) + (estado.get("initContainerStatuses") or []):
                imagen, digest = nombre_imagen(contenedor.get("image")), digest_de(contenedor.get("imageID"))
                if servicio and imagen and digest:
                    salida[(servicio, imagen)].add(digest)
    return dict(salida)
