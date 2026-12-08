# Hello World

Este tutorial cria um projeto mínimo que usa `mgdf::engine` com o backend SDL2.
Ao final, você terá uma janela que abre, roda uma cena e fecha sob demanda —
usando **somente** abstrações do MGDF.

## Pré-requisitos

- CMake ≥ 3.20
- Compilador C++20
- `mgdf`, `mgdf-backend-sdl2` e `mgdf-data-json` instalados
  (veja [Instalação](installation.md))

## Estrutura do projeto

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
        std::cout << "HelloScene inicializada\n";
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

## O que acontece

1. `SDLPlatformFactory` implementa `mgdf::IPlatformFactory` (definida em
   `mgdf::engine`). Ela sabe criar janela, renderer, fontes, etc., usando SDL2.
2. `JsonDataParser` implementa `mgdf::DataParser`. Sabe transformar arquivos JSON
   em árvores de `DataNode`.
3. `mgdf::Engine` recebe **apenas interfaces**. Não inclui nenhum header da SDL2
   e não sabe o que é JSON.
4. Ao chamar `engine.run()`, a engine entra no loop principal e conduz a
   `HelloScene` via `update(deltaTime)`.

## Por que não `#include <SDL.h>`?

Porque SDL2 é detalhe do backend. Se amanhã você trocar SDL2 por raylib:

```cpp
#include <mgdf/backend/raylib/RaylibPlatformFactory.h>

mgdf::backend::raylib::RaylibPlatformFactory platform;
mgdf::Engine engine{ platform, parser, settings };
```

O resto do código não muda. Essa é a arquitetura **ports-and-adapters** na
prática.

## Próximo

- [Primeira Cena](first-scene.md) — crie seus próprios componentes e sistemas.