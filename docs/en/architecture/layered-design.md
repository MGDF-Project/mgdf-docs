# Layered Design

This page explains **why** MGDF is structured in layers, what each layer
guarantees, and how to keep the structure healthy as the framework and games
evolve.

## The problem layers solve

Without layers, a game codebase tends to become a *big ball of mud*: the
rendering code knows about game rules, the game rules know about the file
system, the file system knows about the window, and so on. Changing one thing
breaks three others.

Layers fix this by imposing a **directional dependency**: each layer only
knows the layers below it. That means:

- You can replace a layer without touching the ones above.
- You can test a layer in isolation (no need to open a window to test ECS).
- You can reason about a layer without loading the whole project in your head.

## The three guarantees

### 1. `mgdf::domain` is portable

The `domain` layer compiles with a bare C++20 toolchain. No SDL2, no
nlohmann, no OpenGL, no file system, no threads. It compiles on Linux, Windows,
macOS, and even freestanding environments like game consoles or WebAssembly.

**Why it matters**: you can prototype an ECS-based simulation in a
`g++ -std=c++20 main.cpp` one-liner. You can share it as an educational
library. You can unit-test it at full speed.

**How it is enforced**: `domain/CMakeLists.txt` has no `target_link_libraries`
calls besides standard library headers. There is no way to sneak in a
dependency without breaking the build.

### 2. `mgdf::engine` is backend-agnostic

The `engine` layer defines the **ports** (interfaces) — `IRenderer`,
`IWindow`, `IPlatformFactory`, `DataParser`, `IFont`, `ITexture` — and drives
the game loop without knowing which backend is plugged in.

**Why it matters**: the same engine works with SDL2, raylib, GLFW, or a
headless mock. Your game logic does not depend on any specific library.

**How it is enforced**: `engine/CMakeLists.txt` links only `mgdf::domain`. It
never links SDL2 or nlohmann. Any backend header in `engine/` is a bug.

### 3. Backends are optional and swappable

`mgdf-backend-sdl2` and `mgdf-data-json` are separate packages. A game that
does not use SDL2 does not link it. A game that prefers YAML over JSON does not
link `mgdf-data-json`.

**Why it matters**: no forced dependencies. A CI pipeline can run tests
headless (no SDL2 needed). A build tool can parse config files with
`mgdf-data-json` without pulling in graphics code.

**How it is enforced**: each backend is a separate CMake target with its own
`find_package` entry. Link errors appear immediately if you forgot to install
one of them.

## What "layered" does **not** mean

Layers are **not** a directory structure you impose from above. They are a
**set of rules about dependencies** that you enforce continuously. You can
reorganize directories however you want; what matters is that:

- `#include` statements flow downward only.
- `target_link_libraries` references only lower layers.
- Public headers of lower layers do not leak types from higher layers.

## How to spot a violation

Run these checks in CI, or before each release:

```bash
# 1. Domain must not include engine, backend, or SDL.
grep -rE '#include.*(<mgdf/engine/|<SDL|<nlohmann)' include/mgdf/domain/ src/domain/

# 2. Engine must not include any backend.
grep -rE '#include.*(<mgdf/backend/|<mgdf/data/|<SDL|<nlohmann)' include/mgdf/engine/ src/engine/

# 3. No file should include src/ or relative paths going up too far.
grep -rE '#include "\.\./\.\./' include/ src/
```

If any of these return matches, you have a leak. Fix it before merging.

## Keeping layers healthy over time

Layering decays slowly: each individual PR seems reasonable, but 50 PRs later
the dependency graph is a mess. To prevent this:

1. **Review PRs against the dependency rule.** A PR that adds `<SDL.h>` to
   `mgdf::engine` is a red flag, even if "it works locally".
2. **Keep the CI checks above alive.** They should fail the build on
   violation.
3. **Prefer new interfaces over new concrete dependencies.** If `mgdf::engine`
   needs something the standard library does not offer, add an interface (a
   port) and let a backend implement it.
4. **Document decisions as ADRs.** When you relax a rule (e.g., "we accept
   nlohmann in `mgdf::data::json`, but nowhere else"), write an ADR explaining
   why. Future contributors need the context.

## Summary

| Layer | Depends on | Guarantees |
|-------|-----------|------------|
| `mgdf::domain` | nothing | Portability, testability, reuse |
| `mgdf::engine` | `mgdf::domain` | Backend independence |
| Backends | `mgdf::engine` + external lib | Optional, swappable |
| Your game | all of the above | Full freedom |

The discipline of layering is what makes the framework usable outside of a
single game. Without it, MGDF would just be "Macri Battle Stars, extracted".
With it, MGDF is a **reusable engine**.

## Next

- [Ports & adapters](ports-and-adapters.md) — how the layering enables backend
  swapping in practice.