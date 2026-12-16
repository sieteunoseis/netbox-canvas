from django.core.exceptions import ValidationError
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

# "mdi-<name>" (Material Design Icons, bundled with NetBox), "si-<slug>" (Simple Icons brand logos, bundled with the
# editor) or "custom-<slug>" (a CustomIcon uploaded by users)
SHAPE_ICON_VALIDATOR = RegexValidator(
    regex=r'^(mdi|si|custom)-[a-z0-9-]+$',
    message=_(
        'Use "mdi-<name>" (Material Design Icons), "si-<slug>" (Simple Icons brand logo) or "custom-<slug>" '
        '(uploaded custom icon).'
    ),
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
        help_text=_('e.g. mdi-cloud-outline, si-microsoftazure or custom-vocera'),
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

    # Optional Docker binding (netbox-docker-plugin): the shape stands for every container of one Docker Compose
    # service, matched by the com.docker.compose.* labels the agents sync, so scaling or recreating containers needs
    # no canvas change. Matched by name, not by foreign key, so the binding survives the plugin being reinstalled.
    # db_default keeps inserts from an older plugin version on a shared database working.
    docker_host = models.CharField(
        verbose_name=_('Docker host'),
        max_length=100,
        blank=True,
        default='',
        db_default='',
        help_text=_('Name of the Docker host in netbox-docker-plugin; empty matches the service on every host'),
    )
    compose_project = models.CharField(
        verbose_name=_('Compose project'),
        max_length=100,
        blank=True,
        default='',
        db_default='',
        help_text=_('Label com.docker.compose.project; empty matches any project'),
    )
    compose_service = models.CharField(
        verbose_name=_('Compose service'),
        max_length=100,
        blank=True,
        default='',
        db_default='',
        help_text=_('Label com.docker.compose.service, e.g. windmill_worker; binds the shape to its containers'),
    )

    clone_fields = ('icon', 'color', 'style', 'docker_host', 'compose_project')

    class Meta:
        ordering = ('name', 'pk')
        verbose_name = _('shape')
        verbose_name_plural = _('shapes')

    def __str__(self):
        return self.name

    def clean(self):
        super().clean()
        if (self.docker_host or self.compose_project) and not self.compose_service:
            raise ValidationError({'compose_service': _('Set the Compose service to bind the shape to Docker.')})

    @property
    def is_docker_bound(self):
        return bool(self.compose_service)

    def get_absolute_url(self):
        return reverse('plugins:netbox_service_canvas:shape', args=[self.pk])
