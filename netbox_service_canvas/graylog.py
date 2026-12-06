"""
Recent Graylog messages of the hosts on a canvas (Graylog tab), through the netbox-graylog plugin's client: one query
for all hosts (the same per-host terms as that plugin's device/VM tab), optionally narrowed to one placed object or to
the two ends of a connection (plus its port, when `graylog_port_fields` names the message fields that carry ports).
Only available when netbox-graylog is installed; the client caches each query for its `cache_timeout`.
"""

import re
from urllib.parse import urlencode

from django.apps import apps
from django.conf import settings

from .hosts import canvas_flows, canvas_nodes

RANGES = {900: "15 minutes", 3600: "1 hour", 86400: "24 hours"}
DEFAULT_RANGE = 3600
LIMIT = 200
DEFAULT_MAX_HOSTS = 50
NOT_AVAILABLE = "The netbox-graylog plugin is not installed or not configured."

# Lucene special characters (and whitespace) escaped in host names; "." and "-" are common in names and harmless
_SPECIAL = re.compile(r'([+!(){}\[\]^"~*?:\\/\s])')


def installed():
    return apps.is_installed("netbox_graylog")


def tab_visible(canvas):
    return installed()


def get_client():
    """netbox-graylog's client, or None when that plugin is not installed."""
    if not installed():
        return None
    from netbox_graylog.graylog_client import get_client as graylog_client

    return graylog_client()


def _setting(name, default):
    return settings.PLUGINS_CONFIG.get("netbox_service_canvas", {}).get(name, default)


def _escape(value):
    return _SPECIAL.sub(r"\\\1", value)


def _hostname(host, config):
    obj = host.obj
    chassis = getattr(obj, "virtual_chassis", None) if obj is not None else None
    name = chassis.name if chassis else host.name  # virtual chassis members log under the chassis name
    if not config.get("use_fqdn", True) and "." in name:
        name = name.split(".")[0]
    return name


def host_term(host, config):
    """Query term for one host: name prefix, or (with `fallback_to_ip`) also its first IP as sender or source."""
    term = f"{config.get('search_field', 'source')}:{_escape(_hostname(host, config))}*"
    if config.get("fallback_to_ip", True) and host.ips:
        # IPv4 preferred; quoted, as the colons of an IPv6 address would break the whole query
        ip = next((a for a in host.ips if ":" not in a), host.ips[0])
        return f'({term} OR gl2_remote_ip:"{ip}" OR source:"{ip}")'
    return term


def build_query(hosts, config, port=None, port_fields=()):
    """The terms of all hosts joined with OR; with a port and port fields, only messages mentioning that port."""
    query = " OR ".join(f"({host_term(h, config)})" for h in hosts)
    if port and port_fields:
        return f"({query}) AND ({' OR '.join(f'{f}:{int(port)}' for f in port_fields)})"
    return query


def match_host(message, hosts):
    """Name of the host a message came from (by source name or IP), or ""."""
    source = str(message.get("source") or "").lower()
    remote = str(message.get("gl2_remote_ip") or "")
    for host in hosts:
        name = host.name.lower()
        short = name.split(".")[0]
        if source in (name, short) or source.startswith(short + ".") or source in host.ips or remote in host.ips:
            return host.name
    return ""


def _graylog_link(client, query, range_s):
    base = (client.config.get("graylog_external_url") or client.config.get("graylog_url") or "").rstrip("/")
    if not base:
        return ""
    return f"{base}/search?{urlencode({'q': query, 'rangetype': 'relative', 'relative': range_s})}"


def canvas_logs(canvas, user, node=None, connection=None, range_s=DEFAULT_RANGE):
    """
    Recent messages of the hosts on the canvas: {messages: [{timestamp, source, message, host}], truncated,
    host_count, error, query, filter, range, link}. `node` ("app.model:pk") or `connection` (pk) narrow it down.
    """
    range_s = range_s if range_s in RANGES else DEFAULT_RANGE
    result = {"messages": [], "truncated": False, "host_count": 0, "error": "", "query": "", "filter": "",
              "range": range_s, "link": ""}
    client = get_client()
    if client is None:
        result["error"] = NOT_AVAILABLE
        return result
    config = client.config
    rows = canvas_nodes(canvas, user)
    port = None
    if node:
        rows = [r for r in rows if r.key == node]
        result["filter"] = str(rows[0].obj) if rows else node
    elif connection:
        conn = canvas_flows(canvas, user).filter(pk=connection).first()
        ends = set()
        if conn is not None:
            ends = {
                f"{conn.source_type.app_label}.{conn.source_type.model}:{conn.source_id}",
                f"{conn.target_type.app_label}.{conn.target_type.model}:{conn.target_id}",
            }
            port = conn.port
            result["filter"] = f"{conn.source} → {conn.target}" + (f" :{port}" if port else "")
        rows = [r for r in rows if r.key in ends]
    hosts = sorted({r.host.key: r.host for r in rows if r.host}.values(), key=lambda h: h.name.lower())
    result["host_count"] = len(hosts)
    max_hosts = _setting("graylog_max_hosts", DEFAULT_MAX_HOSTS)
    if len(hosts) > max_hosts:
        hosts, result["truncated"] = hosts[:max_hosts], True
    if not hosts:
        return result
    query = build_query(hosts, config, port, _setting("graylog_port_fields", []))
    found = client.search_logs(query, time_range=range_s, limit=LIMIT)
    result["query"] = query
    result["link"] = _graylog_link(client, query, range_s)
    result["error"] = found.get("error") or ""
    for item in found.get("messages") or []:
        message = item.get("message", item)
        result["messages"].append({
            "timestamp": message.get("timestamp", ""),
            "source": message.get("source", ""),
            "message": message.get("message", ""),
            "host": match_host(message, hosts),
        })
    return result
