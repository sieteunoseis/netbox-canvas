"""
Live container data for shapes bound to a Docker Compose service (optional: needs netbox-docker-plugin).

The netbox-docker-agent on each host syncs containers with their labels; a shape names a host (optional), a compose
project (optional) and a compose service, and every container carrying those labels belongs to it.
"""

import re

from django.apps import apps

SERVICE_LABEL = "com.docker.compose.service"
PROJECT_LABEL = "com.docker.compose.project"
DOCKER_HOST = "netbox_docker_plugin.host"


def available():
    return apps.is_installed("netbox_docker_plugin")


def _visible(queryset, user):
    return queryset if user is None else queryset.restrict(user, "view")


def containers_for(shapes, user=None):
    """
    {shape pk: [container dict, ...]} for the Docker-bound shapes in `shapes`, restricted to containers `user` may
    view. One query per bound shape; shapes without a binding are skipped. Returns {} without netbox-docker-plugin.
    """
    bound = [s for s in shapes if s.compose_service]
    if not bound or not available():
        return {}
    container_model = apps.get_model("netbox_docker_plugin", "Container")
    result = {}
    for shape in bound:
        qs = _visible(container_model.objects.all(), user).filter(
            labels__key=SERVICE_LABEL, labels__value=shape.compose_service
        )
        if shape.compose_project:
            qs = qs.filter(labels__key=PROJECT_LABEL, labels__value=shape.compose_project)
        if shape.docker_host:
            qs = qs.filter(host__name=shape.docker_host)
        rows = qs.order_by("host__name", "name").values("pk", "name", "state", "status", "host__name").distinct()
        result[shape.pk] = [
            {
                "id": r["pk"],
                "name": r["name"],
                "state": r["state"] or "",
                "status": r["status"] or "",
                "host": r["host__name"],
            }
            for r in rows
        ]
    return result


def host_objects(names):
    """
    {docker host name: "app.model:pk" key of its Device or VM} for "runs on" lines. A host linked to a VM in
    netbox-docker-plugin uses that VM; otherwise a Device, then a VM, with the same name.
    """
    names = {n for n in names if n}
    if not names:
        return {}
    from dcim.models import Device
    from virtualization.models import VirtualMachine

    keys = {}
    if available():
        host_model = apps.get_model("netbox_docker_plugin", "Host")
        for name, vm_id in host_model.objects.filter(name__in=names, virtual_machine__isnull=False).values_list(
            "name", "virtual_machine_id"
        ):
            keys[name] = f"virtualization.virtualmachine:{vm_id}"
    rest = names - set(keys)
    for name, pk in Device.objects.filter(name__in=rest).values_list("name", "pk"):
        keys.setdefault(name, f"dcim.device:{pk}")
    rest = names - set(keys)
    for name, pk in VirtualMachine.objects.filter(name__in=rest).values_list("name", "pk"):
        keys.setdefault(name, f"virtualization.virtualmachine:{pk}")
    return keys


def containers_for_services(services, user=None):
    """
    {service pk: [container dict, ...]} for NetBox Services that run as a container: a container on the service's
    host (Device/VM of the same name, or the Docker host linked to the VM) publishing one of the service's ports.
    Published ports win; a service whose port only matches a container's internal port (e.g. 8000 published as 8001)
    takes that. Services without a match are left out. One query for all services; {} without netbox-docker-plugin.
    """
    from django.db.models import Q

    from .compat import service_ports

    if not services or not available():
        return {}
    wanted = {}  # service pk: (host names, {(protocol, port)}, parent)
    names_of = {s.pk: s.name for s in services}
    vm_ids = set()
    for service in services:
        parent = service.parent
        if parent is None:
            continue
        pairs = {(proto, port) for proto, ports in service_ports(service)["mappings"] for port in ports}
        if not pairs:
            continue
        if parent._meta.label_lower == "virtualization.virtualmachine":
            vm_ids.add(parent.pk)
        wanted[service.pk] = ({parent.name}, pairs, parent)
    if not wanted:
        return {}
    host_model = apps.get_model("netbox_docker_plugin", "Host")
    by_vm = {}
    linked = host_model.objects.filter(virtual_machine_id__in=vm_ids).values_list("name", "virtual_machine_id")
    for name, vm_id in linked:
        by_vm.setdefault(vm_id, set()).add(name)
    for names, _pairs, parent in wanted.values():
        names |= by_vm.get(parent.pk, set())
    hosts = {n for names, _p, _x in wanted.values() for n in names}
    ports = {port for _n, pairs, _x in wanted.values() for _proto, port in pairs}
    container_model = apps.get_model("netbox_docker_plugin", "Container")
    rows = (
        _visible(container_model.objects.all(), user)
        .filter(host__name__in=hosts)
        .filter(Q(ports__public_port__in=ports) | Q(ports__private_port__in=ports))
        .order_by("host__name", "name")
        .values("pk", "name", "state", "status", "host__name", "ports__type", "ports__private_port",
                "ports__public_port")
    )
    rows = list(rows)
    result = {}
    for pk, (names, pairs, _parent) in wanted.items():
        matches = {"public": {}, "private": {}}
        for r in rows:
            if r["host__name"] not in names:
                continue
            proto = (r["ports__type"] or "").lower()
            for kind in ("public", "private"):
                if (proto, r[f"ports__{kind}_port"]) in pairs:
                    matches[kind].setdefault(r["pk"], {
                        "id": r["pk"],
                        "name": r["name"],
                        "state": r["state"] or "",
                        "status": r["status"] or "",
                        "host": r["host__name"],
                    })
        found = _best(matches, names_of.get(pk, ""))
        if found:
            result[pk] = found
    return result


def _words(text):
    return {w for w in re.split(r"[^a-z0-9]+", (text or "").lower()) if w and not w.isdigit()}


def _best(matches, service_name):
    """
    Pick the containers of a service among the port matches: the ones whose name shares the most words with the
    service name ("Windmill server" -> windmill-windmill_server-1, not portainer on the same port), else those
    publishing the port, else those listening on it internally.
    """
    candidates = {**matches["private"], **matches["public"]}
    wanted = _words(service_name)
    scores = {pk: len(wanted & _words(c["name"])) for pk, c in candidates.items()}
    top = max(scores.values(), default=0)
    if top:
        best = {pk: c for pk, c in candidates.items() if scores[pk] == top}
        published = [c for pk, c in best.items() if pk in matches["public"]]
        return published or list(best.values())  # a tie goes to the container publishing the port
    found = matches["public"] or matches["private"]
    return list(found.values())


def summary(containers, host="", project="", service=""):
    """Descriptor fields for a bound shape or a containerised service: binding, containers and a NetBox-like status."""
    total = len(containers)
    running = sum(1 for c in containers if c["state"] == "running")
    if total == 0:
        status = {"value": "none", "label": "No containers", "color": "red"}
    elif running == total:
        status = {"value": "running", "label": f"Running {running}/{total}", "color": "green"}
    elif running == 0:
        status = {"value": "stopped", "label": f"Running 0/{total}", "color": "red"}
    else:
        status = {"value": "degraded", "label": f"Running {running}/{total}", "color": "orange"}
    hosts = sorted({c["host"] for c in containers})
    return {
        "host": host,
        "project": project,
        "service": service,
        "hosts": hosts,
        "total": total,
        "running": running,
        "containers": containers,
        "available": available(),
    }, status
