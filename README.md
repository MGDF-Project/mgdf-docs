# mgdf-docs

Official documentation for the **[MGDF — Macri Game Development Framework](https://mgdf-project.github.io/mgdf-docs/)**.

[![Docs](https://img.shields.io/badge/docs-mgdf--project.github.io-blue)](https://mgdf-project.github.io/mgdf-docs/)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)

**Português:** [README.pt.md](README.pt.md)

This repository is an **aggregator** that:

- Hosts the high-level guides (architecture, tutorials, ADRs)
- Generates the API reference for the three packages via Doxygen (`mkdoxy`)
- Aggregates the `CHANGELOG.md` of each package
- Publishes the site via GitHub Pages in English and Portuguese

## Structure

```
docs/
├── index.md
├── index.pt.md
├── getting-started/
│   └── <page>/
│       ├── index.md
│       └── index.pt.md
├── architecture/
├── tutorials/
├── decisions/
└── assets/
```

The [`mkdocs-static-i18n`](https://github.com/ultrabug/mkdocs-static-i18n) plugin handles routing automatically:

| URL | Language |
|-----|----------|
| `https://mgdf-project.github.io/mgdf-docs/` | English (default) |
| `https://mgdf-project.github.io/mgdf-docs/pt/` | Brazilian Portuguese |

The API reference (`/api/`) and the changelog (`/changelog/`) exist only in English; on the Portuguese site they use `fallback_to_default`.

## Local development

### With Docker (recommended)

Prerequisite: [Docker Desktop](https://www.docker.com/products/docker-desktop/) installed.

The three package repositories (`mgdf-core`, `mgdf-backend-sdl2`, `mgdf-data-json`) must exist as siblings of `mgdf-docs/` on the host:

```
workspace/
├── mgdf-core/
├── mgdf-backend-sdl2/
├── mgdf-data-json/
└── mgdf-docs/        ← you are here
```

From the root of `mgdf-docs/`:

```bash
docker compose up --build
```

**Note:** the local server uses the path from `site_url` as its base to mirror production. Open `http://localhost:8000/mgdf-docs/` (English) or `http://localhost:8000/mgdf-docs/pt/` (Portuguese), not `http://localhost:8000/`.

Edits under `docs/` reload automatically.

To validate without starting the server:

```bash
docker compose run --rm docs mkdocs build --strict
```

Stop the server with `Ctrl+C`, then run `docker compose down`.

### Without Docker

Requires Python 3.12+, Doxygen, and Graphviz on the host. The same sibling repositories above are required.

```bash
python -m venv .venv
source .venv/bin/activate          # Linux/macOS
# .venv\Scripts\activate           # Windows
pip install -r requirements.txt

mkdocs serve
```

Open `http://localhost:8000/mgdf-docs/` (English) or `http://localhost:8000/mgdf-docs/pt/` (Portuguese). Edits reload automatically.

To run a strict validation build:

```bash
mkdocs build --strict
```

## Publication

The workflow [`.github/workflows/build-docs.yml`](.github/workflows/build-docs.yml) triggers on:

- `push` to `main`
- `pull_request` to `main`
- daily cron at 06:00 UTC (rebuild with the latest package versions)
- `workflow_dispatch` (manual)

The site is published at [mgdf-project.github.io/mgdf-docs](https://mgdf-project.github.io/mgdf-docs/).

## Adding a new page

1. Create an English page at `docs/<category>/<page>/index.md`
2. Create the Portuguese translation at `docs/<category>/<page>/index.pt.md`
3. Add the corresponding entry to `nav:` in `mkdocs.yml`
4. If the entry's title needs translation, add it to `nav_translations.pt`

If the translation is not yet available, the Portuguese site automatically falls back to English (`fallback_to_default: true`), with the correct URL.

## License

MIT — see [LICENSE](LICENSE).
