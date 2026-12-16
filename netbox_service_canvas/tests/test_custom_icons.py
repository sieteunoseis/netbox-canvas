"""
Custom icons: upload validation (type, size, unsafe SVG), protection while in use, the "custom-" icon reference, the
NetBox views and REST API, and the editor bootstrap list.
"""
import io
import shutil
import tempfile

from django.core.exceptions import ValidationError
from django.core.files.uploadedfile import SimpleUploadedFile
from django.test import override_settings
from PIL import Image
from utilities.exceptions import AbortRequest
from utilities.testing import TestCase

from ..models import Application, Canvas, CustomIcon, Shape
from ..models.icons import validate_icon_file
from ..models.shapes import SHAPE_ICON_VALIDATOR

MEDIA = tempfile.mkdtemp(prefix='nsc-icons-')

SVG_OK = b'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24"><path d="M0 0h24v24H0z" fill="#f00"/></svg>'
SVG_UNSAFE = {
    'script': b'<svg xmlns="http://www.w3.org/2000/svg"><script>alert(1)</script></svg>',
    'onload': b'<svg xmlns="http://www.w3.org/2000/svg" onload="alert(1)"/>',
    'external href': (
        b'<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink">'
        b'<image xlink:href="https://evil.example/x.png"/></svg>'
    ),
    'foreignObject': b'<svg xmlns="http://www.w3.org/2000/svg"><foreignObject><p>x</p></foreignObject></svg>',
    'javascript url': b'<svg xmlns="http://www.w3.org/2000/svg"><a href="javascript:alert(1)"><path/></a></svg>',
    'entity': b'<!DOCTYPE svg [<!ENTITY x "y">]><svg xmlns="http://www.w3.org/2000/svg"/>',
    'style import': b'<svg xmlns="http://www.w3.org/2000/svg"><style>@import url(https://e.x/a.css);</style></svg>',
}


def raster(fmt='PNG', size=(8, 8)):
    buf = io.BytesIO()
    Image.new('RGBA' if fmt != 'JPEG' else 'RGB', size, (255, 0, 0, 255) if fmt != 'JPEG' else (255, 0, 0)).save(
        buf, fmt
    )
    return buf.getvalue()


def upload(name, data):
    return SimpleUploadedFile(name, data)


@override_settings(MEDIA_ROOT=MEDIA)
class CustomIconModelTest(TestCase):

    @classmethod
    def tearDownClass(cls):
        super().tearDownClass()
        shutil.rmtree(MEDIA, ignore_errors=True)

    def test_allowed_types(self):
        for name, data in (
            ('a.png', raster('PNG')), ('a.webp', raster('WEBP')), ('a.jpg', raster('JPEG')),
            ('a.jpeg', raster('JPEG')), ('a.svg', SVG_OK), ('A.PNG', raster('PNG')),
        ):
            with self.subTest(name=name):
                validate_icon_file(upload(name, data))

    def test_bad_extension_refused(self):
        with self.assertRaises(ValidationError):
            validate_icon_file(upload('a.gif', raster('GIF')))

    def test_oversize_refused(self):
        with self.assertRaises(ValidationError):
            validate_icon_file(upload('a.png', raster('PNG') + b'\0' * (512 * 1024)))

    def test_not_an_image_refused(self):
        with self.assertRaises(ValidationError):
            validate_icon_file(upload('a.png', b'not a png'))

    def test_content_must_match_extension(self):
        with self.assertRaises(ValidationError):
            validate_icon_file(upload('a.png', raster('JPEG')))

    def test_svg_unsafe_refused(self):
        for label, data in SVG_UNSAFE.items():
            with self.subTest(label), self.assertRaises(ValidationError):
                validate_icon_file(upload('a.svg', data))

    def test_svg_internal_href_and_data_image_allowed(self):
        validate_icon_file(upload('a.svg', (
            b'<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink">'
            b'<defs><path id="p" d="M0 0h1v1z"/></defs><use xlink:href="#p"/>'
            b'<image href="data:image/png;base64,AAAA"/></svg>'
        )))

    def test_reference_passes_icon_validator(self):
        icon = CustomIcon.objects.create(name='Vocera', slug='vocera', image=upload('v.png', raster()))
        self.assertEqual(icon.reference, 'custom-vocera')
        SHAPE_ICON_VALIDATOR('custom-vocera')
        with self.assertRaises(ValidationError):
            SHAPE_ICON_VALIDATOR('custom-Vocera')

    def test_delete_in_use_refused(self):
        icon = CustomIcon.objects.create(name='Vocera', slug='vocera', image=upload('v.png', raster()))
        for model, kwargs in ((Shape, {'name': 'Badge'}), (Application, {'name': 'Vocera'}), (Canvas, {'name': 'V'})):
            with self.subTest(model=model.__name__):
                obj = model.objects.create(icon='custom-vocera', **kwargs)
                with self.assertRaises(AbortRequest):
                    icon.delete()
                obj.delete()
        icon.delete()
        self.assertFalse(CustomIcon.objects.exists())

    def test_slug_rename_in_use_refused(self):
        icon = CustomIcon.objects.create(name='Vocera', slug='vocera', image=upload('v.png', raster()))
        Shape.objects.create(name='Badge', icon='custom-vocera')
        icon = CustomIcon.objects.get(pk=icon.pk)
        icon.slug = 'vocera-badge'
        with self.assertRaises(ValidationError):
            icon.full_clean()

    def test_replaced_and_deleted_files_removed(self):
        icon = CustomIcon.objects.create(name='Spok', slug='spok', image=upload('s.png', raster()))
        storage, first = icon.image.storage, icon.image.name
        icon = CustomIcon.objects.get(pk=icon.pk)
        icon.image = upload('s2.webp', raster('WEBP'))
        icon.save()
        self.assertFalse(storage.exists(first))
        second = icon.image.name
        self.assertTrue(storage.exists(second))
        icon.delete()
        self.assertFalse(storage.exists(second))
