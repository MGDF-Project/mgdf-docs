# Custom Backend

MGDF ships with a ready-to-use SDL2 backend repository, but the framework is designed so you can implement your own backend if you want to. This tutorial shows how to create a backend, which ports to implement, and how the engine consumes them.

## Why write a custom backend?

- **Portability**: use MGDF on platforms SDL2 does not support (consoles, WebAssembly, embedded devices).
- **Performance**: replace SDL2 with a more specialized library (bgfx, DirectX, Metal) in a shipping game.
- **Headless testing**: run the game loop in CI without opening a window.

## What you actually need to implement

The engine calls **eight interfaces**, but not all of them are essential when starting a project. A headless backend only needs three of these interfaces.

| Port | Minimum viable | Priority |
|-------|:-------------:|:----------:|
| `IWindow` | ✅ | Required |
| `IRenderer` | ✅ | Required |
| `IPlatformFactory` | ✅ | Required |
| `IFontFactory` / `IFont` | ⚠️ | Only if you render text |
| `ITextureFactory` / `ITexture` | ⚠️ | Only if you render sprites |
| `IMusic` / `ISound` | ⚠️ | Only if you play audio |
| `DataParser` / `DataNode` | ⚠️ | Only if you read configs |
| `ITextureLoader` | ⚠️ | Only if you use `WorldDrawer`-style loaders |

Start with a headless backend (IWindow + IRenderer + IPlatformFactory) and add the rest as needed during your project.

## Step 1 — Project skeleton

```
mgdf-backend-headless/
├── include/mgdf/backend/headless/
│   ├── HeadlessWindow.h
│   ├── HeadlessRenderer.h
│   └── HeadlessPlatformFactory.h
├── src/
│   ├── HeadlessWindow.cpp
│   ├── HeadlessRenderer.cpp
│   └── HeadlessPlatformFactory.cpp
├── tests/                        ← inside the package, not separate
│   ├── CMakeLists.txt
│   └── smoke_test.cpp
├── CMakeLists.txt
└── README.md
```

Each header lives under `include/mgdf/backend/<name>/` so consumers can write:

```cpp
#include <mgdf/backend/headless/HeadlessPlatformFactory.h>
```

Tests live in `tests/`, **inside** the package, mirroring the original Macri Battle Stars project structure. Each package includes its own `tests/` directory with tests specific to that layer.

## Step 2 — Implement `IWindow`

The interface is intentionally thin, containing only the methods needed for the implementation. Check `mgdf/engine/interfaces/IWindow.h` for the exact signature; a typical implementation stores the size, title, and other essential data:

```cpp
// include/mgdf/backend/headless/HeadlessWindow.h
#pragma once

#include <mgdf/engine/interfaces/IWindow.h>

namespace mgdf::backend::headless
{
    class HeadlessWindow : public mgdf::IWindow
    {
    public:
        explicit HeadlessWindow(const mgdf::WindowSettings& settings);

        mgdf::Dimension2D size() const override { return this->currentSize; }
        void resize(mgdf::Dimension2D newSize) override { this->currentSize = newSize; }
        void* nativeHandle() const override { return nullptr; }

    private:
        mgdf::Dimension2D currentSize;
    };
}
```

```cpp
// src/HeadlessWindow.cpp
#include "mgdf/backend/headless/HeadlessWindow.h"

namespace mgdf::backend::headless
{
    HeadlessWindow::HeadlessWindow(const mgdf::WindowSettings& settings) :
        currentSize{ settings.width, settings.height } {}
}
```

## Step 3 — Implement `IRenderer`

The renderer receives a stream of `DrawCommand`s and does *something* with them. For a headless backend, "doing something" can simply mean counting the commands.

```cpp
// include/mgdf/backend/headless/HeadlessRenderer.h
#pragma once

#include <mgdf/engine/interfaces/IRenderer.h>

namespace mgdf::backend::headless
{
    class HeadlessRenderer : public mgdf::IRenderer
    {
    public:
        void draw(const mgdf::DrawCommand& command) override;
        void clear() override;
        void present() override;
        void setViewport(const mgdf::Viewport& viewport) override;
        void setScale(const mgdf::Position& scale) override;

        std::size_t drawCallCount() const { return this->drawCalls; }
        std::size_t lastFrameClears() const { return this->clearCount; }

    private:
        std::size_t drawCalls  = 0;
        std::size_t clearCount = 0;
        mgdf::Viewport viewport{};
        mgdf::Position scale{1.f, 1.f};
    };
}
```

