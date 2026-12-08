# Hello World

This tutorial creates a minimal project that uses `mgdf::engine` with the SDL2
backend. By the end, you will have a window that opens, runs a scene, and
closes on demand — using **only** MGDF abstractions.

## Prerequisites

- CMake ≥ 3.20
- A C++20 compiler
- `mgdf`, `mgdf-backend-sdl2` and `mgdf-data-json` installed
  (see [Installation](installation.md))

## Project layout

```
hello-mgdf/
├── CMakeLists.txt
└── main.cpp
```

## `CMakeLists.txt`

```cmake
cmake_minimum_required(VERSION 3.20)
project(hello-mgdf LANGUAGES CXX)

set(CMAKE_CXX_STANDARD 20)
set(CMAKE_CXX_STANDARD_REQUIRED ON)

find_package(mgdf 0.1 REQUIRED)
find_package(mgdf-backend-sdl2 0.1 REQUIRED)
find_package(mgdf-data-json 0.1 REQUIRED)

add_executable(hello main.cpp)
target_link_libraries(hello PRIVATE
    mgdf::engine
    mgdf::backend::sdl2
    mgdf::data::json
)
```

## `main.cpp`

```cpp
#include <mgdf/engine/core/Engine.h>
#include <mgdf/engine/core/Scene.h>
#include <mgdf/engine/value_objects/WindowSettings.h>

#include <mgdf/backend/sdl2/SDLPlatformFactory.h>
#include <mgdf/data/json/JsonDataParser.h>

#include <iostream>

class HelloScene : public mgdf::Scene
{
public:
    explicit HelloScene(mgdf::EventBus& bus) : mgdf::Scene(bus) {}

    void init() override
    {
        std::cout << "HelloScene initialized\n";
    }

    void update(float deltaTime) override
    {
        mgdf::Scene::update(deltaTime);
        (void)deltaTime;
    }
};

int main()
{
    mgdf::backend::sdl2::SDLPlatformFactory platform;
    mgdf::data::json::JsonDataParser      parser;

    mgdf::WindowSettings settings{
        .width  = 800,
        .height = 600,
        .title  = "Hello MGDF"
    };

    mgdf::Engine engine{ platform, parser, settings };
    engine.scenes().push<HelloScene>();
    engine.run();

    return 0;
}
```

## What happens

1. `SDLPlatformFactory` implements `mgdf::IPlatformFactory` (defined in
   `mgdf::engine`). It knows how to create a window, a renderer, fonts, etc.,
   using SDL2.
2. `JsonDataParser` implements `mgdf::DataParser`. It knows how to parse JSON
   files into `DataNode` trees.
3. `mgdf::Engine` receives **only interfaces**. It does not include any SDL2
   header and does not know what JSON is.
4. When you call `engine.run()`, the engine enters its main loop and drives the
   `HelloScene` via `update(deltaTime)`.

## Why no `#include <SDL.h>`?

Because SDL2 is a detail of the backend. If tomorrow you swap SDL2 for raylib:

```cpp
#include <mgdf/backend/raylib/RaylibPlatformFactory.h>

mgdf::backend::raylib::RaylibPlatformFactory platform;
mgdf::Engine engine{ platform, parser, settings };
```

The rest of the code does not change. This is the **ports-and-adapters**
architecture in practice.

## Next

- [First Scene](first-scene.md) — add your own components and systems.