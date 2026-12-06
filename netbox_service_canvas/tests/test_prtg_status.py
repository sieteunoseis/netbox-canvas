"""PRTG status overlay: worst sensor status per host on a canvas, from netbox-prtg's cached tables."""

from unittest import mock

from django.urls import reverse
from rest_framework import status
from utilities.testing import APITestCase, TestCase

from .. import prtg_status
from ..models import Canvas, CanvasNode
from .utils import create_base_objects

PRTG = {
    "devices": [
        {"objid": 100, "device": "device 1.ohsu.edu", "host": "10.0.0.1"},
        {"objid": 200, "device": "Other name", "host": "x"},
        {"objid": 300, "device": "VM 1", "host": "10.0.0.3"},
    ],
    "sensors": [
        {"objid": 1, "parentid": 100, "status": "Up"},
        {"objid": 2, "parentid": 100, "status": "Warning"},
        {"objid": 3, "parentid": 200, "status": "Down (Acknowledged)"},
        {"objid": 4, "parentid": 300, "status": "Paused (paused by user)"},
    ],
    "base_url": "https://prtg.example.com",
}


class WorstTest(TestCase):

    def test_worst(self):
        self.assertEqual(prtg_status.worst(["Up", "Warning", "Down (Acknowledged)"]), "down")
        self.assertEqual(prtg_status.worst(["Up", "Unusual"]), "warning")
        self.assertEqual(prtg_status.worst(["Up", "Paused (paused by user)"]), "up")
        self.assertEqual(prtg_status.worst(["Paused (paused by parent)"]), "paused")
        self.assertEqual(prtg_status.worst(["Down (Partial)"]), "down")
        self.assertEqual(prtg_status.worst([]), "unknown")
        self.assertEqual(prtg_status.worst(["Something new"]), "unknown")


class CanvasStatusTest(TestCase):

    @classmethod
    def setUpTestData(cls):
        cls.o = create_base_objects()
        cls.canvas = Canvas.objects.create(name='Status')
        for i, obj in enumerate((cls.o['device1'], cls.o['grafana'], cls.o['device2'], cls.o['vm1'])):
            CanvasNode.objects.create(canvas=cls.canvas, object=obj, x=i * 300, y=0)
        device2 = cls.o['device2']
        device2.custom_field_data = {"prtg_device_id": 200}
        device2.save()

    def setUp(self):
        super().setUp()
        self.add_permissions('dcim.view_device', 'virtualization.view_virtualmachine', 'ipam.view_service')
        patcher = mock.patch.object(prtg_status, "load_prtg", return_value=PRTG)
        self.load = patcher.start()
        self.addCleanup(patcher.stop)

    def test_status_per_node(self):
        result = prtg_status.canvas_status(self.canvas, self.user)
        d1, d2, vm = (f"dcim.device:{self.o['device1'].pk}", f"dcim.device:{self.o['device2'].pk}",
                      f"virtualization.virtualmachine:{self.o['vm1'].pk}")
        # name match, case-insensitive and domain stripped; worst sensor wins
        self.assertEqual(result[d1], {"status": "warning", "url": "https://prtg.example.com/device.htm?id=100"})
        # prtg_device_id custom field wins over the name
        self.assertEqual(result[d2]["status"], "down")
        self.assertEqual(result[vm]["status"], "paused")
        # a service gets the status of the host it runs on (grafana runs on Device 2)
        self.assertEqual(result[f"ipam.service:{self.o['grafana'].pk}"]["status"], "down")

    def test_uses_the_cached_tables(self):
        prtg_status.canvas_status(self.canvas, self.user)
        prtg_status.canvas_status(self.canvas, self.user)
        self.assertEqual([c.kwargs.get("refresh", False) for c in self.load.call_args_list], [False, False])

    def test_prtg_error(self):
        self.load.side_effect = RuntimeError("PRTG is not configured (prtg_url / prtg_api_token).")
        self.assertEqual(prtg_status.canvas_status(self.canvas, self.user),
                         {"error": "PRTG is not configured (prtg_url / prtg_api_token)."})

    def test_canvas_without_hosts(self):
        self.assertEqual(prtg_status.canvas_status(Canvas.objects.create(name='Empty'), self.user), {})
        self.load.assert_not_called()


class CanvasStatusAPITest(APITestCase):

    @classmethod
    def setUpTestData(cls):
        cls.o = create_base_objects()
        cls.canvas = Canvas.objects.create(name='Status')
        CanvasNode.objects.create(canvas=cls.canvas, object=cls.o['device1'], x=0, y=0)

    def url(self):
        return reverse('plugins-api:netbox_service_canvas-api:canvas-status', kwargs={'pk': self.canvas.pk})

    def test_not_installed(self):
        self.add_permissions('netbox_service_canvas.view_canvas')
        with mock.patch("django.apps.apps.is_installed", return_value=False):
            self.assertHttpStatus(self.client.get(self.url(), **self.header), status.HTTP_404_NOT_FOUND)

    def test_installed(self):
        self.add_permissions('netbox_service_canvas.view_canvas', 'dcim.view_device')
        with mock.patch("django.apps.apps.is_installed", return_value=True), \
                mock.patch.object(prtg_status, "load_prtg", return_value=PRTG):
            response = self.client.get(self.url(), **self.header)
        self.assertHttpStatus(response, status.HTTP_200_OK)
        self.assertEqual(response.data[f"dcim.device:{self.o['device1'].pk}"]["status"], "warning")
