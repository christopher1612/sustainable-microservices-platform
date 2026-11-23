"""One Sock Shop journey. Cookies are kept. The item is priced under 50.

This is the reference-system path, not a rule and not an energy measurement.
"""

import json
import time
import urllib.error
import urllib.request
from base64 import b64encode


def journey(base, pause_after_login=1):
    return [(step["paso"], step["estado"]) for step in viaje_registrado(base, pause_after_login)]


def viaje_registrado(base, pause_after_login=1, username="user", password="password"):
    auth = "Basic " + b64encode(f"{username}:{password}".encode()).decode()
    cookie = ""
    steps = []

    def call(method, path, body=None):
        nonlocal cookie
        data = None if body is None else json.dumps(body).encode()
        headers = {"Authorization": auth}
        if cookie:
            headers["Cookie"] = cookie
        if data is not None:
            headers["Content-Type"] = "application/json"
        req = urllib.request.Request(base.rstrip("/") + path, data=data, headers=headers, method=method)
        started = time.perf_counter()
        try:
            with urllib.request.urlopen(req, timeout=30) as resp:
                fresh = [v.split(";", 1)[0] for k, v in resp.headers.items() if k.lower() == "set-cookie"]
                raw = resp.read()
                status = resp.status
        except urllib.error.HTTPError as exc:
            fresh = [v.split(";", 1)[0] for k, v in exc.headers.items() if k.lower() == "set-cookie"]
            raw = exc.read()
            status = exc.code
        except urllib.error.URLError as exc:
            return {"paso": f"{method} {path.split('?')[0]}", "estado": None, "recorte": str(exc.reason)[:240], "latencia_s": round(time.perf_counter() - started, 3)}
        if fresh:
            cookie = _merge(cookie, fresh)
        return {
            "paso": f"{method} {path.split('?')[0]}",
            "estado": status,
            "recorte": _recorte(method, path, status, raw),
            "latencia_s": round(time.perf_counter() - started, 3),
        }

    catalogue = call("GET", "/catalogue")
    steps.append(catalogue)
    item = _item(catalogue)
    if item:
        steps.append({"paso": f"ITEM {item.get('name')} {item.get('price')}", "estado": 200, "recorte": "", "latencia_s": 0})
    steps.append(call("GET", "/"))
    steps.append(call("GET", "/login"))
    time.sleep(pause_after_login)
    detail = f"/detail.html?id={item['id']}" if item else "/detail.html"
    cart_body = {"id": item["id"], "quantity": 1} if item else None
    for method, path, body in (
        ("GET", "/category.html", None),
        ("GET", detail, None),
        ("DELETE", "/cart", None),
        ("POST", "/cart", cart_body),
        ("GET", "/basket.html", None),
        ("POST", "/orders", None),
    ):
        steps.append(call(method, path, body))
    return steps


def _item(catalogue):
    if catalogue["estado"] != 200 or not catalogue["recorte"]:
        return None
    try:
        rows = json.loads(catalogue["recorte"])
    except json.JSONDecodeError:
        return None
    payable = [row for row in rows if float(row.get("price", 999)) < 50]
    return payable[0] if payable else None


def _recorte(method, path, status, raw):
    text = raw.decode(errors="replace")
    if path.split("?")[0] == "/orders" and method == "POST":
        return _order_snippet(text)
    if path.split("?")[0] == "/cart" and method == "POST" and status >= 400:
        return text[:240]
    if path.split("?")[0] == "/catalogue" and method == "GET" and status == 200:
        return text
    return ""


def _order_snippet(text):
    try:
        body = json.loads(text)
    except json.JSONDecodeError:
        return text[:240]
    if isinstance(body, dict) and body.get("id"):
        return json.dumps({"id": body["id"]})
    return text[:240]


def _merge(cookie, fresh):
    jar = {}
    if cookie:
        for part in cookie.split("; "):
            if "=" in part:
                name, value = part.split("=", 1)
                jar[name] = value
    for part in fresh:
        if "=" in part:
            name, value = part.split("=", 1)
            jar[name] = value
    return "; ".join(f"{name}={value}" for name, value in jar.items())
