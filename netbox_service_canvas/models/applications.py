from django.db import models
from django.urls import reverse
from django.utils.translation import gettext_lazy as _

from netbox.models import PrimaryModel
from utilities.fields import ColorField

from ..choices import ApplicationStatusChoices
from .shapes import SHAPE_ICON_VALIDATOR, ShapeStyleChoices

__all__ = (
    'Application',
)


class Application(PrimaryModel):
    """
    A piece of software as users know it (e.g. "Grafana", "Paperless"). An application is made up of one or more
    NetBox services; the hosts it runs on follow from those services (Service.parent). The link lives on this plugin's
    side as a many-to-many relation, so NetBox core models stay untouched.
    """
    name = models.CharField(
        verbose_name=_('name'),
        max_length=100,
        unique=True,
    )
    status = models.CharField(
        verbose_name=_('status'),
        max_length=50,
        choices=ApplicationStatusChoices,
        default=ApplicationStatusChoices.STATUS_ACTIVE,
    )
    version = models.CharField(
        verbose_name=_('version'),
        max_length=50,
        blank=True,
    )
    web_url = models.URLField(
        verbose_name=_('URL'),
        max_length=200,
        blank=True,
        help_text=_('Where users reach the application, e.g. https://grafana.example.com'),
    )
    # Any Material Design icon or Simple Icons brand logo, like shapes; the editor's picker suggests common ones
    icon = models.CharField(
        verbose_name=_('icon'),
        max_length=100,
        blank=True,
        validators=(SHAPE_ICON_VALIDATOR,),
        help_text=_('e.g. mdi-database, si-cisco or custom-vocera'),
    )
    # db_default: netbox-dev and prod share one database; prod on an older release inserts applications without it
    color = ColorField(
        verbose_name=_('color'),
        blank=True,
        default='',
        db_default='',
        help_text=_('Icon color; empty uses the brand color or the theme color'),
    )
    # Drawn like a shape: a box, or a large icon with the name under it. db_default for the shared database (above)
    style = models.CharField(
        verbose_name=_('style'),
        max_length=10,
        choices=ShapeStyleChoices.choices,
        default=ShapeStyleChoices.CARD,
        db_default=ShapeStyleChoices.CARD,
        help_text=_('Card: a box like other objects. Large icon: a big icon with a small label under it.'),
    )
    services = models.ManyToManyField(
        to='ipam.Service',
        related_name='service_canvas_applications',
        blank=True,
        verbose_name=_('services'),
    )

    clone_fields = ('status', 'version', 'icon', 'color', 'style')

    class Meta:
        ordering = ('name',)
        verbose_name = _('application')
        verbose_name_plural = _('applications')

    def __str__(self):
        return self.name

    def get_absolute_url(self):
        return reverse('plugins:netbox_service_canvas:application', args=[self.pk])

    def get_status_color(self):
        return ApplicationStatusChoices.colors.get(self.status)
