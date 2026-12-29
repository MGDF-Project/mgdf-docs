# Layered Design

This page explains **why** MGDF is structured in layers with distinct responsibilities, what each layer guarantees, and how to keep the structure healthy as the framework and games evolve.

## The Problem That Layers Solve

Without layers, it becomes more difficult to determine the flow of dependencies between classes and the responsibility of each group of classes in the project. Layered architecture allows you to modularize the project and, therefore, assign a single responsibility to each module. If this architecture is not established, it becomes more difficult to measure the predictability and impact size of architectural changes.

A layered architecture imposes a **directional dependency**: each layer knows only the layers below it. This means that:

- You can replace a layer without touching the layers above it.
- You can test each layer in isolation.
- You can reason about one layer without worrying about the others.

## The Three Guarantees

### 1. `mgdf::domain` is portable

The `domain` layer compiles with a pure C++20 toolchain, without relying on external dependencies. This layer is intended to be compilable on Linux and Windows operating systems, using C++ standards compatible with the compilers on both platforms.

**Why this matters**: you can prototype an ECS-based simulation in a single `g++ -std=c++20 main.cpp` file. You can distribute it as an educational library. You can test it at full speed.

**How this is guaranteed**: `domain/CMakeLists.txt` has no calls to `target_link_libraries` other than standard headers. It is impossible to introduce a dependency without breaking the build.

### 2. `mgdf::engine` is backend-agnostic

The `engine` layer defines the **ports** (interfaces) — `IRenderer`, `IWindow`, `IPlatformFactory`, `DataParser`, `IFont`, `ITexture` — and runs the game loop. The layer does not care which backend is connected.

**Why it matters**: the same engine works with SDL2, raylib, GLFW, or a headless mock. Your game logic does not depend on any specific library.

**How it is guaranteed**: `engine/CMakeLists.txt` links only `mgdf::domain`. SDL2, nlohmann, or any external library is not recognized. Any backend header in `engine/` is a bug.

### 3. Backends are optional and replaceable

`mgdf-backend-sdl2` and `mgdf-data-json` are separate packages. A game that does not use SDL2 does not link `mgdf-backend-sdl2`, and the same applies to `mgdf-data-json`.

**Why it matters**: this allows dependencies not to be forced. A CI pipeline can run headless tests (without requiring SDL2). A build tool can parse configuration files with `mgdf-data-json` without pulling in graphics code.

**How it is guaranteed**: each backend is a separate CMake target with its own `find_package`. Link errors appear immediately if you forget to install one of them.

## What "Layered" **Does Not** Mean

Layers **are not** a top-down directory structure imposed from above, but rather a **set of dependency rules** that is enforced continuously. You can reorganize directories however you want; what matters is that:

- `#include` statements flow only from top to bottom.
- `target_link_libraries` references only lower layers.
- Public headers of lower layers do not leak types from higher layers.

## How to Detect a Violation

Run these checks in CI or before each release:

```bash
# 1. The domain cannot include engine, backend, or SDL.
grep -rE '#include.*(<mgdf/engine/|<SDL|<nlohmann)' include/mgdf/domain/ src/domain/

# 2. The engine cannot include any backend.
grep -rE '#include.*(<mgdf/backend/|<mgdf/data/|<SDL|<nlohmann)' include/mgdf/engine/ src/engine/

# 3. No file should include src/ or deeply nested relative paths.
grep -rE '#include "\.\./\.\./' include/ src/
```

If any of these return matches, you have a leak. Fix it before merging the branches when working with multiple branches during development.

## Keeping the Layers Healthy Over Time

The layered structure decays slowly: each individual PR seems reasonable, but 50 PRs later the dependency graph can become much more confusing. To prevent this:

1. **Review PRs against the dependency rule.** A PR that adds `<SDL.h>` to `mgdf::engine` is a red flag, even if it "works locally".
2. **Constantly check CI tests.** The checks shown earlier should fail the build in case of a violation.
3. **Prefer new interfaces over concrete dependencies.** If `mgdf::engine` needs something that the standard library does not provide, add an interface and let a backend implement it.
4. **Document decisions in ADRs.** When relaxing a rule (e.g., "we accept nlohmann in `mgdf::data::json`, but nowhere else"), write an ADR explaining why. Future contributors need the context.

## Summary

| Layer | Depends on | Guarantees |
|-------|-----------|------------|
| `mgdf::domain` | nothing | Portability, testability, reuse |
| `mgdf::engine` | `mgdf::domain` | Backend independence |
| Backends | `mgdf::engine` + external library | Optionality, substitutability |
| Your game | all of the above | Complete freedom |

The discipline of layering is what makes the framework usable outside of a single game. It is what enables MGDF to be a **reusable engine** instead of being a game-specific engine.

## Next

- [Ports & Adapters](../ports-and-adapters/index.md) — how layering enables backend replacement in practice.