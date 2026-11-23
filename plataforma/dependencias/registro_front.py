"""Edges implied by the Sock Shop front-end's own outbound log lines.

Only lines the process prints as a request it is about to send. An access
log of a request the front-end received is not an edge. Bytes are not inferred.
"""

import re
from urllib.parse import urlparse

if __package__:
    from .aristas import servicio_de_anfitrion
else:
    from aristas import servicio_de_anfitrion

if __package__ and "." in __package__:
    from ..infraestructura import es_infraestructura
else:
    # Subpackage loaded top-level, with plataforma/ on sys.path.
    from infraestructura import es_infraestructura


def edges_from_front_log(text):
    counts = {}
    for line in text.splitlines():
        target, protocol = _target(line)
        if not target or es_infraestructura(target):
            continue
        current = counts.setdefault(target, {"calls": 0, "protocols": set()})
        current["calls"] += 1
        if protocol:
            current["protocols"].add(protocol)
    return [
        {
            "source": "front-end",
            "target": target,
            "calls": value["calls"],
            "bytes": None,
            "protocolos": sorted(value["protocols"]),
        }
        for target, value in sorted(counts.items())
    ]


def _target(line):
    """(target, protocol). The protocol is the scheme of the URL the line sends to, when it names one."""
    if line.startswith("Posting Order:"):
        return "orders", None
    if not ("POST to " in line or line.startswith("GET Request to:")):
        return None, None
    url = _URL.search(line)
    if url is None:
        return None, None
    # http and https are both HTTP.
    return servicio_de_anfitrion(urlparse(url.group(0)).hostname), "http"


_URL = re.compile(r"https?://\S+")
