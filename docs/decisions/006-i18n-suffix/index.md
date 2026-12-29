# ADR 006 — Documentation i18n Suffix Mode

**Date**: 2026-12
**Status**: Accepted

## Context

The `mgdf-docs` repository used the `mkdocs-static-i18n` plugin in `folder` mode, where each locale has its own `docs_dir` (`docs/en/` for English, `docs/pt/` for Portuguese). This configuration had three problematic consequences:

1. **Duplicated assets**: static files (SVGs, images, CSS) had to be copied to both `docs/en/assets/` and `docs/pt/assets/` — no cross-locale sharing.
2. **Dead `docs/assets/`**: files placed in the root assets folder were silently ignored by the plugin, creating confusion about where to place new assets.
3. **Friction when adding assets**: each new asset required two operations (copy to both locales) and the guarantee they stayed identical.

The site shares visual assets between locales (favicon, neutral diagrams, CSS) and may benefit from locale-specific assets in the future (e.g., translated diagrams).

## Decision

Migrate from `docs_structure: folder` to `docs_structure: suffix`, reorganizing pages into a **folder-per-page** layout.

### Configuration

```yaml
- i18n:
    docs_structure: suffix
    reconfigure_material: true
    reconfigure_search: true
    fallback_to_default: true
    languages:
      - locale: en
        name: English
        build: true
        default: true
      - locale: pt
        name: Português (Brasil)
        build: true
```

### File layout

Each page has its own folder with `index.md` (English) and `index.pt.md` (Portuguese):

```
docs/
├── index.md
├── index.pt.md
├── architecture/
│   └── overview/
│       ├── index.md        (EN)
│       └── index.pt.md     (PT)
├── decisions/
│   └── 001-pure-domain/
│       ├── index.md        (EN)
│       └── index.pt.md     (PT)
└── assets/                  (shared between locales)
    ├── images/
    └── stylesheets/
```

### Shared vs. locale-specific assets

- **Neutral** (used by both locales): `docs/assets/images/foo.svg` — single path.
- **PT-specific** (translated): `docs/assets/images/pt/foo.svg` — the `pt/` variant is visible in the layout.

Pages reference their own locale's asset. If an asset has no PT variant, the PT page references the neutral one.

### `default: true` instead of `default_language`

The initial spec envisioned `default_language: en` at the plugin level. The installed version (1.2.8) of `mkdocs-static-i18n` **does not recognize** this key in suffix mode — it emits a warning "Unrecognised configuration name: default_language". The default locale is determined by `default: true` in the corresponding `languages` entry.

## Consequences

**Positive:**

- ✅ **Single source of assets**: `docs/assets/` is once again the canonical location for shared files. A new favicon, neutral diagram, or CSS file lives in one place only.
- ✅ **URLs preserved**: with `use_directory_urls: true` (default), the URLs `/architecture/overview/` and `/pt/architecture/overview/` remain identical to folder mode. External bookmarks don't break.
- ✅ **MkDocs-aligned structure**: folder-per-page is the recommended pattern for static docs; URLs stay clean and each page is self-contained.
- ✅ **Flexibility for locale-specific assets**: the PT variant in `docs/assets/images/pt/` is visible and obvious, without polluting the neutral path.

**Negative:**

- ⚠️ **One-time migration**: moving ~30 files, fixing internal links in every `.md`, updating `nav` and `nav_translations`, updating the CI workflow and `.gitignore`. Mechanical work, done once.
- ⚠️ **Longer relative links**: from `overview/index.md` to another page in the same category now requires `../other-page/index.md` instead of `other-page.md`. No visual impact, source only.
- ⚠️ **Contributors must understand the convention**: new ADRs, tutorials, etc. follow folder-per-page. Documented in `contributing/index.md`.

**Neutral:**

- 🛈 The `nav` in `mkdocs.yml` keeps referencing logical paths (`architecture/overview/index.md`); the plugin resolves the locale underneath.

## Alternatives considered

### Keep folder mode with asset duplication

Simple, but every new asset requires two operations. Fine for 5 assets; friction for 50 (logo, per-page screenshots, custom CSS). Rejected.

### Keep folder mode with a copy hook

Add a Python hook (`on_pre_build`) that copies `docs/assets/` to `docs/en/assets/` and `docs/pt/assets/` on every build. Rejected: introduces "magic" into the build, can confuse contributors (creating a file in `docs/en/assets/` that disappears on the next build), and adds a code file to the docs repo.

### Keep suffix mode with flat `.pt.md`

Sufficient for asset sharing. Rejected in favor of folder-per-page because: (a) URLs are cleaner with `use_directory_urls: true`, (b) each page has its own folder, which facilitates per-page assets in the future, (c) folder-per-page is the de facto standard in modern MkDocs docs.

### Everything in a single `docs_dir` with manual `languages`

Drop the i18n plugin, create `docs/en/` and `docs/pt/`, and configure `nav` manually for each. Rejected: loses cross-locale search, `nav_translations`, `fallback_to_default`, and other plugin benefits.

## Enforcement

- `mkdocs.yml` keeps `docs_structure: suffix`.
- `docs/assets/` is the single source for shared assets. Do not create `docs/en/assets/` or `docs/pt/assets/` — they no longer exist.
- New pages follow folder-per-page (`docs/<category>/<page>/index.md` + `index.pt.md`).
- `mkdocs build --strict` in CI fails on broken links, missing assets, or pages in `nav` without a corresponding file.

## Related

- [ADR 005 — Docker in Development Infrastructure](../005-docker-development/index.md)
