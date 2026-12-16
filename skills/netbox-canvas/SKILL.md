---
name: netbox-canvas
description: Draw a NetBox Canvas (netbox-canvas plugin) from a description of a system — "diagram our paging system", "put the UCCE servers and their connections on a canvas", "make an as-built drawing of X" — by writing the canvas as YAML that references real NetBox objects by name and importing it through the plugin's REST API with a dry run first. Use when the user wants a NetBox canvas created or redrawn, or a canvas YAML written or fixed. Needs read access to NetBox (a NetBox MCP server or the REST API) to look up object names.
---

# Building a NetBox Canvas from YAML

A canvas is a drawing in NetBox whose boxes are real NetBox objects (devices, VMs, services, prefixes, VLANs, IPs,
circuits, …) and whose lines are connections between them. You describe it as YAML and import it; the plugin resolves
every name against NetBox. You never invent objects: anything on the canvas must already exist in NetBox.

The format is in [reference/yaml-format.md](reference/yaml-format.md); two complete files are in
[examples/](examples/).

## Workflow

1. **Find the objects.** For every box the user wants, look the object up in NetBox (NetBox MCP
   `netbox_get_objects` / `netbox_search_objects`, or `GET /api/...`). Use the exact name NetBox has. Note the
   qualifier when a name is not unique: a device's site slug, a VM's cluster, a prefix's or IP's VRF, a VLAN's VID
   (see the reference). A service is always `name@host` (e.g. `grafana@nas01`). If you cannot find an object, ask the
   user — do not guess a name and do not suggest creating it as part of this task.
2. **Find the connections.** Ask or infer who talks to whom, over which protocol and port (e.g. "operator PCs → Smart
   Suite DB, TCP 1521"). Existing connections between the objects can be read from
   `GET /api/plugins/service-canvas/connections/?source_id=…`.
3. **Write the YAML.** Lay boxes out on a rough grid: about 300 px apart horizontally and 160 px vertically, related
   boxes close together, groups around boxes that belong together (a cluster, a site, a tier). The user can run
   **Auto layout** in the editor afterwards, so a tidy grid is enough.
4. **Get or create the canvas.** For a new drawing, create an empty canvas:
   `POST /api/plugins/service-canvas/canvases/` with `{"name": "...", "site": <id or null>}`. To change an existing
   canvas, first export it (`GET /api/plugins/service-canvas/canvases/<id>/export/`) and edit that file — the import
   **replaces the whole layout**, so boxes left out of your file are taken off the canvas.
5. **Dry run.** `POST /api/plugins/service-canvas/canvases/<id>/import/` with
   `{"yaml": "<the file>", "dry_run": true}`. A 400 answer names each problem by position, e.g.
   `{"nodes[3]": "device \"smsteprddb8c\" not found."}` — fix the name (look it up again) and repeat. A 200 answer is
   a summary of what would change:
   `{"nodes": {"added": 12, "changed": 0, "removed": 0}, "connections": {"added": 9, ...}, "dry_run": true}`.
6. **Confirm, then import.** Show the user the summary — especially `removed` counts and new connections, because
   connections are created as real objects in NetBox — and import with `"dry_run": false` only after they agree.
7. Give the user the canvas link: `/plugins/service-canvas/canvases/<id>/editor/`.

All API calls use `Authorization: Token <token>` (or `Bearer` for v2 tokens) and `Content-Type: application/json`.
The token's user needs, in `netbox_service_canvas`: `change_canvas`; add, change and delete on `canvasnode`,
`canvasgroup` and `canvasnote`; add and change on `serviceconnection`; and, when the file has hops, add and delete on
`connectionhop`. Without them the import answers 403.

## Rules

- Never import without a dry run first, and never import for real without the user's go-ahead.
- Never create, rename or delete NetBox objects (devices, VMs, services, …) to make a file import. Unresolved names
  go back to the user.
- Connections not in the file are left alone by the import (never deleted); boxes, groups and notes not in the file
  are removed from the canvas (the NetBox objects stay).
- Give every connection's `source` and `target` a box in the same file. The import does not check this: an end that
  is not on the canvas still creates a real connection in NetBox, just not drawn here.
- Keep notes short; they are sticky notes on the drawing, not documentation.
- `watermark` (e.g. `CONFIDENTIAL`), `footer: {show: true}` and `link` (icon/color/style other canvases draw a link
  to this one with) are canvas settings — set them only when asked. Icons `custom-<slug>` must already be uploaded
  (Canvas → Custom Icons); never invent a slug.
