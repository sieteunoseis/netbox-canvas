"""
Custom icons: pictures users upload themselves (PNG, SVG, WebP, JPEG), e.g. product logos that neither Material Design
Icons nor Simple Icons carry. Shapes, applications and canvases reference one as "custom-<slug>"; the editor draws it as
an <img>, never inline, so an SVG cannot run scripts (NetBox also serves media with a sandbox CSP).
"""
import os
import re
from xml.etree import ElementTree

from django.core.exceptions import ValidationError
from django.db import models
from django.urls import reverse
from django.utils.translation import gettext_lazy as _
from netbox.models import PrimaryModel
from utilities.exceptions import AbortRequest

__all__ = (
    'CUSTOM_ICON_PREFIX',
    'CustomIcon',
    'icon_users',
    'validate_icon_file',
)

CUSTOM_ICON_PREFIX = 'custom-'
ICON_EXTENSIONS = ('.png', '.svg', '.webp', '.jpg', '.jpeg')
ICON_MAX_BYTES = 512 * 1024
# Raster formats Pillow must recognise for each extension
_RASTER_FORMATS = {'.png': 'PNG', '.webp': 'WEBP', '.jpg': 'JPEG', '.jpeg': 'JPEG'}
_SVG_REFUSED_TAGS = ('script', 'foreignobject', 'iframe', 'embed', 'object')


def _local(name):
    """Tag or attribute name without its XML namespace, lower case."""
    return name.rsplit('}', 1)[-1].lower()


def _check_svg(data):
    try:
        root = ElementTree.fromstring(data)
    except ElementTree.ParseError:
        raise ValidationError(_('The SVG file is not valid XML.'))
    if _local(root.tag) != 'svg':
        raise ValidationError(_('The file is not an SVG image.'))
    if b'<!ENTITY' in data or b'<!DOCTYPE' in data.upper():
        raise ValidationError(_('SVG files with a DOCTYPE or entities are not allowed.'))
    for element in root.iter():
        tag = _local(element.tag)
        if tag in _SVG_REFUSED_TAGS:
            raise ValidationError(_('SVG files may not contain <{tag}> elements.').format(tag=tag))
        for attr, value in element.attrib.items():
            name = _local(attr)
            if name.startswith('on'):
                raise ValidationError(_('SVG files may not contain event handlers ({name}).').format(name=name))
            if name == 'href' and not (value.startswith('#') or value.startswith('data:image/')):
                raise ValidationError(_('SVG files may only link to their own elements or embedded images.'))
            if 'javascript:' in value.replace(' ', '').lower():
                raise ValidationError(_('SVG files may not contain scripts.'))
        if tag == 'style' and re.search(r'@import|url\(\s*["\']?(?!#|data:)', element.text or '', re.I):
            raise ValidationError(_('SVG styles may not load external files.'))


def _check_raster(file, ext):
    from PIL import Image

    try:
        file.seek(0)
        with Image.open(file) as img:
            img.verify()
            fmt = img.format
    except Exception:
        raise ValidationError(_('The file is not a readable image.'))
    finally:
        file.seek(0)
    if fmt != _RASTER_FORMATS[ext]:
        raise ValidationError(_('The file content ({fmt}) does not match its extension.').format(fmt=fmt))


def validate_icon_file(file):
    """Validator for the uploaded icon: allowed type, size, and for SVG no scripts or external references."""
    ext = os.path.splitext(file.name or '')[1].lower()
    if ext not in ICON_EXTENSIONS:
        raise ValidationError(_('Upload a PNG, SVG, WebP or JPEG file.'))
    if file.size is not None and file.size > ICON_MAX_BYTES:
        raise ValidationError(_('The file is larger than 512 KB.'))
    if ext == '.svg':
        file.seek(0)
        data = file.read()
        file.seek(0)
        _check_svg(data if isinstance(data, bytes) else data.encode())
    else:
        _check_raster(file, ext)


def icon_users(reference):
    """Shapes, applications and canvases whose icon is `reference` ("custom-<slug>")."""
    from .applications import Application
    from .canvas import Canvas
    from .shapes import Shape

    users = []
    for model in (Shape, Application, Canvas):
        users.extend(model.objects.filter(icon=reference).order_by('pk'))
    return users


def _in_use_message(reference, users):
    names = ', '.join(f'{obj._meta.verbose_name} "{obj}"' for obj in users[:5])
    more = len(users) - 5
    if more > 0:
        names += f' and {more} more'
    return _('Icon {reference} is still used by {names}.').format(reference=reference, names=names)


class CustomIcon(PrimaryModel):
    """
    A picture uploaded by a user, referenced as "custom-<slug>" from shapes, applications and canvases.
    """
    name = models.CharField(
        verbose_name=_('name'),
        max_length=100,
        unique=True,
    )
    slug = models.SlugField(
        verbose_name=_('slug'),
        max_length=100,
        unique=True,
        help_text=_('Shapes, applications and canvases use the icon as "custom-<slug>"'),
    )
    image = models.FileField(
        verbose_name=_('image'),
        upload_to='netbox-canvas-icons/',
        validators=(validate_icon_file,),
        help_text=_('PNG, SVG, WebP or JPEG, at most 512 KB. Square pictures with a transparent background look best.'),
    )

    class Meta:
        ordering = ('name', 'pk')
        verbose_name = _('custom icon')
        verbose_name_plural = _('custom icons')

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self._original_slug = self.__dict__.get('slug')
        self._original_image = self.__dict__.get('image')

    def __str__(self):
        return self.name

    @property
    def reference(self):
        return f'{CUSTOM_ICON_PREFIX}{self.slug}'

    def get_absolute_url(self):
        return reverse('plugins:netbox_service_canvas:customicon', args=[self.pk])

    def clean(self):
        super().clean()
        if self.slug and not re.fullmatch(r'[a-z0-9-]+', self.slug):
            raise ValidationError({'slug': _('Use lower-case letters, digits and hyphens only.')})
        if self.pk and self._original_slug and self.slug != self._original_slug:
            users = icon_users(f'{CUSTOM_ICON_PREFIX}{self._original_slug}')
            if users:
                raise ValidationError({'slug': _in_use_message(f'{CUSTOM_ICON_PREFIX}{self._original_slug}', users)})

    def save(self, *args, **kwargs):
        old = self._original_image
        super().save(*args, **kwargs)
        # A replaced picture: remove the old file so the media folder does not fill up with orphans
        if old and str(old) != str(self.image.name):
            self.image.storage.delete(str(old))
        self._original_slug = self.slug
        self._original_image = self.image.name

    def delete(self, *args, **kwargs):
        users = icon_users(self.reference)
        if users:
            raise AbortRequest(_in_use_message(self.reference, users))
        name = self.image.name
        storage = self.image.storage
        result = super().delete(*args, **kwargs)
        if name:
            storage.delete(name)
        return result
