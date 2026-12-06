"""
The objects on a canvas resolved to the hosts (devices and VMs) they run on, with their IP addresses, and the
connections between them. Shared by the Nodes tab, the Graylog tab and the PRTG status overlay; everything is limited
to what the user may view.
"""

from dataclasses import dataclass, field

from . import graph
from .models import ServiceConnection

# Placed objects that are drawings, not part of the network: never listed
NOT_LISTED = {graph.CANVAS_LABEL, graph.SHAPE}
HOST_LABELS = (graph.DEVICE, graph.VM)


@dataclass
class Host:
    key: str
    obj: object
    name: str
    site: object = None
    ips: list = field(default_factory=list)


@dataclass
class NodeRow:
    key: str
    label: str
    obj: object
    host: Host | None = None


def _ips(obj):
    """Primary IPv4 and IPv6 of a device/VM, without prefix length."""
    return [str(ip.address.ip) for ip in (obj.primary_ip4, obj.primary_ip6) if ip]


def _host_key_of(label, obj):
    """The "app.model:pk" key of the device/VM a placed object runs on, or None."""
    if label in HOST_LABELS:
        return graph.make_key(label, obj.pk)
    if label == graph.SERVICE:
        parent_type = getattr(obj, "parent_object_type", None)
        if parent_type is not None:
            parent_label = graph.ct_label(parent_type)
            if parent_label in HOST_LABELS:
                return graph.make_key(parent_label, obj.parent_object_id)
    if label == graph.IP_LABEL and obj.assigned_object_type_id:
        host = graph.INTERFACE_HOSTS.get(graph.ct_label(obj.assigned_object_type))
        if host and obj.assigned_object is not None:
            host_label, attr = host
            return graph.make_key(host_label, getattr(obj.assigned_object, attr))
    return None


def _placed(canvas, user):
    """{key: obj} of the objects on the canvas that `user` may view (drawings left out)."""
    keys = [
        graph.make_key(graph.ct_label(node.object_type), node.object_id)
        for node in canvas.nodes.select_related("object_type")
    ]
    by_label = graph.parse_keys(keys)
    for label in NOT_LISTED:
        by_label.pop(label, None)
    return graph.fetch_objects(user, by_label)


def canvas_nodes(canvas, user):
    """One NodeRow per object on the canvas the user may view, with the host it runs on (if any and visible)."""
    placed = _placed(canvas, user)
    host_keys = {key: _host_key_of(key.partition(":")[0], obj) for key, obj in placed.items()}
    hosts = graph.fetch_objects(user, graph.parse_keys([k for k in host_keys.values() if k]))
    resolved = {
        key: Host(key=key, obj=obj, name=str(obj), site=getattr(obj, "site", None), ips=_ips(obj))
        for key, obj in hosts.items()
    }
    rows = [
        NodeRow(key=key, label=key.partition(":")[0], obj=obj, host=resolved.get(host_keys[key]))
        for key, obj in placed.items()
    ]
    return sorted(rows, key=lambda r: (r.label, str(r.obj).lower()))


def canvas_hosts(canvas, user):
    """The distinct hosts (devices/VMs) the visible objects on the canvas run on, by name."""
    hosts = {row.host.key: row.host for row in canvas_nodes(canvas, user) if row.host}
    return sorted(hosts.values(), key=lambda h: h.name.lower())


def canvas_flows(canvas, user):
    """Connections whose both ends are objects on the canvas that `user` may view."""
    by_label = graph.parse_keys(_placed(canvas, user).keys())
    if not by_label:
        return ServiceConnection.objects.none()
    return (
        ServiceConnection.objects.restrict(user, "view")
        .filter(graph._endpoint_filter(by_label, "source"))
        .filter(graph._endpoint_filter(by_label, "target"))
        .select_related("source_type", "target_type")
        .prefetch_related("source", "target")
        .order_by("pk")
    )
