"""Resolving the objects on a canvas to hosts (devices/VMs) with their IPs: Nodes tab, Graylog tab, PRTG status."""

from django.contrib.contenttypes.models import ContentType
from utilities.testing import TestCase

from dcim.models import Device, Interface, Site
from ipam.models import IPAddress, Prefix
from users.models import ObjectPermission

from ..hosts import canvas_flows, canvas_hosts, canvas_nodes
from ..models import Canvas, CanvasNode, CanvasNote
from .utils import create_base_objects, create_connection


class CanvasHostsTest(TestCase):

    @classmethod
    def setUpTestData(cls):
        cls.o = create_base_objects()
        d1 = cls.o['device1']
        iface = Interface.objects.create(device=d1, name='eth0', type='1000base-t')
        cls.ip = IPAddress.objects.create(address='10.0.0.1/24', assigned_object=iface)
        d1.primary_ip4 = cls.ip
        d1.save()
        cls.canvas = Canvas.objects.create(name='Hosts')
        for i, obj in enumerate((d1, cls.o['traefik'], cls.o['device2'], cls.o['vm1'])):
            CanvasNode.objects.create(canvas=cls.canvas, object=obj, x=i * 300, y=0)
        cls.inside = create_connection(cls.o['device1'], cls.o['grafana'], port=3000)
        cls.inside_on_canvas = create_connection(cls.o['traefik'], cls.o['device2'], port=8443)
        cls.outside = create_connection(cls.o['traefik'], cls.o['prometheus'], port=9090)  # prometheus not placed

    def view_devices_at(self, site):
        perm = ObjectPermission(name='devices-elsewhere', actions=['view'], constraints={'site_id': site.pk})
        perm.save()
        perm.users.add(self.user)
        perm.object_types.add(ContentType.objects.get_for_model(Device))

    def grant(self):
        self.add_permissions('dcim.view_device', 'virtualization.view_virtualmachine', 'ipam.view_service',
                             'ipam.view_ipaddress', 'netbox_service_canvas.view_serviceconnection')

    def test_host_placed_with_its_service_is_listed_once(self):
        self.grant()
        hosts = canvas_hosts(self.canvas, self.user)
        self.assertEqual([h.name for h in hosts], ['Device 1', 'Device 2', 'VM 1'])
        self.assertEqual(hosts[0].ips, ['10.0.0.1'])
        rows = canvas_nodes(self.canvas, self.user)
        self.assertEqual(len(rows), 4)
        d1_rows = [r for r in rows if r.host and r.host.name == 'Device 1']
        self.assertEqual({r.key for r in d1_rows}, {
            f"dcim.device:{self.o['device1'].pk}", f"ipam.service:{self.o['traefik'].pk}",
        })

    def test_canvas_without_hosts(self):
        self.grant()
        canvas = Canvas.objects.create(name='Notes only')
        CanvasNote.objects.create(canvas=canvas, text='hello', x=0, y=0, width=200, height=100)
        prefix = Prefix.objects.create(prefix='10.9.0.0/16')
        CanvasNode.objects.create(canvas=canvas, object=prefix, x=0, y=0)
        self.add_permissions('ipam.view_prefix')
        self.assertEqual(canvas_hosts(canvas, self.user), [])
        rows = canvas_nodes(canvas, self.user)
        self.assertEqual([(r.key, r.host) for r in rows], [(f'ipam.prefix:{prefix.pk}', None)])

    def test_objects_the_user_may_not_view_are_left_out(self):
        site = Site.objects.create(name='Elsewhere', slug='elsewhere')
        self.add_permissions('virtualization.view_virtualmachine', 'ipam.view_service', 'ipam.view_ipaddress')
        self.view_devices_at(site)
        hosts = canvas_hosts(self.canvas, self.user)
        self.assertEqual([h.name for h in hosts], ['VM 1'])
        # the service stays as a row, but its device (hidden) is not given as its host
        rows = {r.key: r for r in canvas_nodes(self.canvas, self.user)}
        self.assertIsNone(rows[f"ipam.service:{self.o['traefik'].pk}"].host)
        self.assertNotIn(f"dcim.device:{self.o['device1'].pk}", rows)

    def test_ip_node_resolves_to_its_device(self):
        self.grant()
        canvas = Canvas.objects.create(name='IP')
        CanvasNode.objects.create(canvas=canvas, object=self.ip, x=0, y=0)
        rows = canvas_nodes(canvas, self.user)
        self.assertEqual(rows[0].host.name, 'Device 1')

    def test_flows_have_both_ends_on_the_canvas(self):
        self.grant()
        flows = list(canvas_flows(self.canvas, self.user))
        self.assertEqual(flows, [self.inside_on_canvas])

    def test_flows_through_a_hidden_device_node_are_left_out(self):
        site = Site.objects.create(name='Elsewhere', slug='elsewhere')
        self.add_permissions('virtualization.view_virtualmachine', 'ipam.view_service',
                             'netbox_service_canvas.view_serviceconnection')
        self.view_devices_at(site)
        self.assertEqual(list(canvas_flows(self.canvas, self.user)), [])

    def test_deleted_object_is_skipped(self):
        self.grant()
        canvas = Canvas.objects.create(name='Gone')
        CanvasNode.objects.create(
            canvas=canvas, object_type=ContentType.objects.get_for_model(Device), object_id=999999, x=0, y=0,
        )
        self.assertEqual(canvas_nodes(canvas, self.user), [])
