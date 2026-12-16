"""
Uploaded custom icons for the editor and server-rendered pages: "custom-<slug>" → picture URL. The editor gets the whole
list once in its bootstrap config (custom icons are few and small), so boxes never ask for them one by one.
"""
from .models import CUSTOM_ICON_PREFIX, CustomIcon


def is_custom_icon(name):
    return bool(name) and name.startswith(CUSTOM_ICON_PREFIX)


def custom_icon_list():
    """[{slug, name, url}] of every custom icon, by name. Custom icons are not restricted per user: they are pictures,
    like the bundled icon sets, and anyone who sees a box may see its icon."""
    return [
        {'slug': icon.slug, 'name': icon.name, 'url': icon.image.url}
        for icon in CustomIcon.objects.only('slug', 'name', 'image').order_by('name')
        if icon.image
    ]


def custom_icon_urls():
    """{slug: url} of every custom icon."""
    return {icon['slug']: icon['url'] for icon in custom_icon_list()}
