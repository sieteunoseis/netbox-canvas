# Applications can be drawn as a large icon like shapes. db_default keeps older plugin versions on the shared database
# able to create applications.

from django.db import migrations, models


class Migration(migrations.Migration):

    dependencies = [
        ('netbox_service_canvas', '0019_application_icon_color'),
    ]

    operations = [
        migrations.AddField(
            model_name='application',
            name='style',
            field=models.CharField(db_default='card', default='card', max_length=10),
        ),
    ]
