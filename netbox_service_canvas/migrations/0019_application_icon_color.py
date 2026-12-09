# Applications take any icon like shapes (Material Design Icons or Simple Icons brand logos) and an optional icon color.
# db_default on color keeps older plugin versions on the shared database able to create applications.

import django.core.validators
import utilities.fields
from django.db import migrations, models


class Migration(migrations.Migration):

    dependencies = [
        ('netbox_service_canvas', '0018_cluster_nodes_collapsed_groups'),
    ]

    operations = [
        migrations.AddField(
            model_name='application',
            name='color',
            field=utilities.fields.ColorField(blank=True, db_default='', default='', max_length=6),
        ),
        migrations.AlterField(
            model_name='application',
            name='icon',
            field=models.CharField(blank=True, max_length=100, validators=[django.core.validators.RegexValidator(message='Use "mdi-<name>" (Material Design Icons) or "si-<slug>" (Simple Icons brand logo).', regex='^(mdi|si)-[a-z0-9-]+$')]),
        ),
    ]
