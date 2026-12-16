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
from django.urls import reverse
from PIL import Image
from utilities.exceptions import AbortRequest
from rest_framework import status
from utilities.testing import APITestCase, TestCase

from .. import canvas_yaml, graph, thumbnail
from ..mdi_paths import PATHS
from ..models import Application, Canvas, CanvasNode, CustomIcon, Shape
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


@override_settings(MEDIA_ROOT=MEDIA)
class CustomIconViewTest(TestCase):

    @classmethod
    def setUpTestData(cls):
        cls.icon = CustomIcon.objects.create(name='Vocera', slug='vocera', image=upload('v.png', raster()))

    def test_list_cards_and_table(self):
        self.add_permissions('netbox_service_canvas.view_customicon')
        url = reverse('plugins:netbox_service_canvas:customicon_list')
        cards = self.client.get(url)
        self.assertHttpStatus(cards, 200)
        self.assertContains(cards, 'custom-vocera')
        self.assertContains(cards, self.icon.image.url)
        self.assertHttpStatus(self.client.get(url + '?view=table'), 200)

    def test_detail(self):
        self.add_permissions('netbox_service_canvas.view_customicon')
        response = self.client.get(self.icon.get_absolute_url())
        self.assertHttpStatus(response, 200)
        self.assertContains(response, self.icon.image.url)

    def test_upload(self):
        self.add_permissions('netbox_service_canvas.add_customicon')
        response = self.client.post(reverse('plugins:netbox_service_canvas:customicon_add'), {
            'name': 'Spok', 'slug': 'spok', 'image': upload('spok.webp', raster('WEBP')),
        })
        self.assertHttpStatus(response, 302)
        self.assertTrue(CustomIcon.objects.filter(slug='spok', image__startswith='netbox-canvas-icons/').exists())

    def test_upload_unsafe_svg_refused(self):
        self.add_permissions('netbox_service_canvas.add_customicon')
        response = self.client.post(reverse('plugins:netbox_service_canvas:customicon_add'), {
            'name': 'Bad', 'slug': 'bad', 'image': upload('bad.svg', SVG_UNSAFE['onload']),
        })
        self.assertHttpStatus(response, 200)  # form shown again with the error
        self.assertFalse(CustomIcon.objects.filter(slug='bad').exists())

    def test_delete_in_use_shows_error(self):
        self.add_permissions('netbox_service_canvas.delete_customicon')
        Shape.objects.create(name='Badge', icon='custom-vocera')
        url = reverse('plugins:netbox_service_canvas:customicon_delete', kwargs={'pk': self.icon.pk})
        self.client.post(url, {'confirm': True})
        self.assertTrue(CustomIcon.objects.filter(pk=self.icon.pk).exists())

    def test_shape_cards_show_custom_picture(self):
        self.add_permissions('netbox_service_canvas.view_shape')
        Shape.objects.create(name='Badge', icon='custom-vocera', style='icon')
        response = self.client.get(reverse('plugins:netbox_service_canvas:shape_list'))
        self.assertContains(response, f'<img class="nsc-custom-icon" src="{self.icon.image.url}"')

    def test_editor_config_lists_custom_icons(self):
        canvas = Canvas.objects.create(name='Homelab')
        self.add_permissions('netbox_service_canvas.view_canvas')
        response = self.client.get(reverse('plugins:netbox_service_canvas:canvas_editor', kwargs={'pk': canvas.pk}))
        config = response.context['editor_config']
        self.assertEqual(config['custom_icons'], [{'slug': 'vocera', 'name': 'Vocera', 'url': self.icon.image.url}])
        self.assertFalse(config['perms']['add_customicon'])
        self.assertFalse(config['perms']['change_linked_canvas'])
        self.assertEqual(config['urls']['custom_icon_add'], reverse('plugins:netbox_service_canvas:customicon_add'))


