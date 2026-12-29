# Ports & Adapters

MGDF is built on the **Ports & Adapters** pattern (also known as *hexagonal architecture*). This page explains what the pattern is, how MGDF applies it, and how to implement your own backend.

## What is the Ports & Adapters pattern

A system is composed of a **core** that contains the domain logic and a set of **ports** (interfaces) through which the core communicates with the external world. **Adapters** implement these ports for specific technologies. The core never imports an adapter — it knows only the ports listed below:

| Port | Defined in | Role |
|------|------------|------|
| `IRenderer` | `mgdf::engine` | Clears the screen, presents the frame, sets the viewport and scale, and dispatches each `DrawCommand` to the `IDrawCommandHandler` registered for its type. |
| `IDrawCommandHandler` | `mgdf::engine` | Drawing strategy for a specific type of `DrawCommand`. Each backend registers one handler per supported command. |
| `IWindow` | `mgdf::engine` | Creates and manages the native window |
| `IPlatformFactory` | `mgdf::engine` | Creates the window, renderer, font factory, texture factory, and input adapters |
| `IFontFactory` / `IFont` | `mgdf::engine` | Loads and renders fonts |
| `ITextureFactory` / `ITexture` | `mgdf::engine` | Loads and renders textures |
| `IMusic` / `ISound` | `mgdf::engine` | Plays music and sound effects |
| `DataParser` / `DataNode` | `mgdf::engine` | Parses configuration files into an abstract tree |
| `ITextureLoader` | `mgdf::engine` | Resolves texture paths into `ITexture` instances |

None of these interfaces mention SDL2, nlohmann, or any other external library. They are expressed only with C++ standard library types and MGDF value objects (`Position`, `Rectangle`, `Color`, …).

## The adapters in MGDF

| Adapter package | Implements | Depends on |
|-----------------|------------|------------|
| `mgdf-backend-sdl2` | `IRenderer`, `IWindow`, `IPlatformFactory`, `IFontFactory`, `ITextureFactory`, `IMusic`, `ISound`, `ITextureLoader`, `IDrawCommandHandler` (one for each supported command), and SDL input adapters | `mgdf::engine` + SDL2 |
| `mgdf-data-json` | `DataParser`, `DataNode` | `mgdf::engine` + nlohmann/json |

Adapters are **optional**. A game that renders with SDL2 but reads YAML instead of JSON links `mgdf-backend-sdl2`, not `mgdf-data-json` — and vice versa. A headless simulation links neither one.

## Why this matters in practice

### 1. Swap the backend without touching the game code

This allows the same `Engine`, the same `Scene`, and the same components to run with a different platform:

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

*(These examples are conceptual — in a real game, you choose only one of the two.)*

The `Engine` sees only the `IPlatformFactory` interface and does not know which adapter is plugged in.

### 2. Test headless

A test that exercises the game loop does not need a window. You implement a `HeadlessPlatformFactory` that returns `NullWindow`, `NullRenderer`, and a `NullInputAdapter`, and the loop runs at full speed without SDL2 in the CI environment.

```cpp
// tests/support/HeadlessPlatformFactory.h
class HeadlessPlatformFactory : public mgdf::IPlatformFactory
{
public:
   std::unique_ptr<mgdf::IWindow> createWindow(constmgdf::WindowSettings&) override
   { return std::make_unique<NullWindow>(); }

   std::unique_ptr<mgdf::IRenderer> createRenderer(mgdf::IWindow&) override
   { return std::make_unique<NullRenderer>(); }

   // ...
};
```

### 3. No forced dependencies

If your game only needs `mgdf::domain` (ECS) and `mgdf::data::json` (to parse configuration files), it does not need SDL2 installed. In that case, the binary does not need SDL2 symbols, SDL2 dynamic libraries, or an SDL2 runtime requirement.

## How to implement a new backend

To plug in a new graphics or audio library, simply implement each necessary port. The minimum set is:

1. **`IWindow`**: creates a window with the requested size and title and exposes a way to obtain the native handle (if the backend needs it internally).
2. **`IRenderer`**: implements the four purely virtual methods — `clear()`, `present()`, `setViewport()`, and `setScale()`. For each concrete command defined by MGDF (`DrawRectangleCommand`, `DrawCircleCommand`, `DrawPolygonCommand`, `DrawTextureCommand`, `DrawFontCommand`), implement an `IDrawCommandHandler` and register it with `registerHandler<T>()`.
3. **`IDrawCommandHandler`**: the interface has a single purely virtual method, `execute(const DrawCommand&)`. You normally implement one class per command type supported by the backend.
4. **`IPlatformFactory`**: creates the window, renderer, font factory, texture factory, input adapters, and system adapter.
5. **Input adapters**: translate native events (keyboard, mouse, gamepad) into `DigitalInputEvent`, `AnalogInputEvent`, `WindowResizedEvent`, etc., and publish them on the `EventBus`.

A real backend looks like this:

```cpp
class MyRenderer : public mgdf::IRenderer
{
public:
   MyRenderer()
   {
      this->registerHandler<mgdf::DrawRectangleCommand>(
         std::make_unique<MyRectangleHandler>(/* ... */));
      this->registerHandler<mgdf::DrawCircleCommand>(
         std::make_unique<MyCircleHandler>(/* ... */));
      // ... one handler for each supported command
   }

   void clear() override { /* clears the framebuffer */ }
   void present() override { /* swaps the buffers */ }
   void setViewport(const mgdf::Viewport& v) override { /* ... */ }
   void setScale(const mgdf::Position& s) override { /* ... */ }
};

class MyRectangleHandler : public mgdf::IDrawCommandHandler
{
public:
   void execute(const mgdf::DrawCommand& command) override
   {
      const auto& rect = static_cast<const mgdf::DrawRectangleCommand&>(command);
      // draws the rectangle using the backend graphics API
   }
};
```

The important point: `draw()` **does not** appear in the backend implementation. It is inherited from `IRenderer` and only consults the handler map to dispatch the correct command. If the backend wants to support a new command type, it registers a new handler — it does not override `draw()`.

After all ports are implemented, a game can link its custom backend instead of SDL2 without affecting the engine.

## How to detect a broken port

A port that mentions an external library has broken its contract. For example, if `IRenderer` ever includes `<SDL.h>`, the abstraction is violated. The enforcement rule from the [Layered Design](../layered-design/index.md) page applies: `mgdf::engine` must compile with `g++ -std=c++20` on its own.

## Summary

| Term | Meaning in MGDF |
|------|-----------------|
| **Core** | `mgdf::domain` + `mgdf::engine` |
| **Port** | A pure interface in `mgdf::engine` (`IRenderer`, `IWindow`, …) |
| **Adapter** | An implementation in a separate package (`mgdf-backend-sdl2`, `mgdf-data-json`) |
| **Application (your game)** | The consumer, which imports the core and chooses its adapters |

Ports & Adapters is what makes MGDF a framework whose core is independent of any tool, library, or platform, while also providing standardized tools to make the work easier for beginner developers or for developers who simply want to focus on the rules specific to their game.

## Next

- [ECS Explained](../ecs-explained/index.md) — the design pattern at the heart of `mgdf::domain`.
