"""
Plugin setting `node_colors`: a color per node type, so applications, services, shapes and the rest are told apart at
a glance. Used by the editor (passed in its configuration) and by the preview image.

    "node_colors": {
        "application": "#9c27b0",                                   # border and icon; background a light tint of it
        "service": {"color": "#1971c2", "background": "#e7f1fb"},   # background set exactly
    }

Colors are hex ("#rrggbb" or "rrggbb"). Unknown types and invalid colors are skipped with a warning. The status bar of
a box keeps showing the object's status.
"""

import logging
import re

from netbox.plugins import get_plugin_config

logger = logging.getLogger(__name__)

# Node types the setting accepts (the "type" of a node descriptor, graph.NODE_TYPE plus optional plugin types)
NODE_COLOR_TYPES = (
    "device", "virtualmachine", "service", "application", "prefix", "vlan", "ipaddress", "circuit", "cluster",
    "canvas", "shape", "dnsrecord", "endpoint",
)
# Share of the type color in the background when only a color is given (the rest is the card color of the theme)
TINT = 0.15

_HEX = re.compile(r"#?([0-9a-fA-F]{6})")


def _hex(value):
    match = _HEX.fullmatch(str(value or "").strip())
    return match[1].lower() if match else None


def parse(raw):
    """{type: {"color": "rrggbb", "background": "rrggbb" or None}} from the raw setting value."""
    result = {}
    if not isinstance(raw, dict):
        if raw:
            logger.warning("netbox_service_canvas: node_colors must be a dict of node type to color")
        return result
    for kind, value in raw.items():
        if kind not in NODE_COLOR_TYPES:
            logger.warning("netbox_service_canvas: node_colors: unknown node type %r", kind)
            continue
        if isinstance(value, dict):
            color, background = _hex(value.get("color")), _hex(value.get("background"))
        else:
            color, background = _hex(value), None
        if not color and not background:
            logger.warning("netbox_service_canvas: node_colors[%r]: expected a hex color like #9c27b0", kind)
            continue
        result[kind] = {"color": color, "background": background}
    return result


def node_colors():
    """The plugin setting, validated."""
    return parse(get_plugin_config("netbox_service_canvas", "node_colors"))


def blend(color, base, share=TINT):
    """`share` of `color` over `base` (both "#rrggbb" or "rrggbb"), as "#rrggbb": the tinted background."""
    a, b = _hex(color), _hex(base)
    if not a or not b:
        return f"#{a or b or 'ffffff'}"
    mix = (
        round(int(a[i:i + 2], 16) * share + int(b[i:i + 2], 16) * (1 - share))
        for i in (0, 2, 4)
    )
    return "#" + "".join(f"{v:02x}" for v in mix)
