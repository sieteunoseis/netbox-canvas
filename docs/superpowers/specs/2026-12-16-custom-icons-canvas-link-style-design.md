# Custom icons + large-icon canvas links — design

Date: 2026-12-16 · Issue: [#9](https://github.com/sieteunoseis/netbox-canvas/issues/9) · Target: 0.23.0 (unreleased branch `feature/0.23.0`)

## Intent

1. **Custom icons (#9).** Users need product logos the bundled sets lack (Vocera badge, Spok, …). Sites like icons8 gate
   downloads behind a video, so we can't bundle them: the user downloads the file and uploads it to NetBox.
2. **Canvas links as large icons.** A canvas linked on another canvas can be drawn as a big icon with its name under it,
   like shapes and applications already can.

## Goals

- Upload PNG, SVG, WebP or JPEG files in NetBox, and use them as `custom-<slug>` wherever shapes and applications take an icon.
- The icon picker gets a **Custom** tab listing the uploaded icons.
- Each canvas gets `icon`, `color` and `style` (card / large icon) that set how it looks wherever it is linked
  (approach A, chosen by the user).
- Canvas links can use any icon: `mdi-`, `si-` or `custom-`.

## Non-goals

- Services in the large-icon style (dropped by the user: `ipam.Service` is a core model, so the plugin can't store icons on it).
- A mapped icon folder (the user chose uploads).
- Attribution or licence fields (the user will find other icon sources).
- Custom icons in the server-drawn thumbnail / share image, the draw.io / Excalidraw exports and the card list pages: these
  fall back to the type's generic icon, the same as `si-` logos today.
- Recolouring custom icons: the `color` field does not apply to them.

## Constraints

- **Shared DB:** prod (0.22.0) and dev share one database. New Canvas columns need `db_default`, so 0.22 can still insert
  canvases. The CustomIcon table is new, so 0.22 never touches it.
- **Shared media:** prod and dev both mount the `netbox_netbox-media-files` volume at `/opt/netbox/netbox/media`. Uploads land
  in `media/netbox-canvas-icons/` and are visible to both.
- Media is served by NetBox's own `/media/` view (login required). That suits the editor, and is why the public share image
  falls back.
- Lint with ruff (`E,F`, line 120), not black. `__version__` stays single-quoted.
- Django tests can't run on dev (no CREATEDB permission); rely on PR CI. Vitest for the frontend.

## Approaches considered

| | Approach | Trade-off | Picked |
|---|---|---|---|
| Icon source | Upload in the NetBox UI (model + media file) | more code plus a migration; friendliest for users | **yes** (user) |
| | Mapped folder plus a plugin setting | no model, but needs a volume mount on prod and dev and shell access to add icons | no |
| Canvas link look | **A:** `icon` / `color` / `style` on Canvas | same pattern as Application / Shape; one setting shows everywhere | **yes** (user) |
| | B: per placement on CanvasNode | more flexible, but a different pattern and more code | no |

## Design

### CustomIcon model (`models/icons.py`, migration 0021)

`CustomIcon(NetBoxModel)`: tags, changelog and a REST API come with it.

- `name` (CharField 100, unique)
- `slug` (SlugField 100, unique), the reference is `custom-<slug>`
- `image` (FileField, `upload_to='netbox-canvas-icons/'`)
- `description`, `comments`

Validation (`clean`):

- Extension and type must be `.png .svg .webp .jpg .jpeg`; at most 512 KB.
- SVG must parse as XML. Reject it if it contains `<script>`, `<foreignObject>`, any `on*` attribute, or an `href`/`xlink:href`
  that is not a `#fragment` or `data:image/`. Belt and braces: icons render only through `<img>`, which never runs scripts.
- Raster files are checked with Pillow (already a NetBox dependency): it must open as an image.

`delete()` raises `ProtectedError`-style validation when any Shape, Application or Canvas still has
`icon == 'custom-<slug>'`, listing them, so placed boxes never silently lose their icon. A slug rename has the same check:
refuse it while the icon is in use.

Replacing the file keeps the slug, so every box picks up the new picture.

UI: the usual NetBox list / detail / add / edit / delete / bulk-delete views, a card-grid list like Shapes (showing the
image), and a navigation item **Custom icons** next to Shapes and Applications. Permissions are standard object perms
(`netbox_service_canvas.add_customicon`, …).

REST: `/api/plugins/service-canvas/custom-icons/` (`id, url, display, name, slug, image` (absolute URL), `description, tags`).
Upload goes through the UI form; the API accepts multipart too because it is a NetBox serializer.

### Icon validator

`SHAPE_ICON_VALIDATOR` regex becomes `^(mdi|si|custom)-[a-z0-9-]+$`, and the help texts mention `custom-<slug>`. Whether the
slug exists is not checked at save, the same as `si-` today; an unknown slug renders the default icon.

### Canvas fields (migration 0021, same file)

- `icon` CharField(100, blank, default '', `db_default=''`, SHAPE_ICON_VALIDATOR), empty = `mdi-open-in-app` (today's icon)
- `color` ColorField(blank, default '', `db_default=''`)
- `style` CharField(choices ShapeStyleChoices, default 'card', `db_default='card'`)

These go on the canvas add/edit form (a "Link appearance" fieldset), bulk edit, CSV import (optional columns), the table
(columns hidden by default), the filterset, the serializer and YAML export/import (`canvas:` header keys, optional).

### Graph descriptor

`graph.py` `CANVAS_LABEL` branch adds `data["canvas_link"].update(icon=..., color=..., style=...)`.
Custom icons are sent as a list on the editor bootstrap: the editor view passes `custom_icons: [{slug, name, url}]`
(one query, small). No per-icon round-trips.

### Frontend

- `customIcons.ts`: a module-level map, slug → {name, url}, filled from the bootstrap data; `isCustomIcon(name)`.
  Icons uploaded in another tab after the editor opened appear on reload (acceptable).
- `Icon.tsx`: `custom-` → `<img className="nsc-custom-icon" src=url alt=name>`, with `object-fit: contain`. An unknown
  slug falls back to the default icon. `color` is ignored for custom icons.
- `ShapeIconPicker.tsx`: a third tab, **Custom**, with a search filter, an empty state that links to the upload page, and
  "Upload icon…" linking to `/plugins/service-canvas/custom-icons/add/?return_url=…` in a new tab.
- `ObjectNode.tsx`: `iconOnly` also when `desc.type === 'canvas' && desc.canvas_link?.style === 'icon'`; the icon is
  `canvas_link.icon || 'mdi-open-in-app'`, coloured with `canvas_link.color`. Canvas boxes in card style also use the chosen
  icon in the header.
- Exports via html-to-image (PNG/SVG/PDF): `<img>` from the same origin is inlined by the library. Verify in the browser; if
  it fails, inline it as a data URL before export.
- draw.io / Excalidraw: custom icons fall back to the generic icon.

### Server-drawn thumbnail / share image

`thumbnail.py`: `_is_icon_shape` also covers `type == 'canvas'` with style `icon`; the canvas icon/colour come from the
descriptor. `_icon()` already falls back to `mdi-shape-outline` for unknown names, which covers `custom-`/`si-`. The card
list `card_icon` tag maps `custom-` to the default, like `si-`. The canvas card style also shows its icon there.

### Docs and housekeeping

- README: a "Custom icons" section (where to get icons, supported formats, the 512 KB limit, the reference syntax);
  canvas link appearance.
- CHANGELOG 0.23.0: Added custom icons (#9) and canvas link icon/colour/style.
- The AI skill `skills/netbox-canvas/`: mention `custom-<slug>` and the canvas style keys in YAML.

## Testing

- Django (CI): CustomIcon validation (each allowed type passes; a script SVG, an onload attribute, an external href, a
  bad extension and an oversize file are each refused); delete/rename refused while in use; the validator accepts
  `custom-x`; canvas form/CSV/YAML round-trip the new fields; the descriptor contains them; the thumbnail draws a
  large-icon canvas.
- Vitest: Icon renders `<img>` for custom names and falls back for unknown ones; the picker's Custom tab lists and filters;
  ObjectNode is icon-only for a canvas with style `icon`.
- Manual on netbox-dev: upload `icons8-vocera-96.png` and `spok.webp` (from `biccapps-docker-compose/netbox/custom/`);
  use them on a shape, an application and a canvas link in large-icon style; export to PNG/PDF. Any write on dev hits
  prod data, so create test icons/shapes on purpose and delete them after.

## Left to the builder

- The exact form layout, CSS sizing for `<img>` in cards versus large-icon nodes, and the wording of empty states.
- Whether the card-list pages show custom images (a nice-to-have; fall back if it gets complicated).
