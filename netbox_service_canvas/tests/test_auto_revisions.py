"""Automatic revisions (plugin setting `auto_revisions`): a restore point just before a structural change."""

from django.conf import settings
from django.test import override_settings
from django.urls import reverse
from rest_framework import status
from utilities.testing import APITestCase

from ..models import Canvas, CanvasNode, CanvasRevision
from .utils import create_base_objects, create_connection

NAMESPACE = 'plugins-api:netbox_service_canvas'


def plugin_settings(**values):
    config = {**settings.PLUGINS_CONFIG}
    config['netbox_service_canvas'] = {**config.get('netbox_service_canvas', {}), **values}
    return override_settings(PLUGINS_CONFIG=config)


class AutoRevisionTest(APITestCase):

    @classmethod
    def setUpTestData(cls):
        cls.o = create_base_objects()
        cls.canvas = Canvas.objects.create(name='Homelab')
        cls.node = CanvasNode.objects.create(canvas=cls.canvas, object=cls.o['device1'], x=0, y=0)
        CanvasNode.objects.create(canvas=cls.canvas, object=cls.o['speedtest'], x=300, y=0)
        CanvasNode.objects.create(canvas=cls.canvas, object=cls.o['grafana'], x=600, y=0)

    def setUp(self):
        super().setUp()
        self.add_permissions(
            'netbox_service_canvas.view_canvas', 'netbox_service_canvas.change_canvas',
            'netbox_service_canvas.add_canvasnode', 'netbox_service_canvas.change_canvasnode',
            'netbox_service_canvas.delete_canvasnode', 'netbox_service_canvas.view_canvasnode',
            'netbox_service_canvas.view_serviceconnection', 'netbox_service_canvas.delete_serviceconnection',
            'dcim.view_device', 'ipam.view_service',
        )

    def layout(self, payload):
        url = reverse(f'{NAMESPACE}-api:canvas-layout', kwargs={'pk': self.canvas.pk})
        response = self.client.put(url, payload, format='json', **self.header)
        self.assertHttpStatus(response, status.HTTP_200_OK)

    def add_vm(self):
        self.layout({'nodes': [{'object_type': 'virtualization.virtualmachine', 'object_id': self.o['vm1'].pk,
                                'x': 900, 'y': 0}]})

    def revisions(self):
        return list(CanvasRevision.objects.filter(canvas=self.canvas).order_by('number'))

    def test_off_by_default(self):
        self.add_vm()
        self.assertEqual(self.revisions(), [])

    @plugin_settings(auto_revisions=True)
    def test_before_adding_once_per_window(self):
        self.layout({'nodes': [{'id': self.node.pk, 'x': 100, 'y': 100}]})  # a move is not structural
        self.assertEqual(self.revisions(), [])
        self.add_vm()
        [revision] = self.revisions()
        self.assertTrue(revision.note.startswith('Automatic, before: adding virtual machine VM 1'), revision.note)
        self.assertEqual(revision.author, self.user.username)
        self.assertEqual(len(revision.content['nodes']), 3)  # the state before the change
        self.layout({'deleted_nodes': [self.node.pk]})  # same author, within the window: no second one
        self.assertEqual(len(self.revisions()), 1)

    @plugin_settings(auto_revisions=True, auto_revision_window=0)
    def test_removing_and_deleting_connection(self):
        connection = create_connection(self.o['speedtest'], self.o['grafana'])
        [first] = self.revisions()  # created through the ORM, without a request: system author
        self.assertEqual(first.author, 'NetBox')
        self.assertIn('adding connection', first.note)
        self.layout({'deleted_nodes': [self.node.pk]})
        self.assertIn('removing device Device 1', self.revisions()[-1].note)
        url = reverse(f'{NAMESPACE}-api:serviceconnection-detail', kwargs={'pk': connection.pk})
        self.assertHttpStatus(self.client.delete(url, **self.header), status.HTTP_204_NO_CONTENT)
        last = self.revisions()[-1]
        self.assertIn('deleting connection', last.note)
        self.assertEqual(len(last.content['connections']), 1)  # still there in the restore point
        self.assertEqual(len(self.revisions()), 3)

    @plugin_settings(auto_revisions=True)
    def test_deleting_a_netbox_object_or_the_canvas(self):
        self.o['grafana'].delete()  # its box is removed by the cleanup: restore point first
        self.assertIn('removing application service grafana', self.revisions()[-1].note)
        self.canvas.delete()  # its boxes go with it: no revision, no error
        self.assertFalse(Canvas.objects.filter(pk=self.canvas.pk).exists())
