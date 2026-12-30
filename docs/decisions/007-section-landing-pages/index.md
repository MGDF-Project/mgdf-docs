# ADR 007 — Section Landing Pages

**Date**: 2026-12
**Status**: Accepted

## Context

Material for MkDocs `navigation.indexes` turns the first child of each section into the group's index page. Before explicit landing pages, MkDocs absorbed pages such as `Installation`, `Overview`, `Custom Components`, and `ADR 001`, removing them from the navigation list.

Removing `navigation.indexes` fixed the symptom but lost the standard index-page behavior and left section titles disconnected from their own content.

## Decision

- Create `index.md` and `index.pt.md` in first-level sections with children: Getting Started, Architecture, Tutorials, and Decisions.
- List each landing without a label as the first item in its `nav` section.
- Keep `navigation.indexes` enabled in `theme.features`.
- Each landing contains its own introductory text and links to the child pages without duplicating them.

## Consequences

**Positive:**

- ✅ Every child remains visible in the sidebar, including Installation, Overview, Custom Components, and ADR 001.
- ✅ The section title leads to the corresponding landing page.
- ✅ Each section has an obvious entry point and introductory context.

**Negative:**

- ⚠️ Eight new files are required for four sections in two languages.
- ⚠️ There is slight redundancy between the section title and the child list.

**Neutral:**

- 🛈 Landing-page content can be expanded independently of its child pages.

## Alternatives considered

### Remove `navigation.indexes`

The simpler option, already used before this decision. Rejected because it loses index pages and diverges from Material for MkDocs conventions.

### Accept implicit behavior

Keep the first child as an implicit index without an explicit landing page. Rejected because navigation becomes unclear and requires readers to discover that the section title is clickable.

## Enforcement

- Every section with children has `index.md` and `index.pt.md`.
- `nav` lists each landing without a label before the child entries.
- `mkdocs build --strict` validates paths and links.

## Related

- [ADR 001 — Pure Domain](../001-pure-domain/index.md)
- [ADR 006 — Documentation i18n Suffix Mode](../006-i18n-suffix/index.md)
