# First Scene

In [Hello World](../hello-world/index.md) you created a window. Now let's add **state**: your own components, a system that updates them, and a scene that orchestrates both. This is the shortest path to understanding the MGDF ECS.

## The plan

1. Declare two components: `PositionComponent` and `VelocityComponent`.
2. Declare a `MovementSystem` that reads both and updates position.
3. Create a `MovingSquareScene` that registers the components and spawns one entity.
4. Wire it into the `Engine` from the previous tutorial.

## Components

Components in MGDF are plain structs. **The framework does not ship any** — you declare the ones your game needs.

```cpp
// components.h
#pragma once

#include <mgdf/engine/primitives/Position.h>

struct PositionComponent { mgdf::Position value; };

struct VelocityComponent
{
    mgdf::Position value; // units per second
};
```

## System

A system is anything that overrides `mgdf::System::update(UpdateContext&)`.

```cpp
// movement_system.h
#pragma once

#include <mgdf/engine/core/System.h>
#include <mgdf/engine/core/UpdateContext.h>

class MovementSystem : public mgdf::System
{
public:
    void update(mgdf::UpdateContext& ctx) override
    {
        auto& world = ctx.world;
        auto& comp  = world.components();

        auto view = mgdf::View<PositionComponent, VelocityComponent>(comp);
        for (auto [entity, pos, vel] : view)
        {
            pos.value.x += vel.value.x * ctx.deltaTime;
            pos.value.y += vel.value.y * ctx.deltaTime;
            (void)entity;
        }
    }
};
```

## Scene

```cpp
// moving_square_scene.h
#pragma once

#include <mgdf/engine/core/Scene.h>

#include "components.h"
#include "movement_system.h"

class MovingSquareScene : public mgdf::Scene
{
public:
    explicit MovingSquareScene(mgdf::EventBus& bus) : mgdf::Scene(bus) {}

    void init() override
    {
        auto& comp = this->world().components();
        comp.registerComponent<PositionComponent>();
        comp.registerComponent<VelocityComponent>();

        this->addSystem<MovementSystem>();

        auto& entities = this->world().entities();
        auto e = entities.create();
        comp.add<PositionComponent>(e, PositionComponent{ mgdf::Position{100.f, 100.f} });
        comp.add<VelocityComponent>(e, VelocityComponent{ mgdf::Position{50.f, 25.f} });
    }
};
```

## Wiring it up

```cpp
// main.cpp
#include <mgdf/backend/sdl2/SDLPlatformFactory.h>
#include <mgdf/data/json/JsonDataParser.h>
#include <mgdf/engine/core/Engine.h>

#include "moving_square_scene.h"

int main()
{
    mgdf::backend::sdl2::SDLPlatformFactory platform;
    mgdf::data::json::JsonDataParser      parser;

    mgdf::Engine engine{
        platform, parser,
        mgdf::WindowSettings{
            .width = 800, .height = 600,
            .title = "Moving Square"
        }
    };

    engine.scenes().push<MovingSquareScene>();
    engine.run();
}
```

## What you just learned

| Concept | Where it lives |
|---------|----------------|
| Components are plain structs | Your project (`components.h`) |
| Systems are classes with `update()` | Your project (`movement_system.h`) |
| Scenes register components, add systems, spawn entities | Your project |
| ECS runtime, `View`, `World`, `EventBus` | `mgdf::domain` / `mgdf::engine` |

The **only** things MGDF provides here are `World`, `View`, `System`, `Scene`, `Engine`. Everything else belongs to the game developer. That is why `mgdf::domain` stays pure and reusable.

## Next

- [Layered Architecture](../../architecture/layered-design/index.md) — understand why this separation exists.