"""
Is a canvas out of date? Finds boxes whose NetBox object is gone, has a status that means it is (going) out of
service, or (Docker-bound shapes) has no running container. Used for the warning badge on the canvas list tiles.
"""

from collections import defaultdict

from django.contrib.contenttypes.models import ContentType
from django.utils.translation import gettext as _

from . import docker
from .models import CanvasNode, Shape

# Status values (of any model with a `status` field) that mean the object is no longer (or soon not) in service
STALE_STATUSES = {
    "offline",
    "failed",
    "decommissioning",
    "decommissioned",
    "deprovisioning",
    "deprecated",
}


def canvas_issues(canvases, user):
    """
    {canvas pk: [{"key", "name", "reason"}, ...]} for the given canvases. A few queries per object type, not per
    canvas. Names and statuses only of objects `user` may view; a deleted object is reported without a name.
    """
    canvas_pks = [c.pk for c in canvases]
    if not canvas_pks:
        return {}
    rows = CanvasNode.objects.filter(canvas__in=canvas_pks).values_list("canvas_id", "object_type_id", "object_id")
    by_type = defaultdict(lambda: defaultdict(set))  # ct id -> object id -> {canvas pk}
    for canvas_pk, ct_id, obj_id in rows:
        by_type[ct_id][obj_id].add(canvas_pk)

    issues = defaultdict(list)

    def report(canvas_set, key, name, reason):
        for canvas_pk in canvas_set:
            issues[canvas_pk].append({"key": key, "name": name, "reason": reason})

    for ct_id, objects in by_type.items():
        ct = ContentType.objects.get_for_id(ct_id)
        model = ct.model_class()
        if model is None:  # the plugin providing this type is not installed: nothing to check against
            continue
        label = f"{ct.app_label}.{ct.model}"
        ids = set(objects)
        existing = set(model.objects.filter(pk__in=ids).values_list("pk", flat=True))
        for obj_id in sorted(ids - existing):
            report(objects[obj_id], f"{label}:{obj_id}", f"{ct.name} #{obj_id}", _("deleted"))

        visible = model.objects.restrict(user, "view").filter(pk__in=existing)
        if any(f.name == "status" for f in model._meta.fields):
            for obj in visible.filter(status__in=STALE_STATUSES):
                report(objects[obj.pk], f"{label}:{obj.pk}", str(obj), str(obj.get_status_display()).lower())

        if model is Shape and docker.available() and user.has_perm("netbox_docker_plugin.view_container"):
            shapes = list(visible.exclude(compose_service=""))
            for shape_pk, containers in docker.containers_for(shapes, user).items():
                if not any(c["state"] == "running" for c in containers):
                    reason = _("no running container") if containers else _("no container")
                    report(objects[shape_pk], f"{label}:{shape_pk}", next(
                        str(s) for s in shapes if s.pk == shape_pk), reason)

    for found in issues.values():
        found.sort(key=lambda i: i["name"].lower())
    return dict(issues)
