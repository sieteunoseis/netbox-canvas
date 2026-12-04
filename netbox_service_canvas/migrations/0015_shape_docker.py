# Shape: optional binding to a Docker Compose service (netbox-docker-plugin), matched by name and labels.
# db_default: older plugin versions sharing the database insert shapes without these columns.

from django.db import migrations, models


class Migration(migrations.Migration):

    dependencies = [
        ('netbox_service_canvas', '0014_shape_style'),
    ]

    operations = [
        migrations.AddField(
            model_name='shape',
            name='docker_host',
            field=models.CharField(blank=True, default='', db_default='', max_length=100),
        ),
        migrations.AddField(
            model_name='shape',
            name='compose_project',
            field=models.CharField(blank=True, default='', db_default='', max_length=100),
        ),
        migrations.AddField(
            model_name='shape',
            name='compose_service',
            field=models.CharField(blank=True, default='', db_default='', max_length=100),
        ),
    ]
