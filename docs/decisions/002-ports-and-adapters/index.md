# ADR 002 — Ports & Adapters

**Date**: 2026-12
**Status**: Accepted

## Context

MGDF is a framework, not a game. To be usable by projects with different platforms, graphics libraries, and data formats, its core must not depend on any specific library. The opposite (a core that assumes SDL2 or JSON) would
force every consumer to use those libraries, or fork the framework.

The original Macri Battle Stars project was **monolithic in terms of project and distribution**. The code was organized into directories by layer (`domain/`, `engine/`, `game/`, `platform/`) and even into separate CMake targets, but everything lived in a single repository, compiled into a single executable, and installed a single binary. SDL2 and nlohmann/json were both in `src/platform/`, with no separation, and there was no `install()` or `find_package`, so external consumers could not reuse the engine or ECS without copying the entire repository. This made it difficult to change in four dimensions:

- **Reusability**: using only the ECS in another project required copying `src/domain/` and rebuilding the build setup from scratch.
- **Isolated testability**: running tests without SDL required manual stubs in `tests/stubs/`, because no official headless backend was available.
- **Implementation swapping**: `src/game/` instantiated `SDLPlatformFactory` directly — swapping backends required editing the game code.
- **Independent evolution**: any change in any layer required recompiling everything; there were no separate releases for the engine, backend, or parser.

Extracting the framework required transforming this architectural organization into **distribution modularity**: publishable packages (`mgdf-core`, `mgdf-backend-sdl2`, `mgdf-data-json`), explicit interfaces (Ports & Adapters), and a composition model in which each consumer chooses only the dependencies it needs.

## Decision

Adopt **Ports & Adapters** (hexagonal architecture) as the primary integration model.

- The **core** (`mgdf::domain` + `mgdf::engine`) defines interfaces only.
- Every external dependency is an **adapter** in a separate package.
- The engine consumes interfaces; the adapters implement them. In particular, `IRenderer` delegates drawing each `DrawCommand` to an `IDrawCommandHandler` registered by the adapter — the adapter implements the handlers, not the `draw()` method itself.
- No adapter is required. Games link only the adapters they use.

The core compiles with a bare C++20 toolchain. The adapters pull their own dependencies (`SDL2`, `nlohmann/json`) transitively.

## Consequences

**Positive:**

- ✅ **Portability**: `mgdf::domain` builds on any platform with a C++20 toolchain. `mgdf::engine` builds anywhere a platform implementation exists.
- ✅ **Testability**: headless mock implementations let tests run without a window, in CI, in milliseconds.
- ✅ **Optional dependencies**: a game that only needs ECS + JSON does not pull SDL2. A server that only needs ECS does not pull JSON.
- ✅ **Replaceability**: swapping SDL2 for raylib requires changing one line in the game's `main()`.

**Negative:**

- ⚠️ **More code**: every feature requires an interface + at least one implementation. A game that uses exactly one library pays the abstraction cost up front, even if it never swaps.
- ⚠️ **Indirection**: reading the SDL2 implementation requires jumping through `SDLRenderer → IRenderer`, which slows onboarding for new contributors.
- ⚠️ **Performance-sensitive paths need care**: virtual dispatch in tight loops (e.g., per-`DrawCommand`) has a cost. Mitigated by batching commands via `RenderQueue` and sorting once per frame.

**Neutral:**

- 🛈 The abstraction layers add one level of `#include` depth (`mgdf/backend/sdl2/...` vs `SDL.h`), which is a small learning cost for consumers.

## Alternatives considered

### Single-package framework (core + SDL2 bundled)

Simpler for consumers. Rejected because it forces SDL2 on everyone and prevents the framework from being used in headless or specialized contexts.

### Template-based backend injection

`Engine<SDL2Backend>` instead of
`Engine{ IPlatformFactory&, DataParser&, WindowSettings }`. Rejected because:

- Templates propagate through every type in the engine, making error messages unreadable.
- Compiled binary size explodes if a game uses two backends (e.g., editor + game).
- Swapping backends at runtime (a common editor feature) becomes impossible.

### No abstraction, feature flags

Using `#ifdef SDL2` / `#elif RAYLIB` around **implementation blocks**
to select the backend at compile time. Rejected because:

- It turns every source file into a conditional soup. Static analysis tools (clangd, clang-tidy, IntelliSense) do not know which branch is active and report false positives.
- It scales poorly linearly: with N backends and M files, N × M combinations of code need to be tested.
- It makes swapping backends at runtime (common in editors) impossible: the choice happens before the binary exists.

> Include guards (`#ifndef HEADER_H` / `#define` / `#endif`) **are not** what this alternative describes — they only prevent the same header from being included twice and do not condition architecture. MGDF uses include guards in every header, and this practice is orthogonal to this decision.

## Enforcement

- `domain/CMakeLists.txt` has no `target_link_libraries` beyond the standard library.
- `engine/CMakeLists.txt` links only `mgdf::domain`.
- CI runs two verification jobs (`grep` across the sources):
  - **`mgdf::domain`**: fails if it finds `<mgdf/engine/`, `<mgdf/backend/`, `<mgdf/data/`, `<SDL`, or `<nlohmann`. Protects [ADR 001](../001-pure-domain/index.md).
  - **`mgdf::engine`**: fails if it finds `<mgdf/backend/`, `<mgdf/data/`, `<SDL`, or `<nlohmann`. Protects this ADR.

  See [Layered Design](../../architecture/layered-design/index.md) for the rationale.

## Related

- [ADR 001 — Pure Domain](../001-pure-domain/index.md)
- [ADR 003 — JSON Separate from Backend](../003-json-separate-from-backend/index.md)
- [Ports & Adapters (architecture)](../../architecture/ports-and-adapters/index.md)