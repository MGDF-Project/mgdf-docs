# Overview

MGDF is a **layered framework**. Each layer has a single responsibility and depends only on the layers below it. This page provides a map of the dependencies before describing each layer in detail.

## The three layers

<img src="../assets/images/architecture-layers.svg"
    alt="MGDF layered architecture: game → backends → engine → domain"
    style="width: 80%; height: auto;">

## What each layer contains

### `mgdf::domain`

The **ECS runtime**. Entities are IDs; components live in storages; `World` brings everything together; `View<Ts...>` iterates efficiently. It is a cohesive structure that uses templates to support implementation in higher layers. It knows nothing about rendering, input, or files. The purpose of this layer is to provide reusable resources even for production software, not only for video games.

### `mgdf::engine`

The **machinery of a 2D game loop**: scenes, systems, event bus, input, render queue, draw commands, and **interfaces** (`IRenderer`, `IWindow`, `IPlatformFactory`, `DataParser`, `IFont`, `ITexture`, …).

The engine also provides the small types used throughout the API, organized into two submodules:

- **`mgdf::engine::primitives`** — `Position`, `Dimension2D`, `Rectangle`, `Circle`, `AABB`, `Polygon`, `Corners`, `Color`. Trivial structs with no dependencies beyond the standard library.
- **`mgdf::engine::value_objects`** — `Viewport`, `RenderContext`, `Camera2D`, `WindowSettings`. Engine-scoped objects with more structure.

The engine **defines contracts** and delegates fulfilling them to the backend.

### `mgdf::backend::sdl2` and `mgdf::data::json`

The **default implementations** of the engine interfaces use the external SDL2 and nlohmann/json libraries, respectively. These are **optional packages** — you can create your own packages using other external dependencies or solutions based on the C++ standard library. A headless server would use `mgdf::engine` with a custom `IPlatform` and `mgdf::data::json`, without touching SDL2.

## What belongs to your game

Everything that is **specific to your game**:

- **Components** — `HealthComponent`, `SpriteComponent`, `HitboxComponent`,
  `InventoryComponent`, or whatever your game needs.
- **Value objects** — `CharacterDefinition`, `RoundPhase`, `SkillTree`, etc.
- **Systems** — *your* game's physics, damage rules, AI, dialogue, etc.
- **Render formats** — how your components translate into draw commands.
- **Loaders** — how your JSON files become entities.
- **Scenes** — the concrete game states (`MainMenuScene`, `Level1Scene`, …).
- **Assets** — sprites, sounds, fonts, map files.

If a piece of code only makes sense inside **your** game, it belongs to your game — not to MGDF.

## The dependency rule

> **A layer may depend on the layers below it. Never the other way around.**

| From | Can depend on |
|------|---------------|
| `mgdf::domain` | nothing (C++ standard library only) |
| `mgdf::engine` | `mgdf::domain` |
| `mgdf::backend::sdl2` | `mgdf::engine`, SDL2 |
| `mgdf::data::json` | `mgdf::engine`, nlohmann/json |
| Your game | any of the above, plus whatever you want |

Violations are easy to detect: if `mgdf::domain` ever includes
`<SDL.h>`, or `mgdf::engine` includes a backend header, the architecture
has degraded.

## Where to go next

- [Layered Design](layered-design.md) — the *why* behind this structure.
- [Ports & Adapters](ports-and-adapters.md) — how to plug in a new backend.
- [ECS Explained](ecs-explained.md) — the ECS model implemented by `mgdf::domain`.
