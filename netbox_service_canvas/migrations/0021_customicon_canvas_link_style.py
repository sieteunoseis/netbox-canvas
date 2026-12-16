# Custom icons uploaded by users ("custom-<slug>"), and how a canvas looks where another canvas links to it (icon,
# color, card or large icon). db_default on the canvas columns keeps older plugin versions on the shared database able
# to create canvases; the new table is unknown to them.

import django.core.validators
import django.db.models.deletion
import netbox.models.deletion
import taggit.managers
import utilities.fields
import utilities.json
from django.db import migrations, models

import netbox_service_canvas.models.icons

ICON_VALIDATOR = django.core.validators.RegexValidator(
    message=(
        'Use "mdi-<name>" (Material Design Icons), "si-<slug>" (Simple Icons brand logo) or "custom-<slug>" '
        '(uploaded custom icon).'
    ),
    regex='^(mdi|si|custom)-[a-z0-9-]+$',
)


class Migration(migrations.Migration):

    dependencies = [
        ('extras', '0134_owner'),
        ('netbox_service_canvas', '0020_application_style'),
        ('users', '0016_default_ordering_indexes'),
    ]

    operations = [
        migrations.CreateModel(
            name='CustomIcon',
            fields=[
                ('id', models.BigAutoField(auto_created=True, primary_key=True, serialize=False)),
                ('created', models.DateTimeField(auto_now_add=True, null=True)),
                ('last_updated', models.DateTimeField(auto_now=True, null=True)),
                ('custom_field_data', models.JSONField(
                    blank=True, default=dict, encoder=utilities.json.CustomFieldJSONEncoder)),
                ('description', models.CharField(blank=True, max_length=200)),
                ('comments', models.TextField(blank=True)),
                ('name', models.CharField(max_length=100, unique=True)),
                ('slug', models.SlugField(max_length=100, unique=True)),
                ('image', models.FileField(
                    upload_to='netbox-canvas-icons/',
                    validators=[netbox_service_canvas.models.icons.validate_icon_file])),
                ('owner', models.ForeignKey(
                    blank=True, null=True, on_delete=django.db.models.deletion.PROTECT, related_name='+',
                    to='users.owner')),
                ('tags', taggit.managers.TaggableManager(through='extras.TaggedItem', to='extras.Tag')),
            ],
            options={
                'verbose_name': 'custom icon',
                'verbose_name_plural': 'custom icons',
                'ordering': ('name', 'pk'),
            },
            bases=(netbox.models.deletion.DeleteMixin, models.Model),
        ),
        migrations.AddField(
            model_name='canvas',
            name='icon',
            field=models.CharField(blank=True, db_default='', default='', max_length=100, validators=[ICON_VALIDATOR]),
        ),
        migrations.AddField(
            model_name='canvas',
            name='color',
            field=utilities.fields.ColorField(blank=True, db_default='', default='', max_length=6),
        ),
        migrations.AddField(
            model_name='canvas',
            name='style',
            field=models.CharField(db_default='card', default='card', max_length=10),
        ),
        migrations.AlterField(
            model_name='shape',
            name='icon',
            field=models.CharField(blank=True, max_length=100, validators=[ICON_VALIDATOR]),
        ),
        migrations.AlterField(
            model_name='application',
            name='icon',
            field=models.CharField(blank=True, max_length=100, validators=[ICON_VALIDATOR]),
        ),
    ]
