# Custom icons + large-icon canvas links Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Uploadable custom icons (`custom-<slug>`) for shapes, applications and canvases, plus a card/large-icon style and an icon for canvas links.

**Architecture:** A new `CustomIcon` NetBoxModel stores the files in media. The icon validator accepts `custom-`. Canvas gets `icon/color/style`. The editor receives the custom icon list in its bootstrap config, and `Icon.tsx` renders `custom-` names as `<img>`.

**Tech Stack:** Django/NetBox 4.7 plugin, React + Vite + Vitest frontend.

**Spec:** docs/superpowers/specs/2026-12-16-custom-icons-canvas-link-style-design.md

## Global Constraints

- Allowed types: `.png .svg .webp .jpg .jpeg`; max 512 KB; `upload_to='netbox-canvas-icons/'`.
- Icon regex: `^(mdi|si|custom)-[a-z0-9-]+$`.
- Canvas: `icon` (100, db_default ''), `color` (db_default ''), `style` (card|icon, db_default 'card'); default canvas icon `mdi-open-in-app`.
- One migration: `0021_customicon_canvas_link_style`.
- ruff E,F line 120; `__version__` single-quoted; version stays 0.23.0 (unreleased branch).

## Review Focus

- SVG with `onload=` / `<script>` / an external `href` must be refused → `test_svg_unsafe_refused`.
- Deleting an icon that a shape/app/canvas uses must be refused → `test_delete_in_use_refused`.
- An unknown `custom-` slug on a box must render the default icon, not a broken image → vitest `Icon falls back`.
- A canvas with style `icon` in the thumbnail must render as a large icon → `test_thumbnail_canvas_icon`.
- Prod 0.22 inserting canvases without the new columns → `db_default` on all three (checked in the migration).

---

### Task 1: CustomIcon model, validation, migration
**Files:** create `models/icons.py`; modify `models/__init__.py`, `models/shapes.py` (regex), `models/canvas.py` (3 fields); create `migrations/0021_customicon_canvas_link_style.py`; test `tests/test_custom_icons.py`.
**Produces:** `CustomIcon(name, slug, image, description, comments)`, `CustomIcon.reference -> 'custom-<slug>'`, `icon_users(reference) -> list[obj]`, `validate_icon_file(f)`.
- [ ] Tests: each allowed type accepted; bad extension, >512 KB, non-image PNG, and unsafe SVG (script / onload / external href / foreignObject) refused; `custom-x` passes `SHAPE_ICON_VALIDATOR`; delete and slug rename refused while in use.
- [ ] Implement, make the migration, ruff.

### Task 2: NetBox UI + REST + GraphQL + search for CustomIcon
**Files:** `views.py`, `urls.py`, `navigation.py`, `forms/*`, `tables.py`, `filtersets.py`, `api/*`, `graphql/*`, `search.py`, `ui/panels.py`, template `customicon_list.html` (card grid), `customicon.html` panel image.
- [ ] Tests: list/add (multipart)/detail/delete views 200; API list returns `image` URL; nav test includes `customicon_list`.

### Task 3: Canvas link appearance (server)
**Files:** `forms/model_forms.py`, `bulk_edit.py`, `bulk_import.py`, `filtersets.py`, `tables.py`, `api/serializers.py`, `ui/panels.py`, `canvas_yaml.py`, `graph.py` (canvas_link icon/color/style), `thumbnail.py` (canvas large icon), `templatetags` card_icon (custom → default), `views.editor_config` (`custom_icons`).
- [ ] Tests: descriptor has icon/color/style; thumbnail draws a canvas with style icon as an icon shape; editor config lists custom icons; YAML round trip.

### Task 4: Frontend
**Files:** create `customIcons.ts`; modify `Icon.tsx`, `ShapeIconPicker.tsx` (Custom tab), `ObjectNode.tsx` (canvas iconOnly + icon), `NodePanel.tsx` (CanvasLinkEditor), `api.ts` (`updateCanvas`), `types.ts`, `main.tsx` (load config), `styles.css`, the `nodeIcon` helper.
- [ ] Vitest: Icon renders img for a known custom icon, default for unknown; picker Custom tab filter; `nodeIcon` for a canvas link.
- [ ] `npm run build`, copy into the dist.

### Task 5: Docs, CHANGELOG, skill, dev verification
- [ ] README section, CHANGELOG 0.23.0, skill YAML keys.
- [ ] On netbox-dev: migrate, upload the Vocera PNG + Spok WebP, use them on a shape/app/canvas link, export PNG, then clean up the test objects.
