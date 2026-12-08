# ADR 004 — Engine Value Objects

**Date**: 2026-12
**Status**: Accepted

## Context

MGDF's `mgdf::domain` layer is ECS-only. It knows `Entity`, `World`, `View`,
`ComponentManager` — and nothing else. But the `mgdf::engine` layer needs
small, ubiquitous types to express its interfaces: positions, dimensions,
rectangles, circles, colors, camera viewports.

There are three plausible homes for these types:

1. **`mgdf::domain`** — keeps them close to components, but couples the ECS
   to 2D-game concepts (`Position`, `Color`).
2. **`mgdf::engine`** — in a dedicated `mgdf::engine::primitives` (and
   `value_objects`) submodule.
3. **Each game** — every project declares its own `Position`, `Color`, etc.

During extraction, we had to decide which option to adopt.

## Decision

Value objects live in **`mgdf::engine`**, split into two submodules:

- `mgdf::engine::primitives` — `Position`, `Dimension2D`, `Rectangle`,
  `Circle`, `AABB`, `Polygon`, `Corners`, `Color`. Pure data, no methods
  beyond trivial helpers.
- `mgdf::engine::value_objects` — `Viewport`, `RenderContext`, `Camera2D`,
  `WindowSettings`. Slightly higher-level but still engine-wide.

`mgdf::domain` **does not contain** any value object or game component.

## Consequences

**Positive:**

- ✅ **`domain` stays truly pure**: it can be reused in any context (headless
  server, financial simulation, particle system). No dependency on 2D-game
  concepts.
- ✅ **`engine` interfaces use the value objects**: `IRenderer::setViewport(const Viewport&)`,
  `DrawCircleCommand` contains a `Circle`, etc. Consistent types throughout
  the API.
- ✅ **Games import from one place**: `#include <mgdf/engine/primitives/Position.h>`
  gives every game the same `Position`. No duplication across projects.
- ✅ **Backends can assume the exact shape**: an SDL2 backend knows exactly
  what `Color` contains (4 bytes RGBA), so no conversion layer is needed.

**Negative:**

- ⚠️ **`domain` loses some convenience**: a game that uses only
  `mgdf::domain` (e.g., a headless ECS simulation) cannot use `Position` from
  the framework. It must declare its own, or add `mgdf::engine` as a
  dependency. Mitigated by keeping such use cases rare; most games link the
  engine anyway.
- ⚠️ **Two include paths**: `<mgdf/engine/primitives/Position.h>` vs
  `<mgdf/engine/value_objects/Camera2D.h>`. Minor learning cost; documented in
  the [Architecture overview](../architecture/overview.md).

**Neutral:**

- 🛈 A game may still declare its own `MyPosition` if it prefers. The framework
  value objects are the **default**, not the **only** option.

## Alternatives considered

### Value objects in `mgdf::domain`

Would allow `mgdf::domain`-only users to have `Position`. Rejected: violates
[ADR 001 — Pure Domain](001-pure-domain.md). Makes the ECS depend on 2D-game
concepts.

### Value objects in a third package (`mgdf-primitives`)

A dedicated package between `domain` and `engine`. Rejected: overkill for
8 structs with no dependencies. Adds a build target, an install step, and a
CMake export for negligible benefit. If a future need arises (e.g., a
`mgdf-physics` package that needs `Position` without the engine), the split
can be revisited — but not pre-emptively.

### Value objects per game

Every project declares its own `Position`, `Color`, `Rectangle`. Rejected:
duplication across every MGDF game, and forces a conversion layer in every
backend. The purpose of a framework is to remove boilerplate, and this would
introduce it.

### Value objects as templates

`Position<float>` / `Position<double>` for precision choice. Rejected: 99% of
games use `float`. Templates propagate through every API, making error
messages and header compilation slower for a feature almost nobody needs.

## What lives where (final map)

| Type | Namespace | Header |
|------|-----------|--------|
| `Position` | `mgdf` | `mgdf/engine/primitives/Position.h` |
| `Dimension2D` | `mgdf` | `mgdf/engine/primitives/Dimension2D.h` |
| `Rectangle` | `mgdf` | `mgdf/engine/primitives/Rectangle.h` |
| `Circle` | `mgdf` | `mgdf/engine/primitives/Circle.h` |
| `AABB` | `mgdf` | `mgdf/engine/primitives/AABB.h` |
| `Polygon` | `mgdf` | `mgdf/engine/primitives/Polygon.h` |
| `Corners` | `mgdf` | `mgdf/engine/primitives/Corners.h` |
| `Color` | `mgdf` | `mgdf/engine/primitives/Color.h` |
| `Viewport` | `mgdf` | `mgdf/engine/value_objects/Viewport.h` |
| `RenderContext` | `mgdf` | `mgdf/engine/value_objects/RenderContext.h` |
| `Camera2D` | `mgdf` | `mgdf/engine/value_objects/Camera2D.h` |
| `WindowSettings` | `mgdf` | `mgdf/engine/value_objects/WindowSettings.h` |

## What does **not** live in `mgdf::engine`

- `TransformComponent`, `HealthComponent`, `SpriteComponent` — game-specific,
  belong to the game project.
- `CharacterDefinition`, `RoundPhase`, `SkillTree` — game-specific value
  objects, belong to the game project.
- `Animation`, `AnimationSet`, `StateId`, `DebugConfig` — game-specific,
  belong to the game project.
- `FlexEnums` — currently game-specific (used only by UI components). If the
  framework later adds a generic UI layer, this may migrate; not now.

## Enforcement

- `mgdf::domain` headers must not `#include <mgdf/engine/...>`.
- `mgdf::engine::primitives` must contain only trivially copyable structs with
  no dependencies on `mgdf::domain` or `mgdf::engine` beyond standard library.
- CI runs `grep` for game-specific types in `include/mgdf/engine/` and fails
  on match.

## Related

- [ADR 001 — Pure Domain](001-pure-domain.md)
- [ADR 002 — Ports & Adapters](002-ports-and-adapters.md)
- [Architecture overview](../architecture/overview.md)