```cpp
// src/HeadlessRenderer.cpp
#include "mgdf/backend/headless/HeadlessRenderer.h"

namespace mgdf::backend::headless
{
    void HeadlessRenderer::draw(const mgdf::DrawCommand&) { ++this->drawCalls; }

    void HeadlessRenderer::clear() { ++this->clearCount; }
    void HeadlessRenderer::present() {}
    void HeadlessRenderer::setViewport(const mgdf::Viewport& v) { this->viewport = v; }
    void HeadlessRenderer::setScale(const mgdf::Position& s) { this->scale = s; }
}
```

> ⚠️ **This is a special case for mocks.** `HeadlessRenderer` overrides `draw()` directly because it does not care about the type of the commands — it only needs to count them. A **real** backend that actually draws does **not** override `draw()`; instead, it uses the handler mechanism described below.

### The pattern for real backends: `registerHandler<T>()`

`IRenderer` already provides the dispatch mechanism. In the base class, `draw()` is implemented as:

```cpp
// inherited — does not need to be overridden
void IRenderer::draw(const mgdf::DrawCommand& command)
{
    auto it = this->handlers.find(command.type());
    if (it != this->handlers.end()) it->second->execute(command);
}
```

Each real backend **implements an `IDrawCommandHandler` for each supported command type** and registers them in the renderer's constructor:

```cpp
// The real renderer — does not override draw() or register handlers
class MyRenderer : public mgdf::IRenderer
{
public:
    void clear() override { /* clear the framebuffer */ }
    void present() override { /* swap the buffers */ }
    void setViewport(const mgdf::Viewport& v) override { /* ... */ }
    void setScale(const mgdf::Position& s) override { /* ... */ }
};

class MyRectangleHandler : public mgdf::IDrawCommandHandler
{
public:
    void execute(const mgdf::DrawCommand& command) override
    {
        const auto& rect = static_cast<const mgdf::DrawRectangleCommand&>(command);
        // draw the rectangle using the backend's graphics API
    }
};

// Composition root: where the factory builds the renderer and decides what it supports.
// To add a new command, add the line HERE — never in MyRenderer.
std::unique_ptr<mgdf::IRenderer>
MyPlatformFactory::createRenderer(mgdf::IWindow&)
{
    auto renderer = std::make_unique<MyRenderer>();

    renderer->registerHandler<mgdf::DrawRectangleCommand>(std::make_unique<MyRectangleHandler>(/* ... */));
    renderer->registerHandler<mgdf::DrawCircleCommand>(std::make_unique<MyCircleHandler>(/* ... */));
    // ... one handler per supported command

    return renderer;
}
```

**Why not an `if-else` on `command.type()` in `draw()`?**

The `Renderer` **does not decide what to draw** — that is the responsibility of `RenderFormats` in the game layer, which produce `DrawCommand`s from components. The `Renderer` only **dispatches** each command it receives to the appropriate logic. An `if-else` on `command.type()` inside the renderer would have three problems:

1. **It couples the renderer to every command type** — adding a new command (e.g., `DrawPolygonCommand`) would require recompiling the renderer.
2. **It duplicates dispatch in every backend** — SDL2, raylib, and headless would reimplement the same switch.
3. **It prevents third-party extensions** — a game that defines its own command cannot add support without editing the framework's renderer.

`registerHandler<T>()` inverts the dependency: the renderer is a **strategy table** populated by the backend. Adding a command means registering a new handler. The base `draw()` never needs to change.

The `static_cast` inside the handler is safe because `registerHandler<T>` guarantees that the handler will only be called for commands of that type.

## Step 4 — Implement `IPlatformFactory`

The factory is the entry point. The engine calls it once at startup, and it
returns concrete implementations:

```cpp
// include/mgdf/backend/headless/HeadlessPlatformFactory.h
#pragma once

#include <mgdf/engine/interfaces/IPlatformFactory.h>

namespace mgdf::backend::headless
{
    class HeadlessPlatformFactory : public mgdf::IPlatformFactory
    {
    public:
        std::unique_ptr<mgdf::IWindow> createWindow(const mgdf::WindowSettings&) override;
        std::unique_ptr<mgdf::IRenderer> createRenderer(mgdf::IWindow&) override;

        // Optional: return nullptr for anything you don't implement yet.
        std::unique_ptr<mgdf::IFontFactory> createFontFactory() override { return nullptr; }
        std::unique_ptr<mgdf::ITextureFactory> createTextureFactory() override { return nullptr; }
        std::unique_ptr<mgdf::IMusic> createMusic(const std::string&) override { return nullptr; }
        std::unique_ptr<mgdf::ISound> createSound(const std::string&) override { return nullptr; }
    };
}
```

