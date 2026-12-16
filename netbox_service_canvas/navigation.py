from django.conf import settings
from django.utils.translation import gettext_lazy as _

from netbox.plugins import PluginMenu, PluginMenuButton, PluginMenuItem


def _item(model, label, url_base, import_button=True):
    return PluginMenuItem(
        link=f'plugins:netbox_service_canvas:{url_base}_list',
        link_text=label,
        permissions=[f'netbox_service_canvas.view_{model}'],
        buttons=(
            PluginMenuButton(
                link=f'plugins:netbox_service_canvas:{url_base}_add',
                title=_('Add'),
                icon_class='mdi mdi-plus-thick',
                permissions=[f'netbox_service_canvas.add_{model}'],
            ),
        ) + ((
            PluginMenuButton(
                link=f'plugins:netbox_service_canvas:{url_base}_bulk_import',
                title=_('Import'),
                icon_class='mdi mdi-upload',
                permissions=[f'netbox_service_canvas.add_{model}'],
            ),
        ) if import_button else ()),
    )


_groups = (
    (_('Drawing'), (
        _item('canvas', _('Canvases'), 'canvas'),
        _item('application', _('Applications'), 'application'),
        _item('shape', _('Shapes'), 'shape'),
        _item('customicon', _('Custom Icons'), 'customicon', import_button=False),
    )),
    (_('Connections'), (
        _item('serviceconnection', _('Service Connections'), 'serviceconnection'),
        _item('connectionhop', _('Connection Hops'), 'connectionhop'),
    )),
)

# top_level_menu=False lists the items under NetBox's shared "Plugins" menu instead of an own sidebar menu
if settings.PLUGINS_CONFIG.get('netbox_service_canvas', {}).get('top_level_menu', True):
    menu = PluginMenu(label=_('Canvas'), groups=_groups, icon_class='mdi mdi-graph-outline')
else:
    menu_items = tuple(item for _label, items in _groups for item in items)
