"""Nodes tab of a canvas: placed objects with their hosts and IPs, and the connections between them, with CSV export."""

import csv
import io

from django.urls import reverse
from utilities.testing import TestCase

from dcim.models import Interface
from ipam.models import IPAddress

from ..models import Canvas, CanvasNode
from .utils import create_base_objects, create_connection


class CanvasNodesTabTest(TestCase):

    @classmethod
    def setUpTestData(cls):
        cls.o = create_base_objects()
        d1 = cls.o['device1']
        ip = IPAddress.objects.create(
            address='10.0.0.1/24', assigned_object=Interface.objects.create(device=d1, name='eth0', type='1000base-t'),
        )
        d1.primary_ip4 = ip
        d1.save()
        cls.canvas = Canvas.objects.create(name='Spok As Built')
        for i, obj in enumerate((d1, cls.o['grafana'], cls.o['device2'])):
            CanvasNode.objects.create(canvas=cls.canvas, object=obj, x=i * 300, y=0)
        cls.conn = create_connection(d1, cls.o['grafana'], port=1521, protocol='tcp')
        cls.no_port = create_connection(cls.o['device2'], cls.o['grafana'])
        cls.empty = Canvas.objects.create(name='Empty')

    def url(self, canvas=None, **params):
        url = reverse('plugins:netbox_service_canvas:canvas_nodes', kwargs={'pk': (canvas or self.canvas).pk})
        return url + ('?' + '&'.join(f'{k}={v}' for k, v in params.items()) if params else '')

    def grant(self):
        self.add_permissions('netbox_service_canvas.view_canvas', 'dcim.view_device', 'ipam.view_service',
                             'ipam.view_ipaddress', 'netbox_service_canvas.view_serviceconnection')

    def test_tab_lists_nodes_and_flows(self):
        self.grant()
        response = self.client.get(self.url())
        self.assertHttpStatus(response, 200)
        content = response.content.decode()
        for text in ('Device 1', '10.0.0.1', 'grafana', '1521'):
            self.assertIn(text, content)

    def test_flows_csv(self):
        self.grant()
        response = self.client.get(self.url(export='flows'))
        self.assertHttpStatus(response, 200)
        self.assertEqual(response['Content-Type'], 'text/csv')
        self.assertIn('spok-as-built-flows.csv', response['Content-Disposition'])
        rows = list(csv.reader(io.StringIO(response.content.decode())))
        self.assertEqual(rows[0], ['Source', 'Source IPs', 'Target', 'Target IPs', 'Protocol', 'Port', 'Direction',
                                   'Status', 'Description'])
        first = dict(zip(rows[0], rows[1]))
        self.assertEqual((first['Source'], first['Source IPs'], first['Target'], first['Port']),
                         ('Device 1', '10.0.0.1', 'grafana', '1521'))
        self.assertEqual(first['Target IPs'], '')  # Device 2 has no primary IP
        # without a port on the connection, the target service's ports are given
        second = dict(zip(rows[0], rows[2]))
        self.assertEqual(second['Port'], 'TCP 3000')

    def test_nodes_csv(self):
        self.grant()
        response = self.client.get(self.url(export='nodes'))
        rows = list(csv.reader(io.StringIO(response.content.decode())))
        self.assertEqual(rows[0], ['Type', 'Name', 'Host', 'Site', 'Tenant', 'Role', 'Platform', 'Status',
                                   'IPv4', 'IPv6'])
        by_name = {r[1]: dict(zip(rows[0], r)) for r in rows[1:]}
        self.assertEqual(by_name['Device 1']['IPv4'], '10.0.0.1')
        self.assertEqual(by_name['grafana']['Host'], 'Device 2')

    def test_empty_canvas(self):
        self.grant()
        response = self.client.get(self.url(self.empty))
        self.assertHttpStatus(response, 200)
        self.assertIn('No objects on this canvas', response.content.decode())

    def test_needs_view_permission(self):
        self.assertHttpStatus(self.client.get(self.url()), 403)
        self.assertHttpStatus(self.client.get(self.url(export='flows')), 403)
