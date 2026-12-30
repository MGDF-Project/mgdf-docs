# Decisions

Architecture Decision Records explain important choices made for MGDF and why alternatives were rejected.

| ADR | Title | Summary |
|---|---|---|
| [001](001-pure-domain/index.md) | Pure Domain | Keeps domain code independent of engine and backend dependencies. |
| [002](002-ports-and-adapters/index.md) | Ports & Adapters | Defines interfaces for replaceable platform implementations. |
| [003](003-json-separate-from-backend/index.md) | JSON Separate from Backend | Keeps JSON data parsing separate from rendering backends. |
| [004](004-engine-value-objects/index.md) | Engine Value Objects | Places game-specific value objects in the engine layer. |
| [005](005-docker-development/index.md) | Docker in Development Infrastructure | Defines where Docker reduces local setup friction. |
| [006](006-i18n-suffix/index.md) | Documentation i18n Suffix Mode | Migrates docs to suffix i18n and folder-per-page. |
| [007](007-section-landing-pages/index.md) | Section Landing Pages | Adds explicit index pages for navigation sections. |
