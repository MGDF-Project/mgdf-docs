# Custom Backend

MGDF ships with an SDL2 backend, but the framework is designed so you can
implement your own. This tutorial walks through creating a backend from
scratch — you will see exactly which ports to implement and how the engine
consumes them.

## Why write a custom backend?

- **Portability**: use MGDF on a platform SDL2 does not support (consoles,
  WebAssembly, embedded devices).
- **Performance**: replace SDL2 with a more specialized library (bgfx,
  DirectX, Metal) for a shipping game.
- **Headless testing**: run the game loop in CI without opening a window.

## What you actually need to implement

The engine calls into **eight interfaces**. You do not need all of them on day
one — a headless backend only needs three.

| Port | Minimum viable | Priority |
|------|:--------------:|:--------:|
| `IWindow` | ✅ | Required |
| `IRenderer` | ✅ | Required |
| `IPlatformFactory` | ✅ | Required |
| `IFontFactory` / `IFont` | ⚠️ | Only if you render text |
| `ITextureFactory` / `ITexture` | ⚠️ | Only if you render sprites |
| `IMusic` / `ISound` | ⚠️ | Only if you play audio |
| `DataParser` / `DataNode` | ⚠️ | Only if you read configs |
| `ITextureLoader` | ⚠️ | Only if you use `WorldDrawer`-style loaders |

Start with a headless backend (IWindow + IRenderer + IPlatformFactory). Add the
rest when you need them.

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
├── CMakeLists.txt
└── README.md
```

Each header lives under `include/mgdf/backend/<name>/` so consumers can write:

```cpp
#include <mgdf/backend/headless/HeadlessPlatformFactory.h>
```

## Step 2 — Implement `IWindow`

The interface is intentionally thin. Check `mgdf/engine/interfaces/IWindow.h`
for the exact signature; a typical implementation stores the size and title:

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
    HeadlessWindow::HeadlessWindow(const mgdf::WindowSettings& settings)
        : currentSize{ settings.width, settings.height }
    {}
}
```

## Step 3 — Implement `IRenderer`

The renderer receives a stream of `DrawCommand`s and does *something* with
them. For a headless backend, "does something" can be "counts commands":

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
    void HeadlessRenderer::draw(const mgdf::DrawCommand&)
    {
        ++this->drawCalls;
    }

    void HeadlessRenderer::clear()      { ++this->clearCount; }
    void HeadlessRenderer::present()    {}
    void HeadlessRenderer::setViewport(const mgdf::Viewport& v) { this->viewport = v; }
    void HeadlessRenderer::setScale(const mgdf::Position& s)    { this->scale    = s; }
}
```

A real backend would switch on `command.type()` and cast to the concrete
command (`DrawRectangleCommand`, `DrawCircleCommand`, …). SDL2's
`registerHandler<T>()` pattern is a good reference:

```cpp
// Real backend sketch (SDL2-like)
void MyRenderer::draw(const mgdf::DrawCommand& command)
{
    if (command.type() == typeid(mgdf::DrawRectangleCommand))
    {
        const auto& rect = static_cast<const mgdf::DrawRectangleCommand&>(command);
        // draw rect...
    }
    else if (command.type() == typeid(mgdf::DrawCircleCommand))
    {
        // ...
    }
}
```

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
        std::unique_ptr<mgdf::IWindow>   createWindow(const mgdf::WindowSettings&) override;
        std::unique_ptr<mgdf::IRenderer> createRenderer(mgdf::IWindow&) override;

        // Optional: return nullptr for anything you don't implement yet.
        std::unique_ptr<mgdf::IFontFactory>    createFontFactory()    override { return nullptr; }
        std::unique_ptr<mgdf::ITextureFactory> createTextureFactory() override { return nullptr; }
        std::unique_ptr<mgdf::IMusic>          createMusic(const std::string&) override { return nullptr; }
        std::unique_ptr<mgdf::ISound>          createSound(const std::string&) override { return nullptr; }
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
    {
        return std::make_unique<HeadlessWindow>(settings);
    }

    std::unique_ptr<mgdf::IRenderer>
    HeadlessPlatformFactory::createRenderer(mgdf::IWindow&)
    {
        return std::make_unique<HeadlessRenderer>();
    }
}
```

Returning `nullptr` for ports you do not implement is valid **as long as the
engine never calls them**. If your scene never renders text, `createFontFactory`
can return `nullptr` forever.

## Step 5 — Wire it into the engine

The engine only sees `IPlatformFactory`, so your game code looks identical to
the SDL2 case except for the include:

```cpp
#include <mgdf/engine/core/Engine.h>
#include <mgdf/backend/headless/HeadlessPlatformFactory.h>

int main()
{
    mgdf::backend::headless::HeadlessPlatformFactory platform;
    mgdf::data::json::JsonDataParser              parser;

    mgdf::WindowSettings settings{
        .width  = 800,
        .height = 600,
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

That is the whole backend. No external dependency, no `find_package(SDL2)`,
nothing. It compiles with `g++ -std=c++20` alone.

## Step 7 — Test it

Because the backend is trivial, you can test it with the engine's own tests.
A typical smoke test:

```cpp
TEST_CASE("Headless backend runs a scene")
{
    mgdf::backend::headless::HeadlessPlatformFactory platform;
    mgdf::backend::sdl2::JsonDataParser              parser;   // if JSON is available
    mgdf::WindowSettings settings{ .width = 640, .height = 480, .title = "t" };

    mgdf::Engine engine{ platform, parser, settings };
    engine.scenes().push<SmokeScene>();
    engine.runOnce();   // hypothetical: one frame, no loop

    // nothing crashes — that is the whole assertion
    REQUIRE(true);
}
```

If `runOnce()` does not exist yet, `run()` with a scene that exits after one
frame works too.

## When to make it a separate repo

A backend that depends on an external library (SDL2, raylib, OpenGL) should
be its own package — see [`mgdf-backend-sdl2`](https://github.com/MGDF-Project/mgdf-backend-sdl2).
A backend with **no external dependency** (headless, terminal, ASCII) can live
inside `mgdf-core` as `mgdf::backend::headless` since it does not violate the
layer rule (it uses only the standard library).

The decision rests on one question: **does the backend pull any dependency
that `mgdf-core` does not already have?** If yes → separate package. If no →
can live in core.

## Checklist

- [ ] All required interfaces (`IWindow`, `IRenderer`, `IPlatformFactory`)
      implemented
- [ ] Optional interfaces implemented or stubbed with `nullptr`
- [ ] Engine runs with the new backend without changes to engine code
- [ ] No `#include` of `mgdf::domain` or `mgdf::engine` internals — only
      public headers
- [ ] `find_package(mgdf 0.1 REQUIRED)` in `CMakeLists.txt`
- [ ] Documented with a `README.md` explaining supported features

## Summary

| Step | What you write |
|------|----------------|
| 1 | `IWindow` (window lifecycle) |
| 2 | `IRenderer` (draw command dispatch) |
| 3 | `IPlatformFactory` (creates the two above) |
| 4 | Optional ports (fonts, textures, audio, parser) |
| 5 | Wire into `Engine` — one line |
| 6 | CMake target, link `mgdf::engine` |
| 7 | Test with the headless mock |

Writing a backend takes a few hours for the minimum viable version and a few
days for a full-featured one. The reward is portability: your game runs
wherever you have a backend.