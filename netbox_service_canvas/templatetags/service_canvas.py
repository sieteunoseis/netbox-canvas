from django import template
from django.utils.html import format_html

register = template.Library()


@register.simple_tag(takes_context=True)
def canvas_querystring(context, **kwargs):
    """
    The current query string with some parameters set or (with None) removed, e.g. for paging links.

    Own tag because NetBox 4.5/4.6 ship a `querystring` that needs the request as first argument, while NetBox 4.7
    uses Django's built-in one without it.
    """
    request = context.get('request')
    querydict = request.GET.copy() if request is not None else {}
    for key, value in kwargs.items():
        if value is not None:
            querydict[key] = str(value)
        elif key in querydict:
            querydict.pop(key)
    query = querydict.urlencode(safe='/') if querydict else ''
    return f'?{query}' if query else '?'


@register.simple_tag(takes_context=True)
def canvas_stale_issues(context, rows):
    """{canvas pk: [issue, ...]} for the canvases of a table page (see stale.canvas_issues)."""
    from ..stale import canvas_issues

    request = context.get('request')
    return canvas_issues([getattr(row, 'record', row) for row in rows], request.user)


@register.filter
def stale_for(issues, pk):
    return issues.get(pk) if issues else None


@register.simple_tag
def placed_counts(rows):
    """{pk: number of canvases the object is placed on} for the shapes or applications of a table page (one query)."""
    from django.contrib.contenttypes.models import ContentType
    from django.db.models import Count

    from ..models import CanvasNode

    records = [getattr(row, 'record', row) for row in rows]
    if not records:
        return {}
    ct = ContentType.objects.get_for_model(type(records[0]))
    return dict(
        CanvasNode.objects.filter(object_type=ct, object_id__in=[r.pk for r in records])
        .values('object_id')
        .annotate(n=Count('canvas', distinct=True))
        .values_list('object_id', 'n')
    )


@register.filter
def card_icon(obj):
    """MDI icon class of a shape or application for server-rendered cards; brand logos (si-…) live only in the editor
    bundle and show a generic icon here."""
    default = {'application': 'mdi-apps', 'canvas': 'mdi-open-in-app'}.get(obj._meta.model_name, 'mdi-shape-outline')
    if getattr(obj, 'compose_service', '') and not obj.icon:
        return 'mdi-docker'
    if not obj.icon or obj.icon.startswith(('si-', 'custom-')):
        return default
    return obj.icon


@register.simple_tag(takes_context=True)
def card_icon_html(context, obj):
    """
    The icon of a shape, application or canvas on a card page: an uploaded picture (custom-…), a brand logo placeholder
    that brands.js swaps for the logo (si-…), or a Material Design icon.
    """
    icon = getattr(obj, 'icon', '') or ''
    if icon.startswith('custom-'):
        urls = context.render_context.get('nsc_custom_icon_urls')
        if urls is None:
            from ..custom_icons import custom_icon_urls

            urls = context.render_context['nsc_custom_icon_urls'] = custom_icon_urls()
        url = urls.get(icon[len('custom-'):])
        if url:
            return format_html('<img class="nsc-custom-icon" src="{}" alt="{}">', url, obj)
    if icon.startswith('si-'):
        color = getattr(obj, 'color', '') or ''
        if color:
            return format_html(
                '<i class="mdi {}" data-nsc-brand="{}" data-nsc-color="{}"></i>', card_icon(obj), icon[3:], color
            )
        return format_html('<i class="mdi {}" data-nsc-brand="{}"></i>', card_icon(obj), icon[3:])
    return format_html('<i class="mdi {}"></i>', card_icon(obj))