```cpp
// src/HeadlessPlatformFactory.cpp
#include "mgdf/backend/headless/HeadlessPlatformFactory.h"
#include "mgdf/backend/headless/HeadlessWindow.h"
#include "mgdf/backend/headless/HeadlessRenderer.h"

namespace mgdf::backend::headless
{
    std::unique_ptr<mgdf::IWindow>
    HeadlessPlatformFactory::createWindow(const mgdf::WindowSettings& settings)
    { return std::make_unique<HeadlessWindow>(settings); }

    std::unique_ptr<mgdf::IRenderer>
    HeadlessPlatformFactory::createRenderer(mgdf::IWindow&)
    { return std::make_unique<HeadlessRenderer>(); }
}
```

Returning `nullptr` for ports you do not implement is valid **as long as the
engine never calls them**. If your scene never renders text, `createFontFactory`
can return `nullptr` forever.

## Step 5 — Wire it into the engine

The engine only sees `IPlatformFactory`, so your game code is identical to the SDL2 case except for the include:

```cpp
#include <mgdf/engine/core/Engine.h>
#include <mgdf/backend/headless/HeadlessPlatformFactory.h>
#include <mgdf/data/json/JsonDataParser.h>

int main()
{
    mgdf::backend::headless::HeadlessPlatformFactory platform;
    mgdf::data::json::JsonDataParser                parser;

    mgdf::WindowSettings settings{
        .width  = 800, .height = 600,
        .title  = "Headless Test"
    };

    mgdf::Engine engine{ platform, parser, settings };
    engine.scenes().push<MyScene>();
    engine.run();
}
```

## Step 6 — CMakeLists.txt

```cmake
cmake_minimum_required(VERSION 3.20)
project(mgdf-backend-headless VERSION 0.1.0 LANGUAGES CXX)

set(CMAKE_CXX_STANDARD 20)
set(CMAKE_CXX_STANDARD_REQUIRED ON)

find_package(mgdf 0.1 REQUIRED)

add_library(mgdf-backend-headless)
add_library(mgdf::backend::headless ALIAS mgdf-backend-headless)

target_sources(mgdf-backend-headless PRIVATE
    src/HeadlessWindow.cpp
    src/HeadlessRenderer.cpp
    src/HeadlessPlatformFactory.cpp
)

target_include_directories(mgdf-backend-headless PUBLIC
    $<BUILD_INTERFACE:${PROJECT_SOURCE_DIR}/include>
)

target_link_libraries(mgdf-backend-headless PUBLIC mgdf::engine)
```

That is the entire backend. No external dependencies, no `find_package(SDL2)`, nothing like that. The idea is for the repository to build with `g++ -std=c++20` alone.

## Step 7 — Test it

Because the backend is trivial, you can test it with a smoke test in the package's own `tests/` directory (`mgdf-backend-headless/tests/smoke_test.cpp`). A typical example:

```cpp
// mgdf-backend-headless/tests/smoke_test.cpp
#include <mgdf/engine/core/Engine.h>
#include <mgdf/backend/headless/HeadlessPlatformFactory.h>
#include <mgdf/data/json/JsonDataParser.h>

#include <catch2/catch_test_macros.hpp>

TEST_CASE("Headless backend runs a scene")
{
    mgdf::backend::headless::HeadlessPlatformFactory platform;
    mgdf::data::json::JsonDataParser                parser;   // test dependency
    mgdf::WindowSettings settings{ .width = 640, .height = 480, .title = "t" };

    mgdf::Engine engine{ platform, parser, settings };
    engine.scenes().push<SmokeScene>();
    engine.runOnce();   // hypothetical: one frame, no loop

    // Nothing crashed — that is the whole assertion.
    REQUIRE(true);
}
```

**Note on test dependencies.** `Engine` requires a `DataParser` (the second constructor argument). For the headless backend smoke test, you have two options: link `mgdf-data-json` as a **test-only** dependency (as in the example above), or implement a `DataParser` stub under `mgdf-backend-headless/tests/support/` to keep the package entirely free of external dependencies, even in tests. The second option is preferable if you want the headless package to remain 100% stdlib-only, including its tests.

If `runOnce()` does not exist yet, `run()` with a scene that exits after one frame works too.

## Why every backend lives in its own package

The architectural criterion is **role**, not **size**:

