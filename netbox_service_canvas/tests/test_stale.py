"""Out-of-date canvases: deleted objects, out-of-service statuses and the warning badge on the list tiles."""

from django.contrib.contenttypes.models import ContentType
from django.urls import reverse
from utilities.testing import TestCase

from dcim.models import Device
from virtualization.models import VirtualMachine

from ..models import Canvas, CanvasNode
from ..stale import canvas_issues
from .utils import create_base_objects


class StaleCanvasTest(TestCase):

    @classmethod
    def setUpTestData(cls):
        cls.o = create_base_objects()
        cls.fresh = Canvas.objects.create(name='Fresh')
        CanvasNode.objects.create(canvas=cls.fresh, object=cls.o['device1'], x=0, y=0)
        cls.stale = Canvas.objects.create(name='Stale')
        CanvasNode.objects.create(canvas=cls.stale, object=cls.o['device2'], x=0, y=0)
        CanvasNode.objects.create(canvas=cls.stale, object=cls.o['vm1'], x=300, y=0)
        # a box whose object is gone (bypassing the delete cleanup)
        CanvasNode.objects.create(
            canvas=cls.stale, object_type=ContentType.objects.get_for_model(Device), object_id=999999, x=600, y=0
        )
        Device.objects.filter(pk=cls.o['device2'].pk).update(status='offline')
        VirtualMachine.objects.filter(pk=cls.o['vm1'].pk).update(status='decommissioning')

    def test_issues(self):
        self.add_permissions('dcim.view_device', 'virtualization.view_virtualmachine')
        issues = canvas_issues([self.fresh, self.stale], self.user)
        self.assertNotIn(self.fresh.pk, issues)
        found = {(i['key'], i['reason']) for i in issues[self.stale.pk]}
        self.assertEqual(found, {
            (f"dcim.device:{self.o['device2'].pk}", 'offline'),
            (f"virtualization.virtualmachine:{self.o['vm1'].pk}", 'decommissioning'),
            ('dcim.device:999999', 'deleted'),
        })

    def test_status_needs_view_permission(self):
        issues = canvas_issues([self.stale], self.user)
        self.assertEqual([i['reason'] for i in issues[self.stale.pk]], ['deleted'])

    def test_badge_on_tiles(self):
        self.add_permissions('netbox_service_canvas.view_canvas', 'dcim.view_device',
                             'virtualization.view_virtualmachine')
        response = self.client.get(reverse('plugins:netbox_service_canvas:canvas_list'))
        self.assertHttpStatus(response, 200)
        self.assertContains(response, 'text-bg-danger', count=1)
        self.assertContains(response, 'Device 2: offline')
