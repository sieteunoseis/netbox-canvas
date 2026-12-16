import django_tables2 as tables
from django.utils.translation import gettext_lazy as _

from netbox.tables import NetBoxTable, PrimaryModelTable, columns

from .models import Application, Canvas, ConnectionHop, CustomIcon, ServiceConnection, Shape

__all__ = (
    'ApplicationTable',
    'CanvasTable',
    'ConnectionHopTable',
    'ObjectServiceConnectionTable',
    'ServiceConnectionTable',
    'ShapeTable',
    'CustomIconTable',
)

RELATION_TEMPLATE = (
    '{% load i18n %}'
    '{% if value == "outgoing" %}'
    '<span class="badge text-bg-blue"><i class="mdi mdi-arrow-right"></i> {% trans "outgoing" %}</span>'
    '{% elif value == "incoming" %}'
    '<span class="badge text-bg-purple"><i class="mdi mdi-arrow-left"></i> {% trans "incoming" %}</span>'
    '{% else %}'
    '<span class="badge text-bg-teal"><i class="mdi mdi-swap-horizontal"></i> {% trans "both" %}</span>'
    '{% endif %}'
)


class ServiceConnectionTable(PrimaryModelTable):
    id = tables.Column(
        linkify=True,
        verbose_name=_('ID'),
    )
    source_type = columns.ContentTypeColumn(
        verbose_name=_('Source type'),
    )
    source = tables.Column(
        verbose_name=_('Source'),
        linkify=True,
        orderable=False,
    )
    direction = columns.ChoiceFieldColumn(
        verbose_name=_('Direction'),
    )
    target_type = columns.ContentTypeColumn(
        verbose_name=_('Target type'),
    )
    target = tables.Column(
        verbose_name=_('Target'),
        linkify=True,
        orderable=False,
    )
    protocol = columns.ChoiceFieldColumn(
        verbose_name=_('Protocol'),
    )
    status = columns.ChoiceFieldColumn(
        verbose_name=_('Status'),
    )
    hop_count = columns.LinkedCountColumn(
        viewname='plugins:netbox_service_canvas:connectionhop_list',
        url_params={'connection_id': 'pk'},
        verbose_name=_('Hops'),
    )
    tags = columns.TagColumn(
        url_name='plugins:netbox_service_canvas:serviceconnection_list',
    )

    class Meta(PrimaryModelTable.Meta):
        model = ServiceConnection
        fields = (
            'pk', 'id', 'source_type', 'source', 'direction', 'target_type', 'target', 'protocol', 'port',
            'data_description', 'status', 'kind', 'redundancy_group', 'hop_count', 'description', 'comments', 'tags',
            'created',
            'last_updated',
        )
        default_columns = (
            'pk', 'id', 'source', 'direction', 'target', 'protocol', 'port', 'data_description', 'status',
            'hop_count',
        )


class ObjectServiceConnectionTable(ServiceConnectionTable):
    """
    Used on the "Connections" tab of devices, VMs and services; `relation` is annotated by the view.
    """
    relation = columns.TemplateColumn(
        template_code=RELATION_TEMPLATE,
        verbose_name=_('Relation'),
    )

    class Meta(ServiceConnectionTable.Meta):
        fields = ('relation', *ServiceConnectionTable.Meta.fields)
        default_columns = (
            'pk', 'relation', 'source', 'target', 'protocol', 'port', 'data_description', 'status', 'hop_count',
        )


class ConnectionHopTable(NetBoxTable):
    connection = tables.Column(
        verbose_name=_('Connection'),
        linkify=True,
    )
    order = tables.Column(
        verbose_name=_('#'),
        linkify=True,
    )
    object_type = columns.ContentTypeColumn(
        verbose_name=_('Type'),
    )
    object = tables.Column(
        verbose_name=_('Via'),
        linkify=True,
        orderable=False,
    )
    tags = columns.TagColumn(
        url_name='plugins:netbox_service_canvas:connectionhop_list',
    )

    class Meta(NetBoxTable.Meta):
        model = ConnectionHop
        fields = (
            'pk', 'id', 'connection', 'order', 'object_type', 'object', 'note', 'tags', 'created', 'last_updated',
        )
        default_columns = ('pk', 'connection', 'order', 'object_type', 'object', 'note')


