# ADR 002 — Ports & Adapters

**Date**: 2026-12
**Status**: Accepted

## Context

MGDF is a framework, not a game. To be usable by projects with different
platforms, graphics libraries, and data formats, its core must not depend on
any specific library. The opposite (a core that assumes SDL2 or JSON) would
force every consumer to use those libraries, or fork the framework.

The original Macri Battle Stars had this problem: `GameScene`, `HUDScene` and
the loaders assumed SDL2 and nlohmann/json were always present. Extracting the
framework required choosing an abstraction model.

## Decision

Adopt **Ports & Adapters** (hexagonal architecture) as the primary integration
model.

- The **core** (`mgdf::domain` + `mgdf::engine`) defines interfaces only.
- Every external dependency is an **adapter** in a separate package.
- The engine consumes interfaces; the adapters implement them.
- No adapter is required. Games link only the adapters they use.

The core compiles with a bare C++20 toolchain. The adapters pull their own
dependencies (`SDL2`, `nlohmann/json`) transitively.

## Consequences

**Positive:**

- ✅ **Portability**: `mgdf::domain` builds on any platform with a C++20
  toolchain. `mgdf::engine` builds anywhere a platform implementation exists.
- ✅ **Testability**: headless mock implementations let tests run without a
  window, in CI, in milliseconds.
- ✅ **Optional dependencies**: a game that only needs ECS + JSON does not
  pull SDL2. A server that only needs ECS does not pull JSON.
- ✅ **Replaceability**: swapping SDL2 for raylib requires changing one line
  in the game's `main()`.

**Negative:**

- ⚠️ **More code**: every feature requires an interface + at least one
  implementation. A game that uses exactly one library pays the abstraction
  cost up front, even if it never swaps.
- ⚠️ **Indirection**: reading the SDL2 implementation requires jumping through
  `SDLRenderer → IRenderer`, which slows onboarding for new contributors.
- ⚠️ **Performance-sensitive paths need care**: virtual dispatch in tight
  loops (e.g., per-`DrawCommand`) has a cost. Mitigated by batching commands
  via `RenderQueue` and sorting once per frame.

**Neutral:**

- 🛈 The abstraction layers add one level of `#include` depth
  (`mgdf/backend/sdl2/...` vs `SDL.h`), which is a small learning cost for
  consumers.

## Alternatives considered

### Single-package framework (core + SDL2 bundled)

Simpler for consumers. Rejected because it forces SDL2 on everyone and
prevents the framework from being used in headless or specialized contexts.

### Template-based backend injection

`Engine<SDL2Backend>` instead of `Engine{ IPBackend& }`. Rejected because:
- Templates propagate through every type in the engine, making error messages
  unreadable.
- Compiled binary size explodes if a game uses two backends (e.g., editor +
  game).
- Swapping backends at runtime (a common editor feature) becomes impossible.

### No abstraction, feature flags

`#ifdef SDL2` everywhere. Rejected because it turns every source file into a
conditional soup, breaks static analysis, and does not scale beyond two
backends.

## Enforcement

- `domain/CMakeLists.txt` has no `target_link_libraries` beyond the standard
  library.
- `engine/CMakeLists.txt` links only `mgdf::domain`.
- CI runs a job that greps for `<SDL`, `<nlohmann` in `mgdf::engine` sources
  and fails on match. See [Layered Design](../architecture/layered-design.md).

## Related

- [ADR 001 — Pure Domain](001-pure-domain.md)
- [ADR 003 — JSON Separate from Backend](003-json-separate-from-backend.md)
- [Ports & Adapters (architecture)](../architecture/ports-and-adapters.md)