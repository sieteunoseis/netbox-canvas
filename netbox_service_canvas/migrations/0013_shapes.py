# Shapes: generic canvas boxes (cloud, PC, SaaS vendor, ...) with a generic or brand icon; also connection endpoints.

import django.core.validators
import django.db.models.deletion
import netbox.models.deletion
import taggit.managers
import utilities.fields
import utilities.json
from django.db import migrations, models


class Migration(migrations.Migration):

    dependencies = [
        ('contenttypes', '0002_remove_content_type_name'),
        ('extras', '0134_owner'),
        ('netbox_service_canvas', '0012_endpoint_nodes'),
        ('users', '0016_default_ordering_indexes'),
    ]

    operations = [
        migrations.AlterField(
            model_name='canvasnode',
            name='object_type',
            field=models.ForeignKey(limit_choices_to=models.Q(models.Q(('app_label', 'ipam'), ('model', 'service')), models.Q(('app_label', 'dcim'), ('model', 'device')), models.Q(('app_label', 'virtualization'), ('model', 'virtualmachine')), models.Q(('app_label', 'netbox_service_canvas'), ('model', 'application')), models.Q(('app_label', 'ipam'), ('model', 'ipaddress')), models.Q(('app_label', 'circuits'), ('model', 'circuit')), models.Q(('app_label', 'netbox_service_canvas'), ('model', 'shape')), models.Q(('app_label', 'netbox_endpoints'), ('model', 'endpoint')), models.Q(('app_label', 'ipam'), ('model', 'prefix')), models.Q(('app_label', 'ipam'), ('model', 'vlan')), models.Q(('app_label', 'netbox_service_canvas'), ('model', 'canvas')), models.Q(('app_label', 'netbox_vitalqip'), ('model', 'dnsrecord')), _connector='OR'), on_delete=django.db.models.deletion.PROTECT, related_name='+', to='contenttypes.contenttype'),
        ),
        migrations.AlterField(
            model_name='serviceconnection',
            name='source_type',
            field=models.ForeignKey(limit_choices_to=models.Q(models.Q(('app_label', 'ipam'), ('model', 'service')), models.Q(('app_label', 'dcim'), ('model', 'device')), models.Q(('app_label', 'virtualization'), ('model', 'virtualmachine')), models.Q(('app_label', 'netbox_service_canvas'), ('model', 'application')), models.Q(('app_label', 'ipam'), ('model', 'ipaddress')), models.Q(('app_label', 'circuits'), ('model', 'circuit')), models.Q(('app_label', 'netbox_service_canvas'), ('model', 'shape')), models.Q(('app_label', 'netbox_endpoints'), ('model', 'endpoint')), _connector='OR'), on_delete=django.db.models.deletion.PROTECT, related_name='+', to='contenttypes.contenttype'),
        ),
        migrations.AlterField(
            model_name='serviceconnection',
            name='target_type',
            field=models.ForeignKey(limit_choices_to=models.Q(models.Q(('app_label', 'ipam'), ('model', 'service')), models.Q(('app_label', 'dcim'), ('model', 'device')), models.Q(('app_label', 'virtualization'), ('model', 'virtualmachine')), models.Q(('app_label', 'netbox_service_canvas'), ('model', 'application')), models.Q(('app_label', 'ipam'), ('model', 'ipaddress')), models.Q(('app_label', 'circuits'), ('model', 'circuit')), models.Q(('app_label', 'netbox_service_canvas'), ('model', 'shape')), models.Q(('app_label', 'netbox_endpoints'), ('model', 'endpoint')), _connector='OR'), on_delete=django.db.models.deletion.PROTECT, related_name='+', to='contenttypes.contenttype'),
        ),
        migrations.CreateModel(
            name='Shape',
            fields=[
                ('id', models.BigAutoField(auto_created=True, primary_key=True, serialize=False)),
                ('created', models.DateTimeField(auto_now_add=True, null=True)),
                ('last_updated', models.DateTimeField(auto_now=True, null=True)),
                ('custom_field_data', models.JSONField(blank=True, default=dict, encoder=utilities.json.CustomFieldJSONEncoder)),
                ('description', models.CharField(blank=True, max_length=200)),
                ('comments', models.TextField(blank=True)),
                ('name', models.CharField(max_length=100)),
                ('icon', models.CharField(blank=True, max_length=100, validators=[django.core.validators.RegexValidator(message='Use "mdi-<name>" (Material Design Icons) or "si-<slug>" (Simple Icons brand logo).', regex='^(mdi|si)-[a-z0-9-]+$')])),
                ('color', utilities.fields.ColorField(blank=True, max_length=6)),
                ('web_url', models.URLField(blank=True)),
                ('owner', models.ForeignKey(blank=True, null=True, on_delete=django.db.models.deletion.PROTECT, related_name='+', to='users.owner')),
                ('tags', taggit.managers.TaggableManager(through='extras.TaggedItem', to='extras.Tag')),
            ],
            options={
                'verbose_name': 'shape',
                'verbose_name_plural': 'shapes',
                'ordering': ('name', 'pk'),
            },
            bases=(netbox.models.deletion.DeleteMixin, models.Model),
        ),
    ]