class CanvasTable(PrimaryModelTable):
    name = tables.Column(
        verbose_name=_('Name'),
        linkify=True,
    )
    site = tables.Column(
        verbose_name=_('Site'),
        linkify=True,
    )
    cluster = tables.Column(
        verbose_name=_('Cluster'),
        linkify=True,
    )
    show_footer = columns.BooleanColumn(
        verbose_name=_('Footer'),
    )
    watermark = tables.Column(
        verbose_name=_('Watermark'),
    )
    node_count = tables.Column(
        verbose_name=_('Nodes'),
    )
    color = columns.ColorColumn(
        verbose_name=_('Link color'),
    )
    style = columns.ChoiceFieldColumn(
        verbose_name=_('Link style'),
    )
    tags = columns.TagColumn(
        url_name='plugins:netbox_service_canvas:canvas_list',
    )

    class Meta(PrimaryModelTable.Meta):
        model = Canvas
        fields = (
            'pk', 'id', 'name', 'site', 'cluster', 'node_count', 'show_footer', 'watermark', 'icon', 'color', 'style',
            'description', 'comments', 'tags', 'created',
            'last_updated',
        )
        default_columns = ('pk', 'name', 'site', 'cluster', 'node_count', 'description')


class ApplicationTable(PrimaryModelTable):
    name = tables.Column(
        verbose_name=_('Name'),
        linkify=True,
    )
    status = columns.ChoiceFieldColumn(
        verbose_name=_('Status'),
    )
    web_url = tables.TemplateColumn(
        template_code='{% if value %}<a href="{{ value }}" target="_blank" rel="noopener">{{ value }}</a>{% endif %}',
        verbose_name=_('URL'),
    )
    services = columns.ManyToManyColumn(
        linkify_item=True,
        verbose_name=_('Services'),
    )
    service_count = tables.Column(
        verbose_name=_('Services'),
    )
    color = columns.ColorColumn(
        verbose_name=_('Color'),
    )
    style = columns.ChoiceFieldColumn(
        verbose_name=_('Style'),
    )
    tags = columns.TagColumn(
        url_name='plugins:netbox_service_canvas:application_list',
    )

    class Meta(PrimaryModelTable.Meta):
        model = Application
        fields = (
            'pk', 'id', 'name', 'status', 'version', 'icon', 'color', 'style', 'web_url', 'services', 'service_count',
            'description', 'comments', 'tags', 'created', 'last_updated',
        )
        default_columns = ('pk', 'name', 'status', 'version', 'web_url', 'services', 'description')


class ShapeTable(PrimaryModelTable):
    name = tables.Column(
        verbose_name=_('Name'),
        linkify=True,
    )
    icon = tables.Column(
        verbose_name=_('Icon'),
    )
    color = columns.ColorColumn(
        verbose_name=_('Color'),
    )
    style = columns.ChoiceFieldColumn(
        verbose_name=_('Style'),
    )
    web_url = tables.TemplateColumn(
        template_code='{% if value %}<a href="{{ value }}" target="_blank" rel="noopener">{{ value }}</a>{% endif %}',
        verbose_name=_('URL'),
    )
    tags = columns.TagColumn(
        url_name='plugins:netbox_service_canvas:shape_list',
    )

    class Meta(PrimaryModelTable.Meta):
        model = Shape
        fields = (
            'pk', 'id', 'name', 'icon', 'color', 'style', 'web_url', 'description', 'docker_host', 'compose_project',
            'compose_service', 'comments', 'tags', 'created',
            'last_updated',
        )
        default_columns = ('pk', 'name', 'icon', 'color', 'style', 'web_url', 'description')


class CustomIconTable(PrimaryModelTable):
    preview = tables.TemplateColumn(
        template_code='{% if record.image %}<img src="{{ record.image.url }}" alt="" '
                      'style="width:1.75rem;height:1.75rem;object-fit:contain">{% endif %}',
        verbose_name=_('Icon'),
        orderable=False,
    )
    name = tables.Column(
        verbose_name=_('Name'),
        linkify=True,
    )
    reference = tables.TemplateColumn(
        template_code='<code>{{ record.reference }}</code>',
        verbose_name=_('Reference'),
        order_by=('slug',),
    )
    tags = columns.TagColumn(
        url_name='plugins:netbox_service_canvas:customicon_list',
    )

    class Meta(PrimaryModelTable.Meta):
        model = CustomIcon
        fields = (
            'pk', 'id', 'preview', 'name', 'slug', 'reference', 'description', 'comments', 'tags', 'created',
            'last_updated',
        )
        default_columns = ('pk', 'preview', 'name', 'reference', 'description')