| Role | Where it lives | Examples |
|-------|-----------|----------|
| **Port** (interface) | `mgdf-core` (`mgdf::engine`) | `IRenderer`, `IWindow` |
| **Adapter** (implementation) | Its own package, `<package>/include/` + `<package>/src/` | `mgdf-backend-sdl2`, `mgdf-backend-headless` |
| **Test double** (mock, stub, fake) | `<package>/tests/support/`, inside the package being tested | `NullRenderer`, `FakePlatformFactory` |
| **Unit test** | `<package>/tests/` | Tests for `Entity`, `World`, `SDLRenderer` |

If you decide to publish it, `mgdf-backend-headless` is a separate package like `mgdf-backend-sdl2` — not a module inside `mgdf-core`. The fact that it depends on nothing beyond the standard library makes it **cheap to install**, not **part of the core**. Zero dependencies is a property of the adapter, not a criterion for where it belongs.

### Adapter vs. test double

This distinction matters:

- An **adapter** (even a headless one) is a **distributable** artifact. Other projects depend on it. It lives in its own package, has its own SemVer, and is explicitly chosen by the consumer.
- A **test double** is an **internal test** artifact. It isolates a package from its external dependencies while unit tests run. It lives under `<package>/tests/support/` — inside the package that uses it — is not distributed, and cannot be imported by consumers.

Maintaining this separation avoids two problems:

1. **Dependency cycle**: if `mgdf-core` depended on `mgdf-backend-headless` for its tests, while the latter depended on `mgdf-core` for the interfaces, there would be a cycle. Test doubles break this cycle because they live inside `mgdf-core` itself, with no external dependency.
2. **Core contract**: consumers expect `mgdf::engine` to contain only interfaces — no implementations. A `HeadlessRenderer` inside the core would break this expectation.

### Tests: inside each package, never a separate package

There is no test package anywhere in the MGDF architecture. `tests/` is always a directory **inside** a package, with subdirectories by module:

```
mgdf-core/
└── tests/
    ├── domain/
    ├── engine/
    └── support/         ← core test doubles

mgdf-backend-sdl2/
└── tests/
    ├── sdl/             ← backend tests
    └── support/         ← SDL backend-specific mocks

mgdf-data-json/
└── tests/
    └── json/            ← JSON parser tests
```

This mirrors the original Macri Battle Stars project (which had a `tests/` directory at the monorepo root with subdirectories by layer), adapted to the package split: each distribution unit carries its own tests, grouped by module within the package. The game (`mgdf-fighters` or similar) will also have its own `tests/`, separate from the framework packages' tests.

### This tutorial is an exercise, not an official package

`mgdf-backend-headless` is **not** part of the initial MGDF release (v0.1.0). The official package list is `mgdf-core`, `mgdf-backend-sdl2`, and `mgdf-data-json`, as documented in [Contributing](../../contributing/index.md) and the [Architecture Overview](../../architecture/overview/index.md).

This tutorial uses headless as an example because it is the simplest possible backend — zero external dependencies, fitting in about 50 lines. If you want to publish it as an official package in the future, it would become a **fourth** repository in the organization, following exactly the same pattern as `mgdf-backend-sdl2`. For now, treat the code below as an exercise you may or may not adopt.

## Checklist

- [ ] All required interfaces (`IWindow`, `IRenderer`, `IPlatformFactory`) implemented
- [ ] Optional interfaces implemented or stubbed with `nullptr`
- [ ] Engine runs with the new backend without changes to engine code
- [ ] No `#include` of `mgdf::domain` or `mgdf::engine` internals — only public headers
- [ ] `find_package(mgdf 0.1 REQUIRED)` in `CMakeLists.txt`
- [ ] Tests in `<package>/tests/` (not a separate package)
- [ ] Documented with a `README.md` explaining supported features

## Summary

| Step | What you write |
|-------|--------------------|
| 1 | Project skeleton (`include/`, `src/`, `tests/`) |
| 2 | `IWindow` (window lifecycle) |
| 3 | `IRenderer` + `IDrawCommandHandler`s registered via `registerHandler<T>()` |
| 4 | `IPlatformFactory` (creates the two above) |
| 5 | Optional ports (fonts, textures, audio, parser) |
| 6 | Wire into `Engine` — one line |
| 7 | CMake target, link `mgdf::engine` |
| 8 | Smoke test in the package's own `tests/` |

Writing a backend takes a few hours for the minimum viable version and a few days for a full-featured one. The reward is portability: your game runs wherever you have a backend.