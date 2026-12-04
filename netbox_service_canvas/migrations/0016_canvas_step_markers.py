# Canvas.step_markers: numbered step badges placed on the canvas (layout data).
# db_default: older plugin versions sharing the database create canvases without this column.

from django.db import migrations, models


class Migration(migrations.Migration):

    dependencies = [
        ('netbox_service_canvas', '0015_shape_docker'),
    ]

    operations = [
        migrations.AddField(
            model_name='canvas',
            name='step_markers',
            field=models.JSONField(blank=True, db_default=[], default=list),
        ),
    ]
