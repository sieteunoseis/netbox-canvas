"""Graylog tab of a canvas: one query for all hosts on the canvas, narrowed to a node or a connection."""

from unittest import mock

from django.test import override_settings
from django.urls import reverse
from utilities.testing import TestCase

from dcim.models import Interface
from ipam.models import IPAddress

from .. import graylog
from ..hosts import Host
from ..models import Canvas, CanvasNode
from .utils import create_base_objects, create_connection

CONFIG = {"search_field": "source", "use_fqdn": True, "fallback_to_ip": True}


class FakeClient:
    def __init__(self, result=None):
        self.config = CONFIG
        self.calls = []
        self.result = result if result is not None else {"messages": [
            {"message": {"timestamp": "2026-12-06T10:00:00.000Z", "source": "device-1.example.com",
                         "message": "link up", "gl2_remote_ip": "10.0.0.1"}},
        ]}

    def search_logs(self, query, time_range=None, limit=None, fields=None):
        self.calls.append({"query": query, "time_range": time_range, "limit": limit})
        return self.result


def host(name, ips=()):
    return Host(key=f"dcim.device:{name}", obj=None, name=name, ips=list(ips))


class GraylogQueryTest(TestCase):

    def test_host_term(self):
        self.assertEqual(graylog.host_term(host("sw01", ["10.0.0.1"]), CONFIG),
                         '(source:sw01* OR gl2_remote_ip:"10.0.0.1" OR source:"10.0.0.1")')
        self.assertEqual(graylog.host_term(host("sw01.example.com"), {**CONFIG, "use_fqdn": False}), "source:sw01*")
        self.assertEqual(graylog.host_term(host("Device 1"), CONFIG), r"source:Device\ 1*")

    def test_host_term_quotes_ip_addresses(self):
        # IPv6 colons would break the whole OR'd query (Graylog answers 400); IPv4 is preferred when present
        self.assertEqual(graylog.host_term(host("v6", ["2001:db8::1"]), CONFIG),
                         '(source:v6* OR gl2_remote_ip:"2001:db8::1" OR source:"2001:db8::1")')
        self.assertEqual(graylog.host_term(host("dual", ["2001:db8::1", "10.0.0.9"]), CONFIG),
                         '(source:dual* OR gl2_remote_ip:"10.0.0.9" OR source:"10.0.0.9")')

    def test_query_joins_hosts_with_or(self):
        query = graylog.build_query([host("a"), host("b")], CONFIG)
        self.assertEqual(query, "(source:a*) OR (source:b*)")

    def test_port_clause_only_with_port_fields(self):
        hosts = [host("a")]
        self.assertEqual(graylog.build_query(hosts, CONFIG, port=1521, port_fields=["dst_port"]),
                         "((source:a*)) AND (dst_port:1521)")
        self.assertEqual(graylog.build_query(hosts, CONFIG, port=1521, port_fields=[]), "(source:a*)")
        self.assertEqual(graylog.build_query(hosts, CONFIG, port=1521, port_fields=["dst_port", "port"]),
                         "((source:a*)) AND (dst_port:1521 OR port:1521)")

    def test_message_matched_to_host(self):
        hosts = [host("device-1", ["10.0.0.1"]), host("device-2")]
        self.assertEqual(graylog.match_host({"source": "DEVICE-1.example.com"}, hosts), "device-1")
        self.assertEqual(graylog.match_host({"source": "x", "gl2_remote_ip": "10.0.0.1"}, hosts), "device-1")
        self.assertEqual(graylog.match_host({"source": "other"}, hosts), "")


@override_settings(PLUGINS_CONFIG={"netbox_service_canvas": {"graylog_max_hosts": 2,
                                                             "graylog_port_fields": ["dst_port"]}})
class GraylogTabTest(TestCase):

    @classmethod
    def setUpTestData(cls):
        cls.o = create_base_objects()
        d1 = cls.o['device1']
        ip = IPAddress.objects.create(
            address='10.0.0.1/24', assigned_object=Interface.objects.create(device=d1, name='eth0', type='1000base-t'),
        )
        d1.primary_ip4 = ip
        d1.save()
        cls.canvas = Canvas.objects.create(name='Logs')
        for i, obj in enumerate((d1, cls.o['device2'], cls.o['vm1'])):
            CanvasNode.objects.create(canvas=cls.canvas, object=obj, x=i * 300, y=0)
        cls.conn = create_connection(d1, cls.o['device2'], port=1521)
        cls.empty = Canvas.objects.create(name='Empty')

    def setUp(self):
        super().setUp()
        self.add_permissions('netbox_service_canvas.view_canvas', 'dcim.view_device',
                             'virtualization.view_virtualmachine', 'ipam.view_ipaddress',
                             'netbox_service_canvas.view_serviceconnection')
        self.client_mock = FakeClient()
        patcher = mock.patch.object(graylog, "get_client", return_value=self.client_mock)
        patcher.start()
        self.addCleanup(patcher.stop)

    def logs(self, canvas=None, **kwargs):
        return graylog.canvas_logs(canvas or self.canvas, self.user, **kwargs)

    def test_all_hosts_truncated_to_max(self):
        result = self.logs()
        self.assertTrue(result["truncated"])
        self.assertEqual(result["host_count"], 3)
        self.assertEqual(self.client_mock.calls[0]["query"].count("source:"), 3)  # 2 hosts, one with IP fallback
        self.assertEqual(self.client_mock.calls[0]["time_range"], 3600)
        self.assertEqual(self.client_mock.calls[0]["limit"], 200)
        self.assertEqual(result["messages"][0]["host"], "Device 1")

    def test_node_filter(self):
        self.logs(node=f"dcim.device:{self.o['device2'].pk}")
        self.assertEqual(self.client_mock.calls[0]["query"], r"(source:Device\ 2*)")

    def test_connection_filter_with_port(self):
        self.logs(connection=self.conn.pk, range_s=900)
        query = self.client_mock.calls[0]["query"]
        self.assertIn("Device\\ 1", query)
        self.assertIn("Device\\ 2", query)
        self.assertNotIn("VM\\ 1", query)
        self.assertTrue(query.endswith("AND (dst_port:1521)"))
        self.assertEqual(self.client_mock.calls[0]["time_range"], 900)

    def test_unknown_range_falls_back_to_an_hour(self):
        self.logs(range_s=999)
        self.assertEqual(self.client_mock.calls[0]["time_range"], 3600)

    def test_no_hosts(self):
        result = self.logs(self.empty)
        self.assertEqual(result["messages"], [])
        self.assertEqual(self.client_mock.calls, [])

    def test_graylog_error_is_shown(self):
        self.client_mock.result = {"error": "Connection timeout", "messages": []}
        with mock.patch("django.apps.apps.is_installed", return_value=True):
            response = self.client.get(reverse('plugins:netbox_service_canvas:canvas_graylog',
                                               kwargs={'pk': self.canvas.pk}))
        self.assertHttpStatus(response, 200)
        self.assertIn("Connection timeout", response.content.decode())

    def test_not_installed(self):
        with mock.patch.object(graylog, "get_client", return_value=None):
            self.assertEqual(self.logs()["error"], "The netbox-graylog plugin is not installed or not configured.")
        with mock.patch("django.apps.apps.is_installed", return_value=False):
            self.assertFalse(graylog.tab_visible(self.canvas))
        with mock.patch("django.apps.apps.is_installed", return_value=True):
            self.assertTrue(graylog.tab_visible(self.canvas))
