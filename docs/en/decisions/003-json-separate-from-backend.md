# ADR 003 — JSON Separate from Backend

**Date**: 2026-12
**Status**: Accepted

## Context

The original Macri Battle Stars bundled **SDL2** and **nlohmann/json** in the
same layer (`src/platform/`). This was convenient: one include directory, one
build target, one install step. But it tied two orthogonal concerns together:

- **Graphics / input / audio** — SDL2 is the natural choice for a 2D game
  runtime.
- **Configuration parsing** — JSON is the format the game's assets are written
  in.

They are unrelated. A game that renders with raylib may still parse JSON. A
server that only parses JSON may have no graphics library at all. A tool that
ships assets may parse JSON and render headless. The two concerns do not
belong in the same package.

Additionally, bundling them sends the wrong message: a consumer that only
wants JSON is forced to install SDL2 (and its transitive dependencies:
libpng, freetype, opus, etc.), and vice versa.

## Decision

Split the two concerns into **two independent packages**:

- `mgdf-backend-sdl2` — SDL2 implementation of `IRenderer`, `IWindow`,
  `IFontFactory`, `ITextureFactory`, `IMusic`, `ISound`, `ITextureLoader`, and
  input adapters.
- `mgdf-data-json` — nlohmann/json implementation of `DataParser` and
  `DataNode`.

Both live under `mgdf::engine` interfaces. Neither depends on the other.
Consumers link only what they need.

## Consequences

**Positive:**

- ✅ **Smaller dependency footprint**: a game that uses SDL2 but prefers YAML
  installs SDL2 without nlohmann. A headless tool installs nlohmann without
  SDL2.
- ✅ **Independent versioning**: a JSON parser update does not require
  rebuilding or re-tagging the SDL2 backend. Each package follows its own
  SemVer.
- ✅ **Different teams can own them**: a backend specialist can maintain
  `mgdf-backend-sdl2` while a tools engineer maintains `mgdf-data-json`.
- ✅ **Clearer error messages**: if a link error mentions `SDL2_mixer`, it is
  obvious which package is missing. With a bundled backend, the error could
  originate from JSON code (e.g., a `DataParser` implementation that happens
  to need SDL2's filesystem).
- ✅ **Format freedom**: adding a `mgdf-data-yaml` or `mgdf-data-toml` package
  is trivial and does not touch the SDL2 backend.

**Negative:**

- ⚠️ **Two install steps**: a game that uses both must
  `find_package(mgdf-backend-sdl2)` **and** `find_package(mgdf-data-json)`.
  Mitigated by a top-level `mgdf-game-template` repository with all package
  setup pre-configured.
- ⚠️ **Two CMake exports**: `mgdf-backend-sdl2-targets.cmake` and
  `mgdf-data-json-targets.cmake`. Consumers need both. Same mitigation.
- ⚠️ **Two `CHANGELOG.md`**: users must check two files. Mitigated by the
  aggregated changelog on the docs site.

**Neutral:**

- 🛈 Both packages depend on `mgdf::engine` (for the interface headers). This is
  expected: they are implementations of engine ports.

## Alternatives considered

### Single `mgdf-platform` package

Bundle SDL2 and JSON together. Rejected: violates the orthogonality principle
above. Would force every consumer to install both. Would send the wrong
signal about what the framework's dependencies are.

### Backend in `mgdf-core`

Include SDL2 backend directly in `mgdf::engine`. Rejected: violates
[ADR 002 — Ports & Adapters](002-ports-and-adapters.md). The engine must stay
backend-agnostic.

### JSON parser in `mgdf-core`

Include nlohmann/json in `mgdf::engine`. Rejected for the same reason: engine
would depend on a third-party library, breaking the "pure C++20" guarantee for
`mgdf::engine`.

### JSON parser as part of the backend

Bundle nlohmann into `mgdf-backend-sdl2`. Rejected: forces every consumer of
the SDL2 backend to install nlohmann. Also couples the JSON `DataParser`
implementation to the graphics stack, which makes no conceptual sense.

## How the split looks in practice

`mgdf-backend-sdl2/CMakeLists.txt`:

```cmake
find_package(mgdf 0.1 REQUIRED)
find_package(SDL2 REQUIRED)
find_package(SDL2_image REQUIRED)
find_package(SDL2_ttf REQUIRED)
find_package(SDL2_mixer REQUIRED)
target_link_libraries(mgdf-backend-sdl2 PUBLIC mgdf::engine SDL2::SDL2 ...)
```

`mgdf-data-json/CMakeLists.txt`:

```cmake
find_package(mgdf 0.1 REQUIRED)
target_include_directories(mgdf-data-json SYSTEM PUBLIC
    ${PROJECT_SOURCE_DIR}/external/nlohmann/include
)
target_link_libraries(mgdf-data-json PUBLIC mgdf::engine)
```

A game that uses both:

```cmake
find_package(mgdf 0.1 REQUIRED)
find_package(mgdf-backend-sdl2 0.1 REQUIRED)
find_package(mgdf-data-json 0.1 REQUIRED)

target_link_libraries(mygame PRIVATE
    mgdf::engine
    mgdf::backend::sdl2
    mgdf::data::json
)
```

## Enforcement

- `mgdf-backend-sdl2` must not `#include <nlohmann/...>`.
- `mgdf-data-json` must not `#include <SDL2/...>` or `<SDL.h>`.
- Both CI pipelines grep for the forbidden includes and fail on match.

## Related

- [ADR 002 — Ports & Adapters](002-ports-and-adapters.md)
- [Layered Design](../architecture/layered-design.md)
- [Ports & Adapters (architecture)](../architecture/ports-and-adapters.md)