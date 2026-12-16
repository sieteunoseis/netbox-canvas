from django import forms
from django.utils.translation import gettext_lazy as _

from dcim.models import Site
from netbox.forms import NetBoxModelBulkEditForm, PrimaryModelBulkEditForm
from utilities.forms import add_blank_choice
from utilities.forms.fields import ColorField, DynamicModelChoiceField
from utilities.forms.rendering import FieldSet
from utilities.forms.widgets import BulkEditNullBooleanSelect
from virtualization.models import Cluster

from ..choices import (
    ApplicationStatusChoices,
    ConnectionDirectionChoices,
    ConnectionKindChoices,
    ConnectionProtocolChoices,
    ConnectionStatusChoices,
)
from ..constants import PORT_MAX, PORT_MIN
from ..models import Application, Canvas, ConnectionHop, CustomIcon, ServiceConnection, Shape
from ..models.shapes import SHAPE_ICON_VALIDATOR, ShapeStyleChoices

__all__ = (
    'ApplicationBulkEditForm',
    'CanvasBulkEditForm',
    'ConnectionHopBulkEditForm',
    'ServiceConnectionBulkEditForm',
    'ShapeBulkEditForm',
    'CustomIconBulkEditForm',
)


class ServiceConnectionBulkEditForm(PrimaryModelBulkEditForm):
    direction = forms.ChoiceField(
        label=_('Direction'),
        choices=add_blank_choice(ConnectionDirectionChoices),
        required=False,
    )
    protocol = forms.ChoiceField(
        label=_('Protocol'),
        choices=add_blank_choice(ConnectionProtocolChoices),
        required=False,
    )
    port = forms.IntegerField(
        label=_('Port'),
        min_value=PORT_MIN,
        max_value=PORT_MAX,
        required=False,
    )
    data_description = forms.CharField(
        label=_('Data'),
        max_length=200,
        required=False,
    )
    status = forms.ChoiceField(
        label=_('Status'),
        choices=add_blank_choice(ConnectionStatusChoices),
        required=False,
    )

    kind = forms.ChoiceField(
        label=_('Kind'),
        choices=add_blank_choice(ConnectionKindChoices),
        required=False,
    )
    redundancy_group = forms.CharField(
        label=_('Redundancy group'),
        max_length=50,
        required=False,
    )

    model = ServiceConnection
    fieldsets = (
        FieldSet('direction', 'protocol', 'port', 'data_description', 'status', 'kind', 'redundancy_group',
                 'description'),
    )
    nullable_fields = ('port', 'data_description', 'redundancy_group', 'description', 'comments')


class ConnectionHopBulkEditForm(NetBoxModelBulkEditForm):
    note = forms.CharField(
        label=_('Note'),
        max_length=200,
        required=False,
    )

    model = ConnectionHop
    fieldsets = (
        FieldSet('note'),
    )
    nullable_fields = ('note',)


class CanvasBulkEditForm(PrimaryModelBulkEditForm):
    site = DynamicModelChoiceField(
        label=_('Site'),
        queryset=Site.objects.all(),
        required=False,
    )
    cluster = DynamicModelChoiceField(
        label=_('Cluster'),
        queryset=Cluster.objects.all(),
        required=False,
    )

    show_footer = forms.NullBooleanField(
        label=_('Show footer'),
        required=False,
        widget=BulkEditNullBooleanSelect(),
    )

    watermark = forms.CharField(
        label=_('Watermark'),
        max_length=40,
        required=False,
    )
    icon = forms.CharField(
        label=_('Link icon'),
        max_length=100,
        required=False,
        validators=(SHAPE_ICON_VALIDATOR,),
    )
    color = ColorField(
        label=_('Link color'),
        required=False,
    )
    style = forms.ChoiceField(
        label=_('Link style'),
        choices=add_blank_choice(ShapeStyleChoices.choices),
        required=False,
    )

    model = Canvas
    fieldsets = (
        FieldSet('site', 'cluster', 'description'),
        FieldSet('show_footer', 'watermark', name=_('Footer')),
        FieldSet('icon', 'color', 'style', name=_('Link appearance')),
    )
    nullable_fields = ('site', 'cluster', 'description', 'comments', 'watermark', 'icon', 'color')


class ApplicationBulkEditForm(PrimaryModelBulkEditForm):
    status = forms.ChoiceField(
        label=_('Status'),
        choices=add_blank_choice(ApplicationStatusChoices),
        required=False,
    )
    version = forms.CharField(
        label=_('Version'),
        max_length=50,
        required=False,
    )

    icon = forms.CharField(
        label=_('Icon'),
        max_length=100,
        required=False,
        validators=(SHAPE_ICON_VALIDATOR,),
    )
    color = ColorField(
        label=_('Color'),
        required=False,
    )
    style = forms.ChoiceField(
        label=_('Style'),
        choices=add_blank_choice(ShapeStyleChoices.choices),
        required=False,
    )

    model = Application
    fieldsets = (
        FieldSet('status', 'version', 'icon', 'color', 'style', 'description'),
    )
    nullable_fields = ('version', 'icon', 'color', 'description', 'comments')


class ShapeBulkEditForm(PrimaryModelBulkEditForm):
    icon = forms.CharField(
        label=_('Icon'),
        max_length=100,
        required=False,
        validators=(SHAPE_ICON_VALIDATOR,),
    )
    color = ColorField(
        label=_('Color'),
        required=False,
    )

    style = forms.ChoiceField(
        label=_('Style'),
        choices=add_blank_choice(ShapeStyleChoices.choices),
        required=False,
    )

    model = Shape
    fieldsets = (
        FieldSet('icon', 'color', 'style', 'description'),
    )
    nullable_fields = ('icon', 'color', 'description', 'comments')


class CustomIconBulkEditForm(PrimaryModelBulkEditForm):
    model = CustomIcon
    fieldsets = (
        FieldSet('description', name=_('Custom icon')),
    )
    nullable_fields = ('description', 'comments')
