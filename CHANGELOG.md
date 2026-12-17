# Changelog

All notable changes to this project are documented here. The format follows
[Keep a Changelog](https://keepachangelog.com/en/1.1.0/), versions follow [SemVer](https://semver.org/).

## [Unreleased]

## [0.23.1] - 2026-12-17

### Added
- `COMPATIBILITY.md`: supported NetBox versions per release
- Audit workflow: every push to `main` runs the newest [netbox-plugin-audit](https://github.com/sieteunoseis/netbox-plugin-audit) release and updates the "Plugin audit: main" issue (open while it reports errors)

### Changed
- `author_email` in the plugin config; Documentation URL and a `dev` extra (ruff, build, twine) in `pyproject.toml`
- CHANGELOG headings use `-` between version and date (Keep a Changelog format)

## [0.23.0] - 2026-12-16

### Added
- Plugin setting `node_colors`: a color per node type (application, service, shape, device, …) for its border, icon
  and background, in the editor and the preview image. A plain color also tints the background lightly;
  `{"color": …, "background": …}` sets the background exactly. Status bars, own icon colors, brand logos and the
  impact analysis keep precedence.
- Custom icons ([#9](https://github.com/sieteunoseis/netbox-canvas/issues/9)): upload your own pictures (PNG, SVG,
  WebP or JPEG, at most 512 KB) under *Canvas → Custom Icons* and use them on shapes, applications and canvas links as
  `custom-<slug>`, e.g. product logos the bundled icon sets lack. New model (migration 0021), card grid, REST API
  `/custom-icons/`, GraphQL and search. The editor's icon picker has a *Custom* tab with an upload link; shape and
  application cards show the pictures. SVG uploads with scripts, event handlers or external references are refused,
  and an icon cannot be deleted or renamed while something uses it. Preview image, share link and draw.io/Excalidraw
  exports show the generic icon instead.
- Canvas links can be drawn as a large icon like shapes and applications: each canvas has an icon, color and style
  (card / large icon) for where other canvases link to it (migration 0021, database defaults for the shared
  database). Set them in the canvas form, bulk edit, CSV import, REST API, YAML (`canvas.link`) or from the link box's
  panel in the editor; the preview image draws them too.

## [0.22.0] - 2026-12-16

### Added
- Cable lines can be selected ([#5](https://github.com/sieteunoseis/netbox-canvas/issues/5)): click one to open its
  panel with the links it stands for (each linked to its NetBox cable), and to bend it, attach either end to one of
  the six points of its box, give it a color or another line shape on this canvas. Stored in the canvas's line styles
  under the cable id (`cable:<device>-<device>`), drawn in the preview image and exported to YAML as `cables:` (keyed by
  the two devices). YAML files without `cables:` keep the cable lines' look already drawn.
- Applications can be drawn as a large icon like shapes ([#7](https://github.com/sieteunoseis/netbox-canvas/issues/7)):
  new *style* (Card / Large icon, migration 0020 with a database default for the shared database) in the NetBox form,
  bulk edit and import, the REST API, GraphQL filter, list table, the editor's new-application dialog and node panel,
  the application cards and the preview image.

### Changed
- Drawing a connection is easier ([#5](https://github.com/sieteunoseis/netbox-canvas/issues/5)): every box has a dot
  at each of the six attachment points (larger, and shown on all boxes while a line is drawn). A line drawn from one
  dot to another keeps those points as its ends; dropping it anywhere on the target box connects too, attached to the
  nearest point. Dots snap within 30 px.
- The line color, shape and attachment-point controls are shared by the connection and cable panels.

### Fixed
- Brand logos (`si-…`) on the shape and application cards: a small script (`brands.js`, < 1 kB) swaps the generic icon
  for the Simple Icons logo, sharing the editor's icon chunk, which only loads on pages with a brand icon. Without an
  own color the card's accent takes the brand color.

## [0.21.0] - 2026-12-09

### Changed
- Application icons are no longer limited to a fixed list; the icon filter takes any value.

### Added
- Shapes list as cards (default; *Table* toggle keeps NetBox's table with bulk edit and export): each card previews
  the shape the way it is drawn on a canvas (a box, or a large icon with its label) in its color, with its style,
  description, URL, Docker binding and the number of canvases it is on. Brand logos (`si-…`) show a generic icon
  here; they are drawn only in the editor.
- Applications list as cards too: status, version, services, URL and canvases, with a preview in the application's
  icon and color.
- Applications take any icon like shapes: every Material Design icon or a Simple Icons brand logo (e.g. `si-cisco`),
  picked in the editor from the application icons, brands or a typed `mdi-…` name. New optional icon *color*
  (migration 0019, with a database default for the shared database), shown on the canvas and in the preview image.

## [0.20.1] - 2026-12-09

### Changed
- Renamed to *Canvas* in the UI: sidebar menu, plugin name, REST API root and the "NetBox Canvas" footer of
  PDF/YAML exports and the share image.
- Sidebar menu: two groups instead of three, *Drawing* (Canvases, Applications, Shapes) and *Connections*, so no
  heading repeats the item below it.

## [0.20.0] - 2026-12-09

### Added
- Setting `exclude_statuses` (default empty): device and VM statuses that *Add missing* and the canvas assistant never
  suggest, e.g. `["decommissioning", "offline"]` to keep retired VMs of a cluster off the canvas. Boxes already on a
  canvas are not affected.

## [0.19.1] - 2026-12-09

### Changed
- *Add missing* opens a dialog instead of adding everything at once (or asking with a browser prompt above 40
  objects): the related objects are listed by type with their count and names, and only the ticked types are added.
  Virtual machines and devices are ticked by default; services, IP addresses, applications and connection ends are
  opt-in.

### Added
- *Add missing* offers the VMs and hosts of clusters on the canvas, including VMs without a fixed host.

## [0.19.0] - 2026-12-09

### Added
- Virtualization clusters as a node type (sidebar, replace, YAML `cluster`, preview image, canvas assistant), ported
  from upstream netbox-service-canvas 0.9.0 (#20). Hosts (`Device.cluster`) and VMs (`VirtualMachine.cluster`) on
  the canvas are linked to their cluster by derived "in cluster" lines. A host that a VM of the cluster is pinned to
  counts as a cluster host too, also without `Device.cluster`.
- Impact analysis follows VM → host → cluster: a failed cluster takes its VMs down; a VM without a fixed host is
  **degraded** while at least one host of its cluster is left and fails once all are down.
- Collapsible groups: a group can be drawn as a compact box showing how many objects it hides and their worst
  impact, so clusters with hundreds of VMs stay readable (`CanvasGroup.collapsed`).

### Changed
- Migration 0018: `CanvasGroup.collapsed` (with a database default, so older releases on a shared database keep
  working) and clusters added to the node types (limit_choices_to only).

## [0.18.0] - 2026-12-06

### Added
- Watermark: a canvas setting (e.g. `CONFIDENTIAL`, up to 40 characters) repeated diagonally across the drawing in
  the editor, the PNG, SVG and PDF exports and the share image link; kept in YAML export/import. Not in draw.io or
  Excalidraw exports.
- Nodes tab on canvases: the objects on the canvas with their host, site, tenant, role, platform, status and IPs, and
  the connections between them with both ends' IPs, protocol and port (the target service's ports when the connection
  has none). Both tables export as CSV.
- Graylog tab on canvases (needs netbox-graylog): recent messages of all hosts on the canvas in one query (15 min,
  1 h or 24 h; up to 200), with the matching host per message and a link to the search in Graylog. *Show logs* in the
  node and connection panels narrows it to that object or the two ends of a connection. Settings
  `graylog_max_hosts` (50) and `graylog_port_fields` (empty).
- PRTG status overlay (needs netbox-prtg): a toolbar toggle, off by default, shows the worst sensor status of each
  box's host as a coloured dot linking to the PRTG device. Hosts are matched by the `prtg_device_id` custom field,
  then by name or address. It reads netbox-prtg's cached tables, refreshes every 5 minutes and is never exported.
  REST: `GET canvases/<id>/status/`.
- AI agent skill `skills/netbox-canvas` (skills.sh): how to draw a canvas as YAML from NetBox objects and import it
  with a dry run first, with a format reference and examples.

## [0.17.0] - 2026-12-04

### Added
- Automatic revisions (plugin setting `auto_revisions`, off by default): a revision is saved just before a box is
  added, removed or replaced or a connection is added or deleted, on every canvas it affects, whether the change
  comes from the editor, the API, NetBox forms, a YAML import or the deletion of the NetBox object. Moving boxes or
  editing text does not count. One per author and canvas within `auto_revision_window` minutes (default 30), noted
  "Automatic, before: …".
- Full window button under the zoom controls of the canvas page preview.
- Share box: copy the image link as plain link, Markdown, HTML or wiki markup; general instructions instead of
  Confluence/Jira only.

### Fixed
- Share image and list tiles: large-icon shapes are drawn as a big icon with a caption (were plain cards), and 50
  shape icons that fell back to a generic outline are drawn as themselves.
- Shape icons missing from NetBox's icon font (blank in the shape dialog): Pager now uses `mdi-message-badge-outline`,
  VMware removed.
- Full window uses arrow icons, no longer alike the fit view icon.
- A rebuilt editor bundle is picked up without restarting NetBox (the cache-busting stamp no longer caches the file
  time).

## [0.16.0] - 2026-12-04

### Added
- Search box on the canvas list (tiles view); the search also matches comments and the site name.
- Full window mode in the editor toolbar: the editor covers the whole browser window; Esc or the button leaves it.
- The node panel of an application lists its services by name; click one to jump to it on the canvas.
- Docker binding for shapes (optional, needs netbox-docker-plugin): a shape names a Compose service, optionally a
  Docker host and a Compose project, and shows the containers carrying those `com.docker.compose.*` labels live:
  "Running 26/26" status (green, orange when some are down, red when none run), the container list in the node
  panel, and a "runs on" line to the host's Device/VM (the VM linked in netbox-docker-plugin, else by name). Scaling
  or recreating containers needs no canvas change. Migration 0015 adds the three fields with a database default, so
  an older plugin version on a shared database keeps creating shapes.
- NetBox Services that run as a container show it too, with no setup: a container on the service's host publishing
  (or, failing that, listening on) one of its ports. Its state replaces the parent's status on the box, with a
  Docker count next to the ports and the container in the node panel. Several containers on the same port are told
  apart by the service name (e.g. "Windmill server" picks windmill_server over Portainer on 8000).
- Step badges (like a screenshot counter): turn on the step tool in the editor toolbar (next to snap to grid),
  then every click drops the next red numbered circle (1, 2, 3, …) where you click; click a box and the badge is
  attached to it and follows it. Esc or the button ends the tool. Double-click or the badge toolbar renumbers a badge
  (the others shift), deleting one closes the gap. Stored on the canvas (`step_markers`, migration 0016 with a
  database default, so an older plugin version on a shared database keeps creating canvases); undo, Excalidraw
  export included, YAML export not yet.
- Out-of-date warning on the canvas list tiles: a red badge with the number of boxes whose object was deleted, has
  an out-of-service status (offline, failed, decommissioning, decommissioned, deprovisioning, deprecated, e.g. after
  a sync marked a VM offline) or, for Docker-bound shapes, has no running container. Hover lists them; the badge
  opens the editor focused on the first one. Statuses only of objects you may view.

### Changed
- Derived lines (runs on, part of, member of, cables) no longer react to the mouse. They come from NetBox data and
  could look selectable although nothing could be done with them.

## [0.15.1] - 2026-12-04

### Added
- Spotlight also for a selected connection: its line(s) and its two ends stay lit, everything else dims.

## [0.15.0] - 2026-12-04

### Added
- Spotlight in view-only mode and in the canvas preview: selecting a node or a group keeps it, its direct neighbours
  and the lines between them lit and dims everything else. Click the empty canvas to clear it. Off while the impact
  analysis is shown, which has its own highlighting.
- Shape style "Large icon": a big icon with a small label under it instead of a card (shape form, node panel, bulk
  edit, API field `style`). Migration 0014.

## [0.14.0] - 2026-12-04

### Added
- Shapes: a new object for boxes that are not in NetBox (internet, cloud, PCs, camera, SaaS vendor). Name, icon, color,
  URL and description; reusable across canvases and usable as a connection source or target (impact analysis
  included). New *Shapes* tab in the sidebar and a *Shape* button under *Create new*; edit in the node panel.
- Icon picker for shapes with generic icons and searchable brand logos: about 3,500 from Simple Icons (CC0, loaded as a
  separate chunk only when needed) plus brand icons of NetBox's icon font that Simple Icons no longer carries
  (Microsoft, AWS, Azure, Slack, Salesforce, …). Any `mdi-…` name can be typed in.
- Shapes list, detail, import, bulk edit, REST API (`/api/plugins/service-canvas/shapes/`), GraphQL and global
  search. Migration 0013.

## [0.13.0] - 2026-12-04

Merges [NetBox Service Canvas](https://github.com/Jasper-Claus/netbox-service-canvas) 0.8.0 by Jasper Claus.

### Added
- Canvas assistant: pick a site, cluster or tag and build the canvas from NetBox (hosts, VMs, services and
  applications in columns, one group per site).
- Service templates (about 60 common services) in the *New service* dialog.
- Smart connections: the port comes from the target, *Proxy* is suggested for reverse proxies and tunnels, and
  duplicate connections are pointed out.
- Proxy assistant: put several applications behind one proxy at once.
- Several failures at once in the impact analysis.
- Analysis panel: failure report as Markdown or CSV (with affected web addresses), single-point-of-failure ranking,
  and a data check with one-click fixes.
- German editor UI, following the NetBox language setting.

## [0.12.1] - 2026-12-04

### Fixed
- "Edit all fields" on a canvas-link box opened `…/canvases/<id>/editor/edit/` (page not found); it now opens the
  linked canvas's edit form.

## [0.12.0] - 2026-12-03

### Added
- Six attachment points per box: two on the top and bottom edge (a quarter and three quarters of the width), one on
  the left and right edge. Lines without a chosen point use the nearest one. On a selected line, click a dot on either
  box to attach that end there, regardless of the line's direction; click it again to go back to the nearest point.
  The line panel offers the same six points. Older "top"/"bottom" values (middle of the edge) still work.
- The editor's script and stylesheet URLs carry a version/file-time query, so browsers load a new bundle after an
  upgrade instead of a cached one.
- Lines to a linked canvas (portal lines) can be selected and edited like connection lines: bend points, sides,
  shape and color (stored in the canvas line styles under the connection id; also used by the SVG/share image).
- The panel of a canvas link box lists the connections drawn to it; an object's panel also lists its connections to
  objects on linked canvases.

### Fixed
- Lines to a linked canvas (portal lines) now start and end on the facing sides of the two boxes, like connection
  lines. They used to always leave the right side and enter the left side, crossing through the boxes.
- Bend-point handles of a selected line sit above all other lines and boxes, so a crossing line or its label no
  longer takes the click.

## [0.11.1] - 2026-12-03

### Fixed
- Release of 0.11.0 failed: `__version__` was double-quoted, which the CI/release version check does not read. 0.11.0 was never published; 0.11.1 contains the same changes.

## [0.11.0] - 2026-12-02

### Added
- **DNS records** (with [netbox-vitalqip](https://github.com/sieteunoseis/netbox-vitalqip) 0.3.0 or later, which syncs them from VitalQIP): a "DNS records" sidebar tab places a record (e.g. a CNAME) as its own box. It is linked to the IP addresses (VIPs) it resolves to, and impact analysis marks it unreachable only once all of them are down (GSLB: one VIP per site). **Add missing** adds the IPs of a record and the records of an IP. Shown in exports, the share image and YAML (`dnsrecord:`, `@TYPE` when a name has several records). Without netbox-vitalqip the type is not offered; record boxes already on a canvas show as "not available".
- **Endpoints** (with [netbox-endpoints](https://github.com/sieteunoseis/netbox-endpoints)): an "Endpoints" sidebar tab places badges, phones or PCs as boxes, and they can be the source or target of a connection. A wired endpoint gets a "runs on" line to the switch it is plugged into and fails with it in impact analysis. **Add missing** adds the switch of an endpoint and the wired endpoints of a switch. YAML kind `endpoint:` (name, or MAC address for unnamed ones). Without netbox-endpoints the type is not offered and new connections to endpoints are refused. Migration 0012 (state only).

## [0.10.0] - 2026-12-02

### Added
- **Revisions.** **Save revision** (editor toolbar, or the new Revisions panel on the canvas page) stores the canvas as its next numbered revision, with your name, the date and an optional note. The panel lists all revisions, with **Download** (YAML), **Restore** (puts that layout back, like a YAML import) and **Delete**. REST API `canvas-revisions/` (POST `{"canvas": id, "note": "..."}`, plus `export/` and `restore/` actions) and GraphQL. Permissions: `add_canvasrevision` plus `change` on the canvas.
- **Footer (title block)** below the drawing: title, site, site address, and number, date and author of the latest revision. Turn it on per canvas with **Footer** in the editor toolbar or **Show footer** in the canvas form (also bulk edit, CSV import, REST API, YAML). Shown in the editor, the preview, PNG/SVG/PDF exports, tiles, the share image and the dashboard widget. Empty fields are left out.
- **Export to draw.io** (diagrams.net; File menu): a `.drawio` file with the boxes (linked to their NetBox objects), groups, notes and connection lines with their bends, arrows, colours and labels.
- Migration 0010: `Canvas.show_footer` (with a database default, so older plugin versions on a shared database can still create canvases) and the `CanvasRevision` model.

### Changed
- Editor toolbar: PNG, SVG, PDF, Excalidraw, YAML export, Import and the footer toggle moved into one **File** menu, so the toolbar fits on one row again.

### Removed
- German translation of the editor and the German docs (`docs/README.de.md`, `docs/install-netbox-docker.md`). The editor is English only. `dev/` is now in English and targets NetBox 4.7.6 (netbox-docker 5.1.2).

### Fixed
- Exports and the server-drawn picture now include line bend points that lie outside the boxes, so those lines are no longer cut off.

## [0.9.0] - 2026-12-02

### Added
- **Dashboard widget** "Canvas": pick a canvas and the NetBox home page shows its live picture (follows light/dark, animated lines and message path play); click opens the editor. Respects view permission.

## [0.8.0] - 2026-12-02

### Added
- **Undo / redo** in the editor: toolbar buttons and Ctrl+Z / Ctrl+Shift+Z (Ctrl+Y). Covers moves, resizes, removed boxes, groups, notes and line styles (up to 100 steps); a removed box comes back on the next save.
- Animated lines: per-connection "Animate line" switch in the line panel. Dashes move from source to target; two-way lines pulse; disabled connections stay still; honours reduced-motion. Stored in the canvas line styles (no migration), kept in YAML export/import (`line: {animate: true}`) and animated in the tile picture and share image.
- **Message path**: number lines 1, 2, … ("Step in the message path" in the line panel) and a dot travels them in order, looping; lines with the same number run together. Play/pause button on the canvas; also plays in the tile picture and share image. Labels show the step number.
- Line ends: choose the side a line starts and ends at ("Starts at" / "Ends at"), stored per connection on the canvas and in YAML (`from`, `to`, `step`).

### Changed
- Lines attach to the side of each box that faces the other box (or the nearest bend point) instead of always right → left, in the editor, the Excalidraw export and the server picture. Several lines between the same two boxes are drawn side by side with their labels spread out. Connect dots show only on hover or selection.
- Connection lines (and lines to linked canvases) are drawn in front of the boxes, so arrowheads are never hidden behind a node.

## [0.7.0] - 2026-12-01

### Added
- **Canvas tiles**: the canvas list shows tiles (picture of the canvas, name, description, site, node count, last update,
  *Open editor* / *Details*), with a *Table* toggle for NetBox's regular table (bulk edit, export). The pictures come
  from `canvases/<id>/thumbnail.svg` (same drawing as the share image, behind login, view permission) and follow
  the NetBox light/dark theme (`?theme=dark`).
- **Share image link**: the canvas page has a *Share image* panel that creates a public link to an SVG of the canvas
  (`/plugins/service-canvas/share/<token>.svg`, no login) to embed in wiki or Jira pages; it is drawn from the saved
  layout on every request, so it is always current. Only the SHA-256 of the token is stored (migration `0009`), the
  link is shown once in the panel with a *Copy* button; *Regenerate* replaces it, *Revoke* switches it off. Needs
  change permission on the canvas. `?width=900` sets the displayed size; links to other canvases are drawn with
  their connections ("↗ far object · protocol").
  The image is drawn in the editor's light style (status edge, icons, type tags, details, line labels), with a
  placeholder image for revoked links.
- **Redundancy groups** for connections: connections from the same source with the same group (e.g. a gateway's
  primary and backup MGCP call agents) are alternatives, so impact analysis marks the source only when all of them are
  broken; proxies to the same target with one group keep it reachable while one works. Disabled alternatives count as
  unavailable. Field in the connection panel (with suggestions), forms, bulk edit/import, API and YAML export.
  Migration `0008` adds the column.
- **Canvas links in impact analysis**: connections through a link to another canvas count, with the far object
  behind the link node. Analysing a link node means "what if everything on that canvas that connects here fails";
  a link node is marked when something on the far side is affected.
- **Device and VM icons**: device nodes show an icon for their role (router, switch, firewall, load balancer, voice
  gateway, access point, wireless controller, hypervisor, …; UC application roles such as "UCCE Router" stay servers)
  and the manufacturer in their subtitle; VMs show their platform (Windows, Ubuntu, Red Hat, Linux, …). New plugin
  setting `role_icons` ({role slug: "mdi-…"}) sets the icon for any role. NetBox's icon set has no vendor logos.
- More application icons: router, switch, firewall, load balancer, access point, voice/VoIP, phone, server, cloud
  service, Windows, Linux, Kubernetes, Microsoft Teams, AWS, Azure.

### Changed
- PNG and SVG exports always use the light theme (like the PDF); in dark mode they came out with mismatched colours.

### Fixed
- Nodes that were never resized grew with long text in the editor (every node counted as resized, because the
  measured size was taken for a stored one), so the editor, exports and the share image disagreed. Nodes are 220 px
  again unless resized, and a resize is saved.

## [0.6.0] - 2026-12-01

First release of **NetBox Canvas** (`netbox-canvas` on PyPI), a fork of
[NetBox Service Canvas](https://github.com/Jasper-Claus/netbox-service-canvas) 0.5.1 by Jasper Claus. The Python
module (`netbox_service_canvas`), the URLs and the database tables are unchanged, so an existing installation can
switch packages and run `migrate`.

### Added
- **Canvas preview** on the canvas detail page: the drawing is shown read-only (zoom with the buttons, pan by
  dragging; the mouse wheel keeps scrolling the page) with an *Open editor* button, so a canvas can be looked at
  without opening the editor.
- **Preview clicks**: on the canvas detail page, clicking an object shows a card with *View in NetBox* and *Show in
  editor* (opens the editor focused on it), or *Open canvas* / *Canvas details* for a link to another canvas;
  double-click opens the object (or the linked canvas) directly. Long names and descriptions wrap (up to three lines) inside the card.
- **YAML export and import**: *YAML* in the toolbar downloads the canvas as text (groups, nodes, notes, its
  connections with hops and line routing), objects named instead of numbered (`vm: ucce15pg1a`,
  `service: grafana@nas`, "name@qualifier" where a name is not unique), positions absolute. *Import* replaces the
  canvas layout with an edited file and creates or updates its connections (others are kept); *Check* runs it as a dry
  run first and shows what would change. Import into a new empty canvas to copy one. API:
  `GET canvases/<id>/export/`, `POST canvases/<id>/import/` (`yaml`, `dry_run`).
- **Canvas links**: place another canvas on a canvas (sidebar tab *Canvases*); double-click it to open that canvas.
  Connections from objects here to objects that are only on the linked canvas are drawn to the link node, dashed and
  labelled "↗ far object · protocol port", so e.g. Side A → Side B traffic shows on both sides without duplicating
  objects. Migration `0007` only widens the allowed node types.
- **Replace an object** (node panel → *Replace…*), e.g. after a server or VM upgrade: the node keeps its position,
  group and size and points at the new object. *Everywhere* (default) does this on every canvas you may change and
  moves the old object's connections and hops to the new one, so the lines and their routing stay; otherwise only the
  current canvas changes. API: `POST canvases/<id>/replace-object/` with `old`, `new` and `everywhere`.
- **Lining nodes up**: *alignment guides* snap a dragged node to the edges and centres of the other nodes and show a
  guide line (toggle in the toolbar, next to *Snap to grid*), and with two or more nodes selected the toolbar offers
  *align* left/centre/right/top/middle/bottom and, from three, *space evenly* across or down.
- **Resizable nodes**: in edit mode, drag the corners of a selected object to make it wider or taller (for long names
  or to line boxes up); the size is saved with the layout. *Reset size* in the node's toolbar goes back to the default.
- Connection protocols **SIP** and **MGCP** (the editor suggests them for ports 5060/5061 and 2427/2727). The protocol
  list is extensible with NetBox's `FIELD_CHOICES` (`netbox_service_canvas.ServiceConnection.protocol+`), and the
  editor now takes the list from the server, so added protocols appear there too.
- Plugin setting `top_level_menu` (default `True`): `False` lists the canvas, application and connection items under
  NetBox's shared *Plugins* menu instead of an own sidebar menu.

### Changed
- Package renamed to `netbox-canvas`; repository `sieteunoseis/netbox-canvas`.
- Supports NetBox 4.7 only (`min_version` 4.7.6). Migration `0006` records NetBox 4.7's `related_name='+'` on the
  inherited owner fields (state only, no database change).

### Added
- **Line shapes** ([#14](https://github.com/Jasper-Claus/netbox-service-canvas/issues/14)): connection lines can be
  drawn curved (as before), straight or as steps with right angles. The default comes from the new plugin setting
  `edge_line_style` (`curved`, `straight` or `step`; default `curved`); a single line can choose its own shape in the
  connection panel next to the colour. The shape is stored with the line's bend points and colour in
  `Canvas.edge_styles` (`"line": "step"`), so no migration is needed. Bend points work with every shape.
- **IP addresses and circuits** as canvas nodes, connection endpoints and (circuits) hops. The sidebar gets *VIPs* (IP
  addresses with the VIP role) and *Circuits* tabs. An IP address "runs on" the device/VM it is configured on and is
  linked to the most specific prefix on the canvas, so a VIP fails with its load balancer and a Proxy connection from
  it makes its backends unreachable. "Show on canvas" appears on the pages of every object type a canvas can hold.
  Migration `0005` only widens the allowed object types of nodes, connection endpoints and hops.
- **Networks on the canvas** ([#14](https://github.com/Jasper-Claus/netbox-service-canvas/issues/14)): prefixes and VLANs can be placed like other objects. "Member of" lines to them are
  derived from NetBox: devices/VMs with an IP address in the prefix (most specific prefix on the canvas only, VRF-aware
  like NetBox), devices/VMs with an interface in the VLAN (untagged or tagged), and a prefix's VLAN. They are shown
  with the "runs on" lines, take part in the impact analysis (members whose networks all failed become unreachable, a
  prefix fails with its VLAN) and **Add missing** suggests the members of a network. Networks cannot be connection
  endpoints. Migration `0004` only widens the allowed object types of canvas nodes.
- **Excalidraw export**: the toolbar's *Excalidraw* button downloads the canvas as a `.excalidraw` scene to open at
  excalidraw.com (or any Excalidraw whiteboard): objects become boxes with name, type, IP and status colour, groups
  dashed frames, notes sticky boxes, and connections arrows bound to the boxes, with their label, bend points and
  colour. Each object links back to its NetBox page. It is a copy; changes on the whiteboard do not go back to NetBox.

### Fixed
- PNG, SVG and PDF exports lost the lines coloured by CSS (runs on, part of, cables) and drew line labels as black
  boxes. The computed stroke/fill of every SVG shape is now copied inline for the export, and `html-to-image` is
  pinned to 1.11.11 (later versions drop React Flow edges, see React Flow's "download image" example).

## [0.5.1] - 2026-11-28

### Fixed
- The plugin reported version 0.4.0 in NetBox (*Admin → Plugins*) although 0.5.0 was installed. CI now checks that
  `__init__.py` and `pyproject.toml` agree.
- Installation docs for netbox-docker: `Dockerfile-Plugins` must copy `configuration.py` and `plugins.py` before
  `collectstatic`. Without them the editor's files are not collected and the editor stays at "Loading canvas…".
  README, German README, install guide and FAQ are corrected.
- Docs: hops in the impact analysis mark the source as affected (orange), not unreachable; SECURITY.md lists which
  versions get fixes more clearly; wiki pages no longer say "NetBox 4.5 only"; the issue form no longer links to the
  disabled Discussions.

## [0.5.0] - 2026-11-27

### Added
- **NetBox 4.6 and 4.7 support** ([#10](https://github.com/Jasper-Claus/netbox-service-canvas/issues/10),
  [#11](https://github.com/Jasper-Claus/netbox-service-canvas/issues/11)). The plugin now runs on NetBox 4.5, 4.6
  and 4.7.
- Services with several protocols (NetBox 4.7 `port_mappings`, e.g. `tcp/53` and `udp/53`) show all their ports on
  the canvas, in the node panel and in the sidebar.

### Changed
- `max_version` is `4.7.99`. CI runs the Django tests against NetBox v4.5.7 and the newest 4.5, 4.6 and 4.7 release.
- The graph API returns `ports_label` and `multi_protocol` for services.
- Quick edit in the node panel only renames a service with several protocols; its ports are edited in NetBox.
- Dependabot no longer opens pull requests for major versions of frontend packages (security updates still arrive).
- README: complete feature list, German README with *What this is not*.

### Fixed
- On NetBox 4.7 every canvas containing a service failed to load (`get_protocol_display` no longer exists on
  services).

## [0.4.0] - 2026-11-27

Shaped by the feedback on the 0.3.0 announcement: the plugin stays a documentation tool (impact assessment, design,
security review) and does not become a monitoring tool. New features use data that is already in NetBox where
possible, and the test suite is fully green again.

### Added
- **Bendable connection lines**: select a line in edit mode and drag the small dots to add bend points. Double-click a
  point to remove it, *Reset shape* straightens the line again. The shape is saved per canvas.
- **Line colours**: pick a colour for a connection on this canvas in the connection panel (default: status colour).
- **Proxy connections** (new field *Kind* on service connections): *Proxy* means the target is reached through the
  source, for example a reverse proxy in front of an app. The impact analysis marks everything behind a failed proxy
  in yellow as *unreachable*, including proxy chains and the applications of those services.
- **Hops count in the impact analysis**: if a hop of a connection fails, the connection breaks.
- **Physical layer**: cables documented in NetBox are shown between devices on the canvas (interface names as label,
  several links between the same devices merged, paths through patch panels count as one link). Toggle it in the
  toolbar. *Add missing* also adds cabled devices such as switches. In the impact analysis, a device whose cables all
  lead to failed devices becomes unreachable, together with everything running on it. The panel of a device lists its
  cables (own interface → other device and port).
- **Search on the canvas**: a small search field in the toolbar finds objects by name, host, IP or port and jumps
  to them.
- **Application icons**: choose one of 24 icons (database, web, DNS, backup, media, …) for an application. It is shown
  on the canvas, in the sidebar and in the node panel.

### Changed
- Migration `0003` adds `Application.icon`, `ServiceConnection.kind` (default *uses*, so existing connections behave
  as before) and `Canvas.edge_styles`.
- `PUT …/canvases/<id>/layout/` accepts and returns `edge_styles`; the graph API returns `kind` and `hop_keys` for
  each connection and `cables` for the physical layer.
- The Django tests are now required in CI (no longer `continue-on-error`).
- README: new section *What this is not* (no monitoring, no discovery).

### Fixed
- Creating several hops in one bulk API request without an explicit order failed with a duplicate order error.
- `POST …/connections/<id>/reorder-hops/` required the *add* permission on connections; it now needs *view* on the
  connection and *change* on its hops, as documented.
- The 6 failing Django tests (hop bulk create, GraphQL, reorder, layout permission) pass.

### Project
- `SECURITY.md` with a private reporting channel, Dependabot for frontend dependencies, GitHub Actions and Python
  packaging.
- `dev/test_scenario.py`: a ready-made test lab (reverse proxy chain, hops, switch with cables, app icons).

## [0.3.0] - 2026-11-25

### Added
- **English user interface.** The editor follows the NetBox language setting: German when NetBox is set to German,
  English otherwise. New languages only need one dictionary file (`frontend/src/i18n.<lang>.ts`).
- **Install from PyPI**: `pip install netbox-service-canvas`. Releases are published automatically from GitHub
  (Trusted Publishing, no stored token).
- **VMs run on their device**: a VM pinned to a device (NetBox field *Device*) gets a "runs on" edge to it. The
  impact analysis now cascades from a hypervisor to its VMs, their services and applications. *Add missing* adds the
  VMs of a device and the device of a VM.

### Changed
- **Documentation**: installation guide rewritten (`collectstatic` in `Dockerfile-Plugins`, warning before NetBox
  upgrades, setup for netbox-docker without plugins, plain install, update, uninstall, troubleshooting). README
  restructured; API details, editor guide and impact analysis moved to the wiki.
- The wheel no longer contains the test suite.
- CI also runs the Django tests against NetBox v4.5.7 and the newest 4.5 release (non-blocking for now, see
  CONTRIBUTING.md).

## [0.2.0] - 2026-11-25

### Added
- **Applications** (e.g. Grafana, Paperless): status, version, URL and member services. Full NetBox UI, REST API,
  GraphQL, search, CSV import; *Applications* panel on service, device and VM pages; usable as connection endpoints
  and canvas nodes.
- **Dependency table**: *Connections* tab for applications; `application_id` filter on service connections.
- **Sticky notes** on the canvas (`CanvasNote`), saved with the layout.
- **Node panel** in the editor: details, connections, quick edit for services and applications, link to the NetBox
  form with return to the editor, remove from canvas.
- **Impact analysis**: highlights what fails with a node and what depends on it.
- **PDF export (DIN A4)** with header, date and legend, always in the light theme.
- *Remove* button above selected nodes; *Device* / *VM* buttons that open the NetBox form in a new tab; the sidebar
  reloads when you return.
- *New service* dialog can create a new application or add the service to an existing one.
- GitHub repository setup: CI, issue/PR templates, English README (German version in `docs/README.de.md`).

### Changed
- Redesigned *New service* / *New application* dialogs, object picker and sidebar.

### Fixed
- Change log and journal tabs failed with `TemplateDoesNotExist`.
- PNG/SVG/PDF export was zoomed out to a tiny diagram.

## [0.1.0] - 2026-11-24

### Added
- Initial release: `ServiceConnection`, `ConnectionHop`, canvases with groups and nodes, interactive editor (drag &
  drop, edge drawing, auto layout, autosave, PNG/SVG export), REST API, GraphQL and NetBox UI integration.

[Unreleased]: https://github.com/sieteunoseis/netbox-canvas/compare/v0.12.0...HEAD
[0.12.0]: https://github.com/sieteunoseis/netbox-canvas/compare/v0.11.1...v0.12.0
[0.11.1]: https://github.com/sieteunoseis/netbox-canvas/compare/v0.11.0...v0.11.1
[0.11.0]: https://github.com/sieteunoseis/netbox-canvas/compare/v0.10.0...v0.11.0
[0.10.0]: https://github.com/sieteunoseis/netbox-canvas/compare/v0.9.0...v0.10.0
[0.9.0]: https://github.com/sieteunoseis/netbox-canvas/compare/v0.8.0...v0.9.0
[0.8.0]: https://github.com/sieteunoseis/netbox-canvas/compare/v0.7.0...v0.8.0
[0.7.0]: https://github.com/sieteunoseis/netbox-canvas/compare/v0.6.0...v0.7.0
[0.6.0]: https://github.com/sieteunoseis/netbox-canvas/releases/tag/v0.6.0
[0.5.1]: https://github.com/Jasper-Claus/netbox-service-canvas/compare/v0.5.0...v0.5.1
[0.5.0]: https://github.com/Jasper-Claus/netbox-service-canvas/compare/v0.4.0...v0.5.0
[0.4.0]: https://github.com/Jasper-Claus/netbox-service-canvas/compare/v0.3.0...v0.4.0
[0.3.0]: https://github.com/Jasper-Claus/netbox-service-canvas/compare/v0.2.0...v0.3.0
[0.2.0]: https://github.com/Jasper-Claus/netbox-service-canvas/compare/v0.1.0...v0.2.0
[0.1.0]: https://github.com/Jasper-Claus/netbox-service-canvas/releases/tag/v0.1.0
