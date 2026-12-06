"""
Rows of the canvas Nodes tab: every placed object with the host it runs on, and every connection between placed
objects with the IPs of both ends and its port (what a firewall or VPN access request needs). Also as CSV.
"""

import csv
import io

from ipam.models import IPAddress, Service

from .compat import service_ports
from .hosts import canvas_flows, canvas_nodes

NODE_COLUMNS = ["Type", "Name", "Host", "Site", "Tenant", "Role", "Platform", "Status", "IPv4", "IPv6"]
FLOW_COLUMNS = [
    "Source", "Source IPs", "Target", "Target IPs", "Protocol", "Port", "Direction", "Status", "Description",
]


def _text(value):
    return "" if value is None else str(value)


def _status(obj):
    return str(obj.get_status_display()) if hasattr(obj, "get_status_display") else ""


def node_rows(canvas, user):
    """One dict per placed object: `obj`, `host` (Host or None) and the NODE_COLUMNS values."""
    rows = []
    for row in canvas_nodes(canvas, user):
        obj, host = row.obj, row.host
        source = host.obj if host else obj  # site, role, … come from the host where there is one
        ips = host.ips if host else []
        if isinstance(obj, IPAddress):
            ips = [str(obj.address.ip)]
        rows.append({
            "obj": obj,
            "host": host,
            "Type": str(obj._meta.verbose_name).capitalize(),
            "Name": str(obj),
            "Host": host.name if host and host.obj != obj else "",
            "Site": _text(getattr(source, "site", None)),
            "Tenant": _text(getattr(source, "tenant", None)),
            "Role": _text(getattr(source, "role", None)),
            "Platform": _text(getattr(source, "platform", None)),
            "Status": _status(obj),
            "IPv4": ", ".join(ip for ip in ips if ":" not in ip),
            "IPv6": ", ".join(ip for ip in ips if ":" in ip),
        })
    return rows


def flow_rows(canvas, user):
    """One dict per connection between placed objects: `conn` and the FLOW_COLUMNS values."""
    hosts = {row.key: row.host for row in canvas_nodes(canvas, user)}

    def ips(obj, type_):
        if isinstance(obj, IPAddress):
            return str(obj.address.ip)
        host = hosts.get(f"{type_.app_label}.{type_.model}:{obj.pk}")
        return ", ".join(host.ips) if host else ""

    rows = []
    for conn in canvas_flows(canvas, user):
        port = str(conn.port) if conn.port else ""
        if not port and isinstance(conn.target, Service):
            port = service_ports(conn.target)["label"]
        rows.append({
            "conn": conn,
            "Source": str(conn.source),
            "Source IPs": ips(conn.source, conn.source_type),
            "Target": str(conn.target),
            "Target IPs": ips(conn.target, conn.target_type),
            "Protocol": str(conn.get_protocol_display()),
            "Port": port,
            "Direction": str(conn.get_direction_display()),
            "Status": str(conn.get_status_display()),
            "Description": conn.description,
        })
    return rows


def _url(obj):
    return obj.get_absolute_url() if obj is not None and hasattr(obj, "get_absolute_url") else None


def node_cells(rows):
    """[(value, url)] per row for the HTML table: name and host are links."""
    links = {"Name": lambda r: _url(r["obj"]), "Host": lambda r: _url(r["host"].obj) if r["host"] else None}
    return [[(row[c], links[c](row) if c in links and row[c] else None) for c in NODE_COLUMNS] for row in rows]


def flow_cells(rows):
    """[(value, url)] per row for the HTML table: source, target and the connection (port) are links."""
    links = {
        "Source": lambda r: _url(r["conn"].source),
        "Target": lambda r: _url(r["conn"].target),
        "Port": lambda r: _url(r["conn"]),
    }
    return [[(row[c], links[c](row) if c in links and row[c] else None) for c in FLOW_COLUMNS] for row in rows]


def to_csv(rows, columns):
    out = io.StringIO()
    writer = csv.writer(out)
    writer.writerow(columns)
    for row in rows:
        writer.writerow([row[c] for c in columns])
    return out.getvalue()
