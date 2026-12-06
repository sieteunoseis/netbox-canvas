"""
PRTG status of the hosts on a canvas for the editor's informational overlay (needs netbox-prtg). Reads netbox-prtg's
cached device and sensor tables (`sync.load_prtg`, two PRTG calls per `sync_cache_timeout`, 300 s by default), so the
cost does not grow with the number of canvases or boxes. Not a monitoring tool: no history, no alerting.
"""

import ipaddress

from django.apps import apps

from .hosts import canvas_nodes

# Worst first
ORDER = ("down", "warning", "up", "paused", "unknown")


def installed():
    return apps.is_installed("netbox_prtg")


def load_prtg():
    """netbox-prtg's cached tables: {"devices": [...], "sensors": [...], "base_url": ...}."""
    from netbox_prtg.sync import load_prtg as load

    return load()


def _state(text):
    value = str(text or "").strip().lower()
    if value.startswith("down"):
        return "down"
    if value.startswith(("warning", "unusual")):
        return "warning"
    if value.startswith("up"):
        return "up"
    if value.startswith("paused"):
        return "paused"
    return "unknown"


def worst(statuses):
    """The worst of PRTG sensor status texts ("Down (Acknowledged)", "Warning", "Up", "Paused …") as one word."""
    states = [_state(s) for s in statuses]
    return min(states, key=ORDER.index) if states else "unknown"


def _short(name):
    """Lower-case host name without domain; IP addresses are kept whole."""
    value = str(name or "").strip().lower()
    try:
        return str(ipaddress.ip_address(value))
    except ValueError:
        return value.split(".")[0]


def _prtg_id(obj):
    value = (getattr(obj, "custom_field_data", None) or {}).get("prtg_device_id")
    try:
        return int(value) if value not in (None, "") else None
    except (TypeError, ValueError):
        return None


def canvas_status(canvas, user):
    """
    {node key: {"status": down|warning|up|paused|unknown, "url": PRTG device page}} for the objects on the canvas
    that run on a host found in PRTG (by `prtg_device_id` custom field, else by name or host address);
    {"error": "..."} when PRTG cannot be read.
    """
    rows = [r for r in canvas_nodes(canvas, user) if r.host]
    if not rows:
        return {}
    try:
        data = load_prtg()
    except RuntimeError as e:
        return {"error": str(e)}
    devices = {int(d["objid"]): d for d in data.get("devices", []) if str(d.get("objid", "")).isdigit()}
    by_name = {}
    for objid, d in devices.items():
        for value in (d.get("device"), d.get("host")):
            by_name.setdefault(_short(value), objid)
    sensors = {}
    for s in data.get("sensors", []):
        sensors.setdefault(int(s.get("parentid") or 0), []).append(s.get("status"))
    base = str(data.get("base_url") or "").rstrip("/")

    result = {}
    for row in rows:
        host = row.host
        objid = _prtg_id(host.obj)
        if objid not in devices:
            objid = by_name.get(_short(host.name)) or next(
                (by_name[ip] for ip in host.ips if ip in by_name), None
            )
        if objid is None:
            continue
        result[row.key] = {"status": worst(sensors.get(objid, [])), "url": f"{base}/device.htm?id={objid}"}
    return result
