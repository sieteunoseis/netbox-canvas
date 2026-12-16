from unittest import mock

from django.test import SimpleTestCase
from utilities.testing import TestCase

from ..models import Canvas, CanvasNode
from ..node_colors import blend, parse
from ..thumbnail import canvas_svg
from .utils import create_base_objects


class NodeColorsSettingTest(SimpleTestCase):

    def test_color_or_color_and_background(self):
        self.assertEqual(
            parse({'application': '#9C27B0', 'service': {'color': '1971c2', 'background': '#e7f1fb'}}),
            {
                'application': {'color': '9c27b0', 'background': None},
                'service': {'color': '1971c2', 'background': 'e7f1fb'},
            },
        )

    def test_background_only(self):
        self.assertEqual(
            parse({'shape': {'background': '#fff3bf'}}), {'shape': {'color': None, 'background': 'fff3bf'}},
        )

    def test_invalid_entries_are_skipped(self):
        with self.assertLogs('netbox_service_canvas.node_colors', level='WARNING'):
            self.assertEqual(parse({'toaster': '#ffffff', 'device': 'red', 'vlan': {}}), {})
        with self.assertLogs('netbox_service_canvas.node_colors', level='WARNING'):
            self.assertEqual(parse(['device']), {})
        self.assertEqual(parse({}), {})
        self.assertEqual(parse(None), {})

    def test_blend(self):
        self.assertEqual(blend('#000000', '#ffffff', 0.5), '#808080')
        self.assertEqual(blend('9c27b0', 'ffffff'), blend('#9c27b0', '#ffffff', 0.15))


class NodeColorsImageTest(TestCase):

    @classmethod
    def setUpTestData(cls):
        o = create_base_objects()
        cls.canvas = Canvas.objects.create(name='Colors')
        CanvasNode.objects.create(canvas=cls.canvas, object=o['device1'], x=0, y=0)
        CanvasNode.objects.create(canvas=cls.canvas, object=o['grafana'], x=300, y=0)

    def test_type_colors_in_preview_image(self):
        colors = parse({'device': '#1971c2', 'service': {'color': '#2f9e44', 'background': '#ebfbee'}})
        with mock.patch('netbox_service_canvas.thumbnail.node_colors', return_value=colors):
            svg = canvas_svg(self.canvas, None)
        self.assertIn(f'fill="{blend("1971c2", "#ffffff")}"', svg)  # device: tint of its color on the light card
        self.assertIn('stroke="#1971c2"', svg)
        self.assertIn('fill="#ebfbee"', svg)  # service: background as set
        self.assertIn('stroke="#2f9e44"', svg)

    def test_without_setting_nothing_changes(self):
        with mock.patch('netbox_service_canvas.thumbnail.node_colors', return_value={}):
            svg = canvas_svg(self.canvas, None)
        self.assertNotIn('#1971c2', svg)
