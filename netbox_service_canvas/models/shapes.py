from django.core.validators import RegexValidator
from django.db import models
from django.urls import reverse
from django.utils.translation import gettext_lazy as _

from netbox.models import PrimaryModel
from utilities.fields import ColorField

__all__ = (
    'Shape',
    'SHAPE_ICON_VALIDATOR',
    'ShapeStyleChoices',
)

# "mdi-<name>" (Material Design Icons, bundled with NetBox) or "si-<slug>" (Simple Icons brand logos, bundled with the
# editor)
SHAPE_ICON_VALIDATOR = RegexValidator(
    regex=r'^(mdi|si)-[a-z0-9-]+$',
    message=_('Use "mdi-<name>" (Material Design Icons) or "si-<slug>" (Simple Icons brand logo).'),
)


class ShapeStyleChoices(models.TextChoices):
    CARD = 'card', _('Card')
    ICON = 'icon', _('Large icon')


class Shape(PrimaryModel):
    """
    A generic box for a canvas that is not a NetBox object: a cloud, a PC, a camera, a SaaS vendor. It carries a name,
    an icon (generic or brand logo) and an optional color and URL. Shapes are reusable across canvases and can be the
    source or target of a service connection, so they take part in impact analysis.
    """
    name = models.CharField(
        verbose_name=_('name'),
        max_length=100,
    )
    icon = models.CharField(
        verbose_name=_('icon'),
        max_length=100,
        blank=True,
        validators=(SHAPE_ICON_VALIDATOR,),
        help_text=_('e.g. mdi-cloud-outline, mdi-desktop-classic or si-microsoftazure'),
    )
    color = ColorField(
        verbose_name=_('color'),
        blank=True,
        help_text=_('Icon color; empty uses the brand color or the theme color'),
    )
    style = models.CharField(
        verbose_name=_('style'),
        max_length=10,
        choices=ShapeStyleChoices.choices,
        default=ShapeStyleChoices.CARD,
        help_text=_('Card: a box like other objects. Large icon: a big icon with a small label under it.'),
    )
    web_url = models.URLField(
        verbose_name=_('URL'),
        max_length=200,
        blank=True,
    )

    clone_fields = ('icon', 'color', 'style')

    class Meta:
        ordering = ('name', 'pk')
        verbose_name = _('shape')
        verbose_name_plural = _('shapes')

    def __str__(self):
        return self.name

    def get_absolute_url(self):
        return reverse('plugins:netbox_service_canvas:shape', args=[self.pk])
