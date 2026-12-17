from netbox.plugins import PluginConfig

__version__ = '0.23.1'


class ServiceCanvasConfig(PluginConfig):
    name = "netbox_service_canvas"
    verbose_name = "Canvas"
    description = (
        "Interactive canvas for services, their hosts and the connections between them"
    )
    version = __version__
    author = "sieteunoseis (fork of netbox-service-canvas by Jasper Claus)"
    author_email = "jeremy.worden@gmail.com"
    base_url = "service-canvas"
    graphql_schema = "graphql.schema.schema"
    min_version = "4.7.6"
    max_version = "4.7.99"
    default_settings = {
        # Grid size (px) used for snapping and for rounding stored coordinates.
        "grid_size": 10,
        # Default shape of connection lines: "curved", "straight" or "step". Single lines can override it in the editor.
        "edge_line_style": "curved",
        # True: own sidebar menu "Canvas". False: items listed under NetBox's shared "Plugins" menu.
        "top_level_menu": True,
        # Device node icons by role slug, e.g. {"core-switch": "mdi-switch"}; other roles are guessed
        "role_icons": {},
        # True: save a revision automatically just before a structural change of a canvas (a box added, removed or
        # replaced, a connection added or deleted; also through the API, NetBox forms, imports, object deletion).
        # Moving boxes or editing text does not count.
        "auto_revisions": False,
        # Minutes during which further changes by the same author need no new automatic revision (0: every change)
        "auto_revision_window": 30,
        # Graylog tab (needs netbox-graylog): at most this many hosts in one query
        "graylog_max_hosts": 50,
        # Graylog message fields holding a port, e.g. ["dst_port", "port"]: a connection's logs are then narrowed to
        # its port. Empty: only to the two hosts.
        "graylog_port_fields": [],
        # Device/VM statuses never suggested by "Add missing" and the canvas assistant, e.g. ["decommissioning",
        # "offline"]. Boxes already on a canvas are not affected.
        "exclude_statuses": [],
        # Color per node type for border, icon and background (a light tint of the color unless set), e.g.
        # {"application": "#9c27b0", "service": {"color": "#1971c2", "background": "#e7f1fb"}}. See node_colors.py.
        "node_colors": {},
    }

    def ready(self):
        super().ready()
        # Connect GFK cleanup handlers (see signals.py for details)
        from . import signals  # noqa: F401
        from . import widgets  # noqa: F401  (registers the dashboard widget)
        from .graph import register_optional_types

        register_optional_types()


config = ServiceCanvasConfig
