"""
Shapes: generic boxes with a generic or brand icon. Descriptor, connections, YAML round trip, icon validation and the
editor permissions.
"""

import yaml
from dcim.models import Device, DeviceRole, DeviceType, Manufacturer, Site
from django.core.exceptions import ValidationError as DjangoValidationError
from django.test import RequestFactory
from django.urls import reverse
from rest_framework import status
from utilities.testing import APITestCase

from .. import graph
from ..models import Canvas, CanvasNode, ServiceConnection, Shape
from ..views import editor_config

NAMESPACE = "plugins-api:netbox_service_canvas"


class ShapeTest(APITestCase):

    @classmethod
    def setUpTestData(cls):
        site = Site.objects.create(name="Site 1", slug="site-1")
        manufacturer = Manufacturer.objects.create(name="Acme", slug="acme")
        device_type = DeviceType.objects.create(manufacturer=manufacturer, model="Server", slug="server")
        role = DeviceRole.objects.create(name="Server", slug="server")
        cls.server = Device.objects.create(name="app1", site=site, device_type=device_type, role=role)
        cls.cloud = Shape.objects.create(
            name="Internet", icon="mdi-cloud-outline", web_url="https://status.example.com", description="ISP"
        )
        cls.vendor = Shape.objects.create(name="Cisco Webex", icon="si-webex", color="00bceb", style="icon")
        cls.key = f"{graph.SHAPE}:{cls.cloud.pk}"

    def grant(self, *extra):
        self.add_permissions(
            "netbox_service_canvas.view_canvas",
            "netbox_service_canvas.view_shape",
            "netbox_service_canvas.view_serviceconnection",
            "dcim.view_device",
            *extra,
        )

    def canvas_with(self, *objects):
        canvas = Canvas.objects.create(name=f"Canvas {Canvas.objects.count() + 1}")
        for i, obj in enumerate(objects):
            CanvasNode.objects.create(canvas=canvas, object=obj, x=i * 300, y=0)
        return canvas

    def get(self, canvas, action):
        url = reverse(f"{NAMESPACE}-api:canvas-{action}", kwargs={"pk": canvas.pk})
        response = self.client.get(url, **self.header)
        self.assertHttpStatus(response, status.HTTP_200_OK)
        return response.data

    def test_descriptor(self):
        self.grant()
        data = self.get(self.canvas_with(self.cloud, self.vendor), "graph")
        desc = data["objects"][self.key]
        self.assertEqual((desc["type"], desc["name"], desc["icon"]), ("shape", "Internet", "mdi-cloud-outline"))
        self.assertEqual(desc["shape"]["web_url"], "https://status.example.com")
        vendor = data["objects"][f"{graph.SHAPE}:{self.vendor.pk}"]
        self.assertEqual((vendor["shape"]["icon"], vendor["shape"]["color"]), ("si-webex", "00bceb"))
        self.assertEqual((desc["shape"]["style"], vendor["shape"]["style"]), ("card", "icon"))

    def test_connection_to_shape(self):
        conn = ServiceConnection(source=self.server, target=self.cloud, protocol="tcp", port=443)
        conn.full_clean()
        conn.save()
        self.grant()
        data = self.get(self.canvas_with(self.server, self.cloud), "graph")
        self.assertEqual([f["id"] for f in data["edges"]["flows"]], [conn.pk])

    def test_icon_validation(self):
        for icon in ("mdi-cloud", "si-microsoftazure", ""):
            Shape(name="ok", icon=icon).full_clean()
        for icon in ("cloud", "fa-cloud", "si-Bad Name"):
            with self.assertRaises(DjangoValidationError):
                Shape(name="bad", icon=icon).full_clean()

    def test_yaml_round_trip(self):
        Shape.objects.create(name="Internet", icon="mdi-web")  # same name: exported with "@<pk>"
        self.grant(
            "netbox_service_canvas.change_canvas",
            "netbox_service_canvas.add_canvasnode",
            "netbox_service_canvas.change_canvasnode",
            "netbox_service_canvas.delete_canvasnode",
            "netbox_service_canvas.add_canvasgroup",
            "netbox_service_canvas.change_canvasgroup",
            "netbox_service_canvas.delete_canvasgroup",
            "netbox_service_canvas.add_canvasnote",
            "netbox_service_canvas.change_canvasnote",
            "netbox_service_canvas.delete_canvasnote",
        )
        canvas = self.canvas_with(self.cloud)
        text = self.client.get(
            reverse(f"{NAMESPACE}-api:canvas-export", kwargs={"pk": canvas.pk}), **self.header
        ).content.decode()
        nodes = yaml.safe_load(text)["nodes"]
        self.assertIn({"shape": f"Internet@{self.cloud.pk}", "x": 0, "y": 0}, nodes)
        copy = Canvas.objects.create(name="Copy")
        url = reverse(f"{NAMESPACE}-api:canvas-import", kwargs={"pk": copy.pk})
        response = self.client.post(url, {"yaml": text, "dry_run": False}, format="json", **self.header)
        self.assertHttpStatus(response, status.HTTP_200_OK)
        self.assertEqual(list(copy.nodes.values_list("object_id", flat=True)), [self.cloud.pk])

    def test_editor_perms(self):
        self.add_permissions("netbox_service_canvas.view_canvas", "netbox_service_canvas.add_shape")
        request = RequestFactory().get("/")
        request.user = self.user
        perms = editor_config(request, self.canvas_with())["perms"]
        self.assertTrue(perms["add_shape"])
        self.assertFalse(perms["change_shape"])


class ShapeImageTest(APITestCase):
    """The server-drawn canvas image (share link, list tiles) draws large-icon shapes like the editor does."""

    def test_large_icon_shape(self):
        from .. import thumbnail
        from ..mdi_paths import PATHS

        pager = Shape.objects.create(name="Pager", icon="mdi-message-badge-outline", color="ff0000", style="icon")
        card = Shape.objects.create(name="Cloud", icon="mdi-cloud-outline")
        canvas = Canvas.objects.create(name="Image")
        CanvasNode.objects.create(canvas=canvas, object=pager, x=0, y=0)
        CanvasNode.objects.create(canvas=canvas, object=card, x=300, y=0)
        svg = thumbnail.canvas_svg(canvas, None)
        self.assertIn(PATHS["mdi-message-badge-outline"], svg)  # its own icon, not the generic fallback
        self.assertIn('fill="#ff0000"', svg)
        self.assertIn('text-anchor="middle" fill="#1d273b">Pager</text>', svg)  # caption under the icon
        self.assertEqual(svg.count('<rect x="0" y="0"'), 0)  # no card box behind the large icon
        self.assertIn('<rect x="300" y="0"', svg)
