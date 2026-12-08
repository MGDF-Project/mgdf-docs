# Overview

MGDF is a **layered framework**. Each layer has a single responsibility and
depends only on the layers below it. This page gives you the map before you
read the details.

## The three layers

```
┌─────────────────────────────────────────────────────────┐
│  Your game                                              │
│  (components, systems, scenes, assets)                  │
└──────────────────────┬──────────────────────────────────┘
                       │ depends on
                       ▼
┌─────────────────────────────────────────────────────────┐
│  mgdf::backend::sdl2          mgdf::data::json          │
│  (IRenderer, IWindow, …)      (DataParser impl.)        │
└──────────────────────┬──────────────────────────────────┘
                       │ depends on
                       ▼
┌─────────────────────────────────────────────────────────┐
│  mgdf::engine                                           │
│  (Engine, Scene, System, EventBus, IRenderer,           │
│   IWindow, IPlatformFactory, DataParser, primitives)    │
└──────────────────────┬──────────────────────────────────┘
                       │ depends on
                       ▼
┌─────────────────────────────────────────────────────────┐
│  mgdf::domain                                           │
│  (Entity, ComponentManager, World, View, Logger)        │
│                                                         │
│  C++ standard library only. No SDL. No JSON.            │
│  No game concepts. No Position. No Color.               │
└─────────────────────────────────────────────────────────┘
```

## What each layer contains

### `mgdf::domain`

The **ECS runtime**. Entities are IDs; components live in storages; `World`
aggregates them; `View<Ts...>` iterates efficiently. Nothing else.

It knows nothing about rendering, input, files, or even `float`. You could use
it to model a financial simulation, a particle system, or a network graph. That
is the point: **purity guarantees reuse**.

### `mgdf::engine`

The **machinery of a 2D game loop**: scenes, systems, event bus, input,
render queue, draw commands, value objects (`Position`, `Color`, `Rectangle`,
`Camera2D`), and **interfaces** (`IRenderer`, `IWindow`, `IPlatformFactory`,
`DataParser`, `IFont`, `ITexture`, …).

The engine **defines contracts**. It does not know how to open a window or how
to parse a file. That is delegated to the backends.

### `mgdf::backend::sdl2` and `mgdf::data::json`

**Implementations** of the engine's interfaces, using external libraries
(SDL2 and nlohmann/json respectively). These are **optional packages** — you
link only the ones your game needs.

A headless server would use `mgdf::engine` with a custom `IHeadlessPlatform`
and `mgdf::data::json`, never touching SDL2. A tool that generates assets
would use only `mgdf::data::json` and `mgdf::domain`. A full 2D game uses all
four packages.

## What belongs to your game

Everything that is **specific to your game**:

- **Components** — `HealthComponent`, `SpriteComponent`, `HitboxComponent`,
  `InventoryComponent`, or whatever your game needs.
- **Value objects** — `CharacterDefinition`, `RoundPhase`, `SkillTree`, etc.
- **Systems** — physics for *your* game, damage rules, AI, dialogue, etc.
- **Render formats** — how your components translate into draw commands.
- **Loaders** — how your JSON files turn into entities.
- **Scenes** — the concrete game states (`MainMenuScene`, `Level1Scene`, …).
- **Assets** — sprites, sounds, fonts, map files.

If a piece of code would only make sense inside **your** game, it belongs to
your game — not to MGDF.

## The dependency rule

> **A layer may depend on layers below it. Never the other way around.**

| From | Can depend on |
|------|---------------|
| `mgdf::domain` | nothing (standard library only) |
| `mgdf::engine` | `mgdf::domain` |
| `mgdf::backend::sdl2` | `mgdf::engine`, SDL2 |
| `mgdf::data::json` | `mgdf::engine`, nlohmann/json |
| Your game | any of the above, plus whatever else you like |

Violations are easy to spot: if `mgdf::domain` ever `#include`s `<SDL.h>`, or
`mgdf::engine` ever includes a backend header, the architecture has decayed.

## Where to go next

- [Layered design](layered-design.md) — the *why* behind this structure.
- [Ports & adapters](ports-and-adapters.md) — how to plug a new backend.
- [ECS explained](ecs-explained.md) — the ECS model that `mgdf::domain` implements.