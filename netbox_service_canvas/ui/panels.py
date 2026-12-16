from django.utils.translation import gettext_lazy as _

from netbox.ui import attrs, panels


class ServiceConnectionPanel(panels.ObjectAttributesPanel):
    source = attrs.GenericForeignKeyAttr('source', label=_('Source'), linkify=True)
    target = attrs.GenericForeignKeyAttr('target', label=_('Target'), linkify=True)
    direction = attrs.ChoiceAttr('direction', label=_('Direction'))
    protocol = attrs.ChoiceAttr('protocol', label=_('Protocol'))
    port = attrs.TextAttr('port', label=_('Port'))
    data_description = attrs.TextAttr('data_description', label=_('Data'))
    status = attrs.ChoiceAttr('status', label=_('Status'))
    kind = attrs.ChoiceAttr('kind', label=_('Kind'))
    redundancy_group = attrs.TextAttr('redundancy_group', label=_('Redundancy group'))
    description = attrs.TextAttr('description', label=_('Description'))


class ConnectionHopPanel(panels.ObjectAttributesPanel):
    connection = attrs.RelatedObjectAttr('connection', label=_('Connection'), linkify=True)
    order = attrs.TextAttr('order', label=_('Position'))
    object = attrs.GenericForeignKeyAttr('object', label=_('Via'), linkify=True)
    note = attrs.TextAttr('note', label=_('Note'))


class CanvasPanel(panels.ObjectAttributesPanel):
    name = attrs.TextAttr('name', label=_('Name'))
    site = attrs.RelatedObjectAttr('site', label=_('Site'), linkify=True)
    cluster = attrs.RelatedObjectAttr('cluster', label=_('Cluster'), linkify=True)
    show_footer = attrs.BooleanAttr('show_footer', label=_('Footer'))
    watermark = attrs.TextAttr('watermark', label=_('Watermark'))
    description = attrs.TextAttr('description', label=_('Description'))


class ApplicationPanel(panels.ObjectAttributesPanel):
    name = attrs.TextAttr('name', label=_('Name'))
    status = attrs.ChoiceAttr('status', label=_('Status'))
    version = attrs.TextAttr('version', label=_('Version'))
    icon = attrs.TextAttr('icon', label=_('Icon'))
    color = attrs.ColorAttr('color', label=_('Color'))
    style = attrs.ChoiceAttr('style', label=_('Style'))
    web_url = attrs.TemplatedAttr('web_url', label=_('URL'), template_name='netbox_service_canvas/inc/url_attr.html')
    description = attrs.TextAttr('description', label=_('Description'))


class ShapePanel(panels.ObjectAttributesPanel):
    name = attrs.TextAttr('name', label=_('Name'))
    icon = attrs.TextAttr('icon', label=_('Icon'))
    color = attrs.ColorAttr('color', label=_('Color'))
    style = attrs.ChoiceAttr('style', label=_('Style'))
    web_url = attrs.TemplatedAttr('web_url', label=_('URL'), template_name='netbox_service_canvas/inc/url_attr.html')
    description = attrs.TextAttr('description', label=_('Description'))
    docker_host = attrs.TextAttr('docker_host', label=_('Docker host'))
    compose_project = attrs.TextAttr('compose_project', label=_('Compose project'))
    compose_service = attrs.TextAttr('compose_service', label=_('Compose service'))
