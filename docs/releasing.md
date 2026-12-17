# Releasing

Publishing runs from `.github/workflows/release.yml` when a `v*` tag is pushed: it checks that the tag matches
`pyproject.toml` and `netbox_service_canvas/__init__.py`, creates the GitHub release from the CHANGELOG section and
uploads to PyPI with *Trusted Publishing* (no API token stored).

## One-time setup

1. [pypi.org → Account → Publishing](https://pypi.org/manage/account/publishing/) → **Add a new pending publisher**
   (GitHub): project `netbox-canvas`, owner `sieteunoseis`, repository `netbox-canvas`, workflow `release.yml`,
   environment `pypi`.
2. GitHub: **Settings → Environments → New environment** → `pypi`.

## Each release

1. Bump the version in `pyproject.toml` and `netbox_service_canvas/__init__.py`, add the CHANGELOG section and a
   `COMPATIBILITY.md` row (must match `min_version` / `max_version`).
2. Rebuild the frontend (`cd frontend && npm test && npm run build`) and commit the bundle.
3. Push `main`, wait for CI, then tag:

```bash
git tag vX.Y.Z && git push origin vX.Y.Z
```

`release.yml` creates the GitHub release and publishes to PyPI. Separately, every push to `main` runs
[netbox-plugin-audit](https://github.com/sieteunoseis/netbox-plugin-audit) (`audit.yml`, newest audit release) and
updates the **Plugin audit: main** issue; it is open while the audit reports errors. To re-run:
**Actions → Plugin audit → Run workflow**.
