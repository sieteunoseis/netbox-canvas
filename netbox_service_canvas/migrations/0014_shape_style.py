# Shape.style: "card" (default) or "icon" (large icon with a small label).

from django.db import migrations, models


class Migration(migrations.Migration):

    dependencies = [
        ('netbox_service_canvas', '0013_shapes'),
    ]

    operations = [
        migrations.AddField(
            model_name='shape',
            name='style',
            field=models.CharField(default='card', max_length=10),
        ),
    ]
