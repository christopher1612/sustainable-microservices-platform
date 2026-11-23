"""Campaign 3: native R2 against the reference, with the copies swapped halfway.

    python plataforma/entorno/campana3.py desplegar
    python plataforma/entorno/campana3.py estado-host
    python plataforma/entorno/campana3.py capturar --params plataforma/entorno/campana3/captura.json
    python plataforma/entorno/campana3.py retirar

Retirar con la pila de monitoreo reducida (estado de captura de E0 en adelante): `kubectl delete namespace`
necesita que el servidor de API pueda enumerar todos sus grupos, y el de métricas
(`v1beta1.metrics.k8s.io`) lo sirve `prometheus-adapter`. Con el adaptador a 0 el espacio de nombres se queda
en `Terminating` y `retirar` agota sus 900 s (le pasó a E0). Antes de retirar:

    kubectl -n monitoring scale deploy prometheus-adapter --replicas=1
    kubectl -n monitoring rollout status deploy/prometheus-adapter

y, cuando `ss-a` y `ss-b` hayan desaparecido, de vuelta a 0:

    kubectl -n monitoring scale deploy prometheus-adapter --replicas=0

Con `sock-shop` ya a 0, `desplegar` y `retirar` deben llevar un `--state` propio (p. ej.
`material-local/campanas/e0/campana3-estado.json`): el estado guarda las réplicas que había al desplegar, y
`retirar` las restaura.

The measurement is the Campaign 2 harness (campana2.py) unchanged: the same window,
validity rules, census and calibration. This module adds three things:

- Arms instead of copies. Arm A is the reference (tesis-orders-ref, tesis-user-ref)
  and arm B is native R2 (tesis-orders-r2n, tesis-user-r2n). The arm of each copy is
  read from the image the copy is running, so a resumed run cannot mislabel it.
- A swap step. The first half of the blocks runs with the reference in ss-a and R2
  in ss-b (overlays in campana3/); the swap applies campana3/intercambio/, which
  exchanges the two images, then warms both copies. The block plan is drawn once
  with the seed and split by block number, so the order does not depend on the split.
- An equivalence step. For one arm, a fresh customer gets three addresses and three
  cards; an order that names the second address and the third card is posted to
  orders, and the stored order must carry exactly those two, not the first ones.
"""

import argparse
import json
import os
import subprocess
import sys
import time
import urllib.error
import urllib.request
from pathlib import Path

if __package__ and "." in __package__:
    from . import campana2 as c2
else:
    sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
    from entorno import campana2 as c2

HERE = Path(__file__).resolve().parent
PHASES = {"inicial": HERE / "campana3", "intercambio": HERE / "campana3" / "intercambio"}
IMAGES = {
    "A": {"orders": "tesis-orders-ref:0.4.7", "user": "tesis-user-ref:0.4.7"},
    "B": {"orders": "tesis-orders-r2n:0.4.7", "user": "tesis-user-r2n:0.4.7"},
}
NAMESPACES = ("ss-a", "ss-b")
NODEPORT_OF = {"ss-a": 30101, "ss-b": 30102}
SWAP_WARM_S = 180
# A JVM just restarted can time out on its first calls; the order is retried, not changed.
ORDER_ATTEMPTS = 5


# Arms -----------------------------------------------------------------------------

def arm_of_images(images):
    """'A' or 'B' from the orders and user images a copy runs; error if mixed."""
    for arm, expected in IMAGES.items():
        if images == expected:
            return arm
    raise RuntimeError(f"copy runs a mixed or unknown pair of images: {images}")


def assignment(images_by_ns):
    """{arm: namespace} from {namespace: {service: image}}; both arms must be present."""
    arms = {arm_of_images(images): ns for ns, images in images_by_ns.items()}
    if set(arms) != {"A", "B"}:
        raise RuntimeError(f"both copies run the same arm: {images_by_ns}")
    return arms


def phase_of(arms):
    return "inicial" if arms["A"] == "ss-a" else "intercambio"


def running_images():
    out = {}
    for ns in NAMESPACES:
        out[ns] = {
            name: c2._run(["kubectl", "-n", ns, "get", f"deploy/{name}", "-o", "jsonpath={.spec.template.spec.containers[0].image}"]).strip()
            for name in ("orders", "user")
        }
    return out


def sync_assignment():
    """Point the Campaign 2 harness at the copies by arm, as the cluster runs them now."""
    arms = assignment(running_images())
    c2.COPIES = dict(arms)
    c2.NODEPORTS = {arm: NODEPORT_OF[ns] for arm, ns in arms.items()}
    c2.MANIFESTS = PHASES[phase_of(arms)]
    return arms


# Block plan -------------------------------------------------------------------------

def plan_half(levels, blocks, seed, first, last):
    """The Campaign 2 ABBA/BAAB draw for all blocks, keeping blocks first..last."""
    return [row for row in c2.plan_blocks(levels, blocks, seed) if first <= row["block"] <= last]


# Equivalence (S4) -----------------------------------------------------------------

