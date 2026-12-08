# Ports & Adapters

MGDF is built on the **Ports & Adapters** pattern (also known as *hexagonal
architecture*), originally described by Alistair Cockburn. This page explains
what the pattern is, how MGDF applies it, and how to plug your own backend.

## The pattern in one paragraph

A system is composed of a **core** that contains the domain logic, and a set of
**ports** (interfaces) through which the core communicates with the outside
world. **Adapters** implement those ports for specific technologies. The core
never imports an adapter — it only knows the ports.

```
     ┌─────────────────────────────────────────┐
     │             Core (MGDF)                 │
     │                                         │
     │   Engine   Scenes   Systems   EventBus  │
     │      │                                  │
     │      ├── IRenderer ◄──── Port           │
     │      ├── IWindow   ◄──── Port           │
     │      ├── IPlatformFactory ◄── Port      │
     │      └── DataParser ◄──── Port          │
     └─────────────────────────────────────────┘
              ▲                ▲
              │ implements     │ implements
              │                │
     ┌────────┴──────┐  ┌──────┴─────────┐
     │ SDL2 adapter  │  │ JSON adapter   │
     │ (mgdf-backend │  │ (mgdf-data-    │
     │  -sdl2)       │  │  json)         │
     └───────────────┘  └────────────────┘
```

## The ports in MGDF

| Port | Defined in | Role |
|------|-----------|------|
| `IRenderer` | `mgdf::engine` | Draws a `DrawCommand`, clears the screen, sets viewport and scale |
| `IWindow` | `mgdf::engine` | Creates and manages the native window |
| `IPlatformFactory` | `mgdf::engine` | Creates the window, renderer, input adapters, system adapter |
| `IFontFactory` / `IFont` | `mgdf::engine` | Loads and renders fonts |
| `ITextureFactory` / `ITexture` | `mgdf::engine` | Loads and renders textures |
| `IMusic` / `ISound` | `mgdf::engine` | Plays music and sound effects |
| `DataParser` / `DataNode` | `mgdf::engine` | Parses configuration files into an abstract tree |
| `ITextureLoader` | `mgdf::engine` | Resolves texture paths into `ITexture` instances |

None of these interfaces mention SDL2, JSON, OpenGL, or any other external
library. They are expressed using only C++ standard types and MGDF primitives
(`Position`, `Rectangle`, `Color`, …).

## The adapters in MGDF

| Adapter package | Implements | Depends on |
|----------------|-----------|------------|
| `mgdf-backend-sdl2` | `IRenderer`, `IWindow`, `IPlatformFactory`, `IFontFactory`, `ITextureFactory`, `IMusic`, `ISound`, `ITextureLoader`, plus SDL input adapters | `mgdf::engine` + SDL2 |
| `mgdf-data-json` | `DataParser`, `DataNode` | `mgdf::engine` + nlohmann/json |

Adapters are **optional**. A game that renders with SDL2 but reads YAML
instead of JSON links `mgdf-backend-sdl2` but not `mgdf-data-json` — and
vice versa. A headless simulation links neither.

## Why it matters in practice

### 1. Swap the backend without touching game code

The same `Engine`, the same `Scene`, the same components, but a different
platform:

```cpp
// With SDL2
#include <mgdf/backend/sdl2/SDLPlatformFactory.h>
mgdf::backend::sdl2::SDLPlatformFactory platform;

// With raylib (hypothetical future backend)
#include <mgdf/backend/raylib/RaylibPlatformFactory.h>
mgdf::backend::raylib::RaylibPlatformFactory platform;

// Same line, same engine
mgdf::Engine engine{ platform, parser, settings };
```

The `Engine` only sees `IPlatformFactory`. It does not know which adapter is
plugged in.

### 2. Test headless

A test that exercises the game loop does not need a window. You implement a
`HeadlessPlatformFactory` that returns a `NullWindow`, `NullRenderer` and a
`NullInputAdapter`, and the loop runs at full speed with no SDL2 in the CI
environment.

```cpp
// tests/support/HeadlessPlatformFactory.h
class HeadlessPlatformFactory : public mgdf::IPlatformFactory
{
public:
    std::unique_ptr<mgdf::IWindow> createWindow(const mgdf::WindowSettings&) override
    { return std::make_unique<NullWindow>(); }

    std::unique_ptr<mgdf::IRenderer> createRenderer(mgdf::IWindow&) override
    { return std::make_unique<NullRenderer>(); }

    // ...
};
```

### 3. No forced dependencies

If your game only needs `mgdf::domain` (ECS) plus `mgdf::data::json` (to parse
config files), it does not need SDL2 installed at all. The binary has no SDL2
symbols, no SDL2 dynamic libraries, no runtime SDL2 requirement.

## How to implement a new backend

To plug a new graphics/audio library, implement each port. The minimum set:

1. **`IWindow`**: creates a window with the requested size and title, exposes
   a way to get the native handle (if the backend needs it internally).
2. **`IRenderer`**: implements `draw(const DrawCommand&)` for every concrete
   command MGDF defines (`DrawRectangleCommand`, `DrawCircleCommand`,
   `DrawPolygonCommand`, `DrawTextureCommand`, `DrawFontCommand`), plus
   `clear()`, `setViewport()`, `setScale()`.
3. **`IPlatformFactory`**: creates the window, the renderer, the font factory,
   the texture factory, the input adapters, and the system adapter.
4. **Input adapters**: translate native events (keyboard, mouse, gamepad) into
   MGDF's `DigitalInputEvent`, `AnalogInputEvent`, `WindowResizedEvent`, etc.,
   and publish them on the `EventBus`.

Once all ports are implemented, a game can link your backend instead of SDL2
and the engine will not notice the difference.

## How to spot a broken port

A port that mentions an external library has broken its contract. If
`IRenderer` ever `#include`s `<SDL.h>`, the abstraction is gone. The
enforcement rule from the [Layered Design](layered-design.md) page applies:
`mgdf::engine` must compile with `g++ -std=c++20` alone.

## Summary

| Term | Meaning in MGDF |
|------|-----------------|
| **Core** | `mgdf::domain` + `mgdf::engine` |
| **Port** | A pure interface in `mgdf::engine` (`IRenderer`, `IWindow`, …) |
| **Adapter** | An implementation in a separate package (`mgdf-backend-sdl2`, `mgdf-data-json`) |
| **Player** | Your game, which imports core and picks its adapters |

Ports & adapters is what makes MGDF **not** just "an extracted fighting game".
It is a framework whose core is independent of any tool, library, or platform.

## Next

- [ECS Explained](ecs-explained.md) — the design pattern at the heart of
  `mgdf::domain`.