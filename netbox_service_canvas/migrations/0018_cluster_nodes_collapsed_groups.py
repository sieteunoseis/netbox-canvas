# Virtualization clusters can be placed on a canvas (limit_choices_to only), and groups can be collapsed into a compact
# box. db_default keeps older plugin versions on the shared database able to create groups. Ported from upstream 0.9.0.

import django.db.models.deletion
from django.db import migrations, models


class Migration(migrations.Migration):

    dependencies = [
        ('contenttypes', '0002_remove_content_type_name'),
        ('netbox_service_canvas', '0017_canvas_watermark'),
    ]

    operations = [
        migrations.AddField(
            model_name='canvasgroup',
            name='collapsed',
            field=models.BooleanField(db_default=False, default=False),
        ),
        migrations.AlterField(
            model_name='canvasnode',
            name='object_type',
            field=models.ForeignKey(limit_choices_to=models.Q(models.Q(('app_label', 'ipam'), ('model', 'service')), models.Q(('app_label', 'dcim'), ('model', 'device')), models.Q(('app_label', 'virtualization'), ('model', 'virtualmachine')), models.Q(('app_label', 'netbox_service_canvas'), ('model', 'application')), models.Q(('app_label', 'ipam'), ('model', 'ipaddress')), models.Q(('app_label', 'circuits'), ('model', 'circuit')), models.Q(('app_label', 'netbox_service_canvas'), ('model', 'shape')), models.Q(('app_label', 'netbox_endpoints'), ('model', 'endpoint')), models.Q(('app_label', 'ipam'), ('model', 'prefix')), models.Q(('app_label', 'ipam'), ('model', 'vlan')), models.Q(('app_label', 'virtualization'), ('model', 'cluster')), models.Q(('app_label', 'netbox_service_canvas'), ('model', 'canvas')), models.Q(('app_label', 'netbox_vitalqip'), ('model', 'dnsrecord')), _connector='OR'), on_delete=django.db.models.deletion.PROTECT, related_name='+', to='contenttypes.contenttype'),
        ),
    ]
