"""
Referential integrity for the generic foreign keys of this plugin.

Django's GenericForeignKey does not cascade on delete, and adding GenericRelations to NetBox core models is not an
option (no core changes). Instead, a single `pre_delete` receiver reacts to the deletion of any object type this plugin
references:

* Device / VirtualMachine / Service deleted  -> CanvasNodes placing it are deleted.
* Endpoint of a ServiceConnection deleted    -> the ServiceConnection (and with it, its hops) is deleted.
* Object referenced by a ConnectionHop deleted -> the hop is deleted, and the remaining hops of the affected
                                                connections are renumbered 1..n.

All deletions are performed per object via `obj.delete()` (never via a bulk queryset delete or raw SQL). This way every
cascaded deletion produces its own ObjectChange with full pre-change data, which keeps the changelog complete and is
what netbox-branching relies on to replay changes made inside a branch.

Cascades inside NetBox are covered as well: deleting a Device makes Django cascade to its Services (GenericRelation)
and Interfaces, and `pre_delete` is sent for each of them individually.
"""
from django.contrib.contenttypes.models import ContentType
from django.db.models.signals import post_init, pre_delete, pre_save
from django.dispatch import receiver
from django.utils.translation import gettext as _

from .constants import CANVAS_NODE_TYPES, CONNECTION_ENDPOINT_TYPES, HOP_OBJECT_TYPES
from .models import Canvas, CanvasNode, ConnectionHop, ServiceConnection

_NODE_LABELS = frozenset(f'{app}.{model}' for app, model in CANVAS_NODE_TYPES)
_ENDPOINT_LABELS = frozenset(f'{app}.{model}' for app, model in CONNECTION_ENDPOINT_TYPES)
_HOP_LABELS = frozenset(f'{app}.{model}' for app, model in HOP_OBJECT_TYPES)
_ALL_LABELS = _NODE_LABELS | _ENDPOINT_LABELS | _HOP_LABELS


def delete_canvas_nodes(ct, pk):
    for node in CanvasNode.objects.filter(object_type=ct, object_id=pk):
        node.delete()


def delete_connections(ct, pk):
    for connection in ServiceConnection.objects.filter(source_type=ct, source_id=pk) | \
            ServiceConnection.objects.filter(target_type=ct, target_id=pk):
        connection.delete()


def delete_hops(ct, pk):
    affected = set()
    for hop in ConnectionHop.objects.filter(object_type=ct, object_id=pk):
        affected.add(hop.connection_id)
        hop.delete()
    for connection_id in affected:
        ConnectionHop.renumber(connection_id)


@receiver(pre_delete, dispatch_uid='netbox_service_canvas_gfk_cleanup')
def handle_referenced_object_delete(sender, instance, **kwargs):
    label = sender._meta.label_lower
    if label not in _ALL_LABELS or instance.pk is None:
        return

    ct = ContentType.objects.get_for_model(sender)
    if label in _NODE_LABELS:
        delete_canvas_nodes(ct, instance.pk)
    # Connections first: their hops go with them, so they need no renumbering
    if label in _ENDPOINT_LABELS:
        delete_connections(ct, instance.pk)
    if label in _HOP_LABELS:
        delete_hops(ct, instance.pk)


# Automatic revisions (plugin setting `auto_revisions`): a restore point just before a structural change

def _current_user():
    from netbox.context import current_request
    request = current_request.get()
    return getattr(request, 'user', None) if request is not None else None


def _describe(obj):
    if obj is None:
        return _('an object')
    return f'{obj._meta.verbose_name} {obj}'


@receiver(post_init, sender=CanvasNode, dispatch_uid='netbox_service_canvas_node_loaded')
def remember_node_object(sender, instance, **kwargs):
    instance._loaded_object = (instance.object_type_id, instance.object_id) if instance.pk else None


@receiver(pre_save, sender=CanvasNode, dispatch_uid='netbox_service_canvas_autorev_node_save')
def autorev_node_save(sender, instance, **kwargs):
    from .revisions import auto_revision, auto_revisions_enabled
    if not auto_revisions_enabled():
        return
    if instance._state.adding:
        change = _('adding {object}').format(object=_describe(instance.object))
    elif getattr(instance, '_loaded_object', None) not in (None, (instance.object_type_id, instance.object_id)):
        change = _('replacing an object by {object}').format(object=_describe(instance.object))
    else:
        return  # moved, resized, regrouped: not structural
    auto_revision(instance.canvas, _current_user(), change)


@receiver(pre_delete, sender=CanvasNode, dispatch_uid='netbox_service_canvas_autorev_node_delete')
def autorev_node_delete(sender, instance, **kwargs):
    from .revisions import auto_revision, auto_revisions_enabled
    if not auto_revisions_enabled():
        return
    from .models.canvas import CANVASES_BEING_DELETED
    if instance.canvas_id in CANVASES_BEING_DELETED.get():
        return
    canvas = Canvas.objects.filter(pk=instance.canvas_id).first()
    if canvas is not None:
        auto_revision(canvas, _current_user(), _('removing {object}').format(object=_describe(instance.object)))


def _canvases_showing(connection):
    """Canvases with both ends of the connection on them (where it is drawn)."""
    nodes = CanvasNode.objects.filter
    sources = nodes(object_type_id=connection.source_type_id, object_id=connection.source_id).values('canvas_id')
    return Canvas.objects.filter(pk__in=sources).filter(
        pk__in=nodes(object_type_id=connection.target_type_id, object_id=connection.target_id).values('canvas_id')
    )


def _connection_text(connection):
    return f'{connection.source} → {connection.target}'


@receiver(pre_save, sender=ServiceConnection, dispatch_uid='netbox_service_canvas_autorev_conn_save')
def autorev_connection_save(sender, instance, **kwargs):
    from .revisions import auto_revision, auto_revisions_enabled
    if not auto_revisions_enabled() or not instance._state.adding:
        return
    user = _current_user()
    for canvas in _canvases_showing(instance):
        auto_revision(canvas, user, _('adding connection {c}').format(c=_connection_text(instance)))


@receiver(pre_delete, sender=ServiceConnection, dispatch_uid='netbox_service_canvas_autorev_conn_delete')
def autorev_connection_delete(sender, instance, **kwargs):
    from .revisions import auto_revision, auto_revisions_enabled
    if not auto_revisions_enabled():
        return
    user = _current_user()
    for canvas in _canvases_showing(instance):
        auto_revision(canvas, user, _('deleting connection {c}').format(c=_connection_text(instance)))