@override_settings(MEDIA_ROOT=MEDIA)
class CustomIconAPITest(APITestCase):

    def test_list(self):
        icon = CustomIcon.objects.create(name='Vocera', slug='vocera', image=upload('v.png', raster()))
        self.add_permissions('netbox_service_canvas.view_customicon')
        response = self.client.get(reverse('plugins-api:netbox_service_canvas-api:customicon-list'), **self.header)
        self.assertHttpStatus(response, status.HTTP_200_OK)
        row = response.data['results'][0]
        self.assertEqual(row['reference'], 'custom-vocera')
        self.assertTrue(row['image'].endswith(icon.image.url))

    def test_delete_in_use_refused(self):
        icon = CustomIcon.objects.create(name='Vocera', slug='vocera', image=upload('v.png', raster()))
        Application.objects.create(name='Vocera', icon='custom-vocera')
        self.add_permissions('netbox_service_canvas.delete_customicon')
        url = reverse('plugins-api:netbox_service_canvas-api:customicon-detail', kwargs={'pk': icon.pk})
        response = self.client.delete(url, **self.header)
        self.assertHttpStatus(response, status.HTTP_400_BAD_REQUEST)
        self.assertTrue(CustomIcon.objects.filter(pk=icon.pk).exists())


class CanvasLinkStyleTest(APITestCase):
    """A canvas carries the icon, color and style other canvases draw a link to it with."""

    @classmethod
    def setUpTestData(cls):
        cls.target = Canvas.objects.create(name='UC A SIDE', icon='mdi-phone-voip', color='ff0000', style='icon')
        cls.plain = Canvas.objects.create(name='Plain')
        cls.canvas = Canvas.objects.create(name='Overview')
        CanvasNode.objects.create(canvas=cls.canvas, object=cls.target, x=0, y=0)
        CanvasNode.objects.create(canvas=cls.canvas, object=cls.plain, x=300, y=0)

    def test_defaults(self):
        self.assertEqual((self.plain.icon, self.plain.color, self.plain.style), ('', '', 'card'))

    def test_icon_validation(self):
        Canvas(name='X', icon='custom-vocera').full_clean()
        with self.assertRaises(ValidationError):
            Canvas(name='Y', icon='fa-cog').full_clean()

    def test_descriptor(self):
        self.add_permissions('netbox_service_canvas.view_canvas')
        url = reverse('plugins-api:netbox_service_canvas-api:canvas-graph', kwargs={'pk': self.canvas.pk})
        response = self.client.get(url, **self.header)
        self.assertHttpStatus(response, status.HTTP_200_OK)
        link = response.data['objects'][f'{graph.CANVAS_LABEL}:{self.target.pk}']['canvas_link']
        self.assertEqual((link['icon'], link['color'], link['style']), ('mdi-phone-voip', 'ff0000', 'icon'))

    def test_api_patch(self):
        self.add_permissions('netbox_service_canvas.change_canvas')
        url = reverse('plugins-api:netbox_service_canvas-api:canvas-detail', kwargs={'pk': self.plain.pk})
        response = self.client.patch(url, {'icon': 'custom-spok', 'style': 'icon'}, format='json', **self.header)
        self.assertHttpStatus(response, status.HTTP_200_OK)
        self.plain.refresh_from_db()
        self.assertEqual((self.plain.icon, self.plain.style), ('custom-spok', 'icon'))

    def test_thumbnail_canvas_icon(self):
        svg = thumbnail.canvas_svg(self.canvas, None)
        self.assertIn(PATHS['mdi-phone-voip'], svg)
        self.assertIn('fill="#ff0000"', svg)
        self.assertNotIn('<rect x="0" y="0"', svg)  # large icon: no card box
        self.assertIn('<rect x="300" y="0"', svg)  # the plain link stays a card

    def test_thumbnail_custom_icon_falls_back(self):
        Canvas.objects.filter(pk=self.target.pk).update(icon='custom-vocera')
        svg = thumbnail.canvas_svg(self.canvas, None)
        self.assertIn(PATHS[thumbnail.TYPE_ICONS['canvas']], svg)

    def test_yaml_round_trip(self):
        data = canvas_yaml.export_canvas(self.target, self.user)
        self.assertEqual(data['canvas']['link'], {'icon': 'mdi-phone-voip', 'color': 'ff0000', 'style': 'icon'})
        self.assertNotIn('link', canvas_yaml.export_canvas(self.plain, self.user)['canvas'])
        self.user.is_superuser = True
        self.user.save()
        canvas_yaml.import_canvas(self.plain, self.user, data)
        self.plain.refresh_from_db()
        self.assertEqual((self.plain.icon, self.plain.color, self.plain.style), ('mdi-phone-voip', 'ff0000', 'icon'))
