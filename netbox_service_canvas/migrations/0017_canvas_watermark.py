# Canvas.watermark: text repeated diagonally across the drawing and its exports.
# db_default: older plugin versions sharing the database create canvases without this column.

from django.db import migrations, models


class Migration(migrations.Migration):

    dependencies = [
        ('netbox_service_canvas', '0016_canvas_step_markers'),
    ]

    operations = [
        migrations.AddField(
            model_name='canvas',
            name='watermark',
            field=models.CharField(blank=True, db_default='', default='', max_length=40),
        ),
    ]
