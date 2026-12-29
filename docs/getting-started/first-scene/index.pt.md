# Primeira Cena

No [Hello World](../hello-world/index.md) você criou uma janela simples. Agora vamos adicionar um **estado**: seus próprios componentes, um sistema que os atualiza e uma cena que orquestra os dois. É o caminho mais curto para entender o ECS do MGDF.

## O que será feito

1. Declarar dois componentes: `PositionComponent` e `VelocityComponent`.
2. Declarar um `MovementSystem` que lê os dois e atualiza a posição.
3. Criar uma `MovingSquareScene` que registra os componentes e instancia uma entidade.
4. Plugar tudo no `Engine` do tutorial anterior.

## Componentes

Componentes no MGDF são structs simples. **O framework não fornece nenhum** — você declara os que o seu jogo precisa.

```cpp
// components.h
#pragma once

#include <mgdf/engine/primitives/Position.h>

struct PositionComponent { mgdf::Position value; };

struct VelocityComponent
{
    mgdf::Position value; // unidades por segundo
};
```

## Sistema

Um sistema é qualquer classe que sobrescreve `mgdf::System::update(UpdateContext&)`.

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

## Cena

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

## Colando tudo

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

## O que você acabou de aprender

| Conceito | Onde fica |
|----------|-----------|
| Componentes são structs simples | Seu projeto (`components.h`) |
| Sistemas são classes com `update()` | Seu projeto (`movement_system.h`) |
| Cenas registram componentes, adicionam sistemas, instanciam entidades | Seu projeto |
| Runtime ECS, `View`, `World`, `EventBus` | `mgdf::domain` / `mgdf::engine` |

As **únicas** coisas que o MGDF fornece aqui são `World`, `View`, `System`, `Scene`, `Engine`. Todo o resto pertence ao desenvolvedor do jogo. É por isso que `mgdf::domain` permanece puro e reutilizável.

## Próximo

- [Arquitetura em Camadas](../../architecture/layered-design/index.md) — entenda por que essa separação existe.