def equivalence_verdict(chosen, first, stored):
    """Compare the stored order with the chosen and the first address and card."""
    address, card = stored.get("address") or {}, stored.get("card") or {}
    checks = {
        "address_is_chosen": address.get("street") == chosen["address"]["street"],
        "card_is_chosen": card.get("longNum") == chosen["card"]["longNum"],
        "address_is_not_first": address.get("street") != first["address"]["street"],
        "card_is_not_first": card.get("longNum") != first["card"]["longNum"],
    }
    return {"checks": checks, "ok": all(checks.values())}


def _http(method, url, body=None):
    data = json.dumps(body).encode() if body is not None else None
    req = urllib.request.Request(url, data=data, method=method, headers={"Content-Type": "application/json", "Accept": "application/json"})
    try:
        with urllib.request.urlopen(req, timeout=30) as resp:
            raw = resp.read()
            return resp.status, (json.loads(raw) if raw else None)
    except urllib.error.HTTPError as exc:
        return exc.code, exc.read().decode(errors="replace")[:500]


def _forward(ns, service, port):
    proc = subprocess.Popen(["kubectl", "-n", ns, "port-forward", f"svc/{service}", f"{port}:80"], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    time.sleep(3)
    return proc


def equivalence(run, step_id, arm):
    if run.done(step_id):
        return
    ns = c2.COPIES[arm]
    forwards = [_forward(ns, "user", 18101), _forward(ns, "carts", 18102), _forward(ns, "orders", 18103)]
    try:
        tag = f"multi{int(time.time())}{arm.lower()}"
        status, reg = _http("POST", "http://127.0.0.1:18101/register",
                            {"username": tag, "password": "multi", "email": f"{tag}@example.com", "firstName": "Multi", "lastName": arm})
        if status >= 300:
            raise RuntimeError(f"register {status}: {reg}")
        customer = reg["id"]
        addresses, cards = [], []
        for i in range(3):
            addr = {"street": f"Calle {i + 1}", "number": str(100 + i), "country": "Ecuador", "city": "Cuenca", "postcode": f"0101{i}", "userID": customer}
            status, body = _http("POST", "http://127.0.0.1:18101/addresses", addr)
            if status >= 300:
                raise RuntimeError(f"address {status}: {body}")
            addresses.append(dict(addr, id=body["id"]))
            card = {"longNum": f"4111111111111{i + 1:03d}", "expires": "12/30", "ccv": f"{i + 1}{i + 1}{i + 1}", "userID": customer}
            status, body = _http("POST", "http://127.0.0.1:18101/cards", card)
            if status >= 300:
                raise RuntimeError(f"card {status}: {body}")
            cards.append(dict(card, id=body["id"]))
        status, body = _http("POST", f"http://127.0.0.1:18102/carts/{customer}/items",
                             {"itemId": "03fef6ac-1896-4ce8-bd69-b798f85c6e0b", "unitPrice": 5.0, "quantity": 1})
        if status >= 300:
            raise RuntimeError(f"cart {status}: {body}")
        chosen = {"address": addresses[1], "card": cards[2]}
        first = {"address": addresses[0], "card": cards[0]}
        order_body = {
            "customer": f"http://user/customers/{customer}",
            "address": f"http://user/addresses/{chosen['address']['id']}",
            "card": f"http://user/cards/{chosen['card']['id']}",
            "items": f"http://carts/carts/{customer}/items",
        }
        for attempt in range(1, ORDER_ATTEMPTS + 1):
            status, order = _http("POST", "http://127.0.0.1:18103/orders", order_body)
            if status == 201 or attempt == ORDER_ATTEMPTS:
                break
            time.sleep(10)
        if status != 201:
            raise RuntimeError(f"order {status} after {attempt} attempts: {order}")
        order_id = order.get("id")
        status, stored = _http("GET", f"http://127.0.0.1:18103/orders/{order_id}")
        if status != 200:
            raise RuntimeError(f"stored order {status}: {stored}")
        verdict = equivalence_verdict(chosen, first, stored)
    finally:
        for proc in forwards:
            proc.terminate()
            proc.wait()
    row = {"type": "equivalence", "arm": arm, "namespace": ns, "customer": customer, "order": order_id,
           "chosen": {"street": chosen["address"]["street"], "longNum": chosen["card"]["longNum"]},
           "stored": {"street": (stored.get("address") or {}).get("street"), "longNum": (stored.get("card") or {}).get("longNum")},
           "order_attempts": attempt, "checks": verdict["checks"], "ok": verdict["ok"], "utc": c2._utc(time.time()), "final": True}
    run.record(step_id, row)
    print(f"   equivalence {arm} ({ns}): ok={verdict['ok']} stored={row['stored']}", flush=True)


# Swap -----------------------------------------------------------------------------

def swap(run, step_id, warm_s=SWAP_WARM_S):
    if run.done(step_id):
        return
    arms = sync_assignment()
    target = "intercambio" if phase_of(arms) == "inicial" else "inicial"
    print(f"[{c2._utc(time.time())}] swap: applying {target}", flush=True)
    c2.MANIFESTS = PHASES[target]
    c2.apply_overlays()
    for ns in NAMESPACES:
        c2.redis_writes(ns)
    arms = sync_assignment()
    if phase_of(arms) != target:
        raise RuntimeError(f"swap left the copies in {phase_of(arms)}")
    run.cluster.refresh()
    for arm in ("A", "B"):
        print(f"[{c2._utc(time.time())}] warm-up after swap, arm {arm}: 10 users for {warm_s} s", flush=True)
        _, _, records = c2.run_load(c2.front(arm), 10, 0, 0, warm_s)
        print(f"   journeys={len(records)} errors={sum(1 for r in records if not r['admitted'])}", flush=True)
    run.record(step_id, {"type": "swap", "phase": target, "arms": arms, "utc": c2._utc(time.time()), "final": True})


# Plan execution -------------------------------------------------------------------

def execute(plan, out, samples):
    run = c2.Run(out, samples, plan)
    run.data["meta"]["arms"] = {"A": IMAGES["A"], "B": IMAGES["B"]}
    run.sampler.start()
    try:
        sync_assignment()
        for ns in NAMESPACES:
            c2.redis_writes(ns)
        if "freq_ref_khz" in plan:
            run.data["meta"]["freq_ref_khz"] = plan["freq_ref_khz"]
        if not run.data["meta"].get("accounts"):
            for arm in ("A", "B"):
                c2.ensure_accounts(arm)
            run.data["meta"]["accounts"] = f"carga-01..{c2.ACCOUNTS:02d} in each copy"
            run.save()
        run.data["meta"].setdefault("utc_start", c2._utc(time.time()))
        for index, step in enumerate(plan["steps"]):
            sid = step.get("id") or f"s{index}"
            kind = step["type"]
            if kind == "warm":
                c2.warm(run, sid, step.get("users", 10), step.get("seconds", 120), step.get("pause", 0))
            elif kind == "window":
                c2.measured_step(run, sid, step["copy"], step["users"], step.get("pause", 0), step.get("label", ""),
                                 tracing=step.get("tracing", False))
            elif kind == "blocks":
                first, last = step.get("first", 1), step.get("last", step["blocks"])
                for row in plan_half(step["levels"], step["blocks"], step["seed"], first, last):
                    c2.measured_step(run, f"{sid}-{row['id']}", row["copy"], row["level"], step.get("pause", 0), "abba",
                                     extra={"block": row["block"], "level": row["level"], "order": row["order"],
                                            "position": row["position"], "seed": step["seed"], "arm": row["copy"],
                                            "phase": phase_of(c2.COPIES)})
            elif kind == "swap":
                swap(run, sid, step.get("seconds", SWAP_WARM_S))
            elif kind == "equivalence":
                equivalence(run, sid, step["arm"])
            elif kind == "calibration":
                c2.calibration(run, sid, step.get("cores", [0, 1, 2, 4, 6]), step.get("seconds", 60))
            elif kind == "census":
                c2.census(run, sid, step["copy"])
                run.data["steps"][sid]["namespace"] = c2.COPIES[step["copy"]]
                run.save()
            elif kind == "tracing":
                if not run.done(sid):
                    c2.set_tracing(step["enabled"])
                    run.cluster.refresh()
                    run.record(sid, {"type": "tracing", "enabled": step["enabled"], "final": True, "utc": c2._utc(time.time())})
            else:
                raise ValueError(kind)
        run.data["meta"]["utc_end"] = c2._utc(time.time())
        run.save()
    finally:
        run.sampler.stop()


def desplegar(state_file):
    c2.MANIFESTS = PHASES["inicial"]
    c2.desplegar(state_file)
    print(json.dumps(sync_assignment()))


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("command", choices=("desplegar", "retirar", "estado-host", "asignacion", "capturar"))
    parser.add_argument("--out")
    parser.add_argument("--samples")
    parser.add_argument("--params")
    parser.add_argument("--state", default=str(Path(os.environ.get("CAMPANA2_STATE", "/tmp")) / "campana3-sock-shop.json"))
    args = parser.parse_args(argv)
    if args.command == "desplegar":
        desplegar(args.state)
    elif args.command == "retirar":
        c2.retirar(args.state)
    elif args.command == "estado-host":
        c2.estado_host()
    elif args.command == "asignacion":
        print(json.dumps(sync_assignment()))
    else:
        _inhibited(argv)
        plan = json.loads(Path(args.params).read_text())
        out = args.out or plan.get("out")
        samples = args.samples or plan.get("samples") or str(Path(out).with_suffix("")) + "Muestras.jsonl.gz"
        execute(plan, out, samples)


def _inhibited(argv):
    """Re-exec under systemd-inhibit so the laptop cannot sleep mid-run."""
    if os.environ.get("CAMPANA3_INHIBITED") == "1":
        return
    env = dict(os.environ, CAMPANA3_INHIBITED="1", CAMPANA2_INHIBITED="1")
    cmd = ["systemd-inhibit", "--what=sleep:idle:handle-lid-switch", "--who=campana3", "--why=Campaign 3 measurement", "--mode=block",
           sys.executable, str(Path(__file__).resolve()), *(argv if argv is not None else sys.argv[1:])]
    raise SystemExit(subprocess.call(cmd, env=env))


if __name__ == "__main__":
    main()
