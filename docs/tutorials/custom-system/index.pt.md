# Sistemas Personalizados

Sistemas são o lado de **comportamento** do ECS. No MGDF, um sistema é qualquer classe herdeira de `mgdf::System` e que sobrescreve `update(UpdateContext&)`. Este tutorial mostra como projetar sistemas focados, testáveis e livres de estado oculto.

## Regras para um bom sistema

1. **Uma tarefa**: `MovementSystem` move, `DamageSystem` aplica dano. Nunca os dois.
2. **Sem estado (ou minimamente stateful)**: se o sistema mantém um timer por entidade, isso deve estar num componente, não num membro do sistema.
3. **Determinístico**: dada a mesma entrada, produz a mesma saída. Evite ler estado global.
4. **Iteração rápida**: use `View` e toque apenas o que precisa.
5. **Classe simples**: sem herança além de `mgdf::System`.

## Um sistema mínimo

```cpp
// systems/movement_system.h
#pragma once

#include <mgdf/engine/core/System.h>
#include <mgdf/engine/core/UpdateContext.h>

#include "components/position_component.h"
#include "components/velocity_component.h"

class MovementSystem : public mgdf::System
{
public:
    void update(mgdf::UpdateContext& ctx) override
    {
        auto view = mgdf::View<PositionComponent, VelocityComponent>(ctx.world.components());
        for (auto [entity, pos, vel] : view)
        {
            pos.value.x += vel.value.x * ctx.deltaTime;
            pos.value.y += vel.value.y * ctx.deltaTime;
            (void)entity;
        }
    }
};
```

É só isso. O `(void)entity;` silencia o aviso `-Wunused-variable` quando o ID da entidade não é usado. Alguns projetos preferem `for (auto [_, pos, vel] : view)`. Considere os componentes utilizados caso muitos deles sejam silenciados.

## Registrando um sistema

Sistemas vivem no `SystemManager` da cena que os possui:

```cpp
void MyScene::init()
{
    // registre componentes primeiro
    auto& comp = this->world().components();
    comp.registerComponent<PositionComponent>();
    comp.registerComponent<VelocityComponent>();

    // então adicione sistemas na ordem de execução
    this->addSystem<MovementSystem>();
    this->addSystem<GravitySystem>();
    this->addSystem<CollisionSystem>();
}
```

A ordem em que você chama `addSystem<T>()` é a ordem em que `update()` será chamado a cada frame. Isso importa para física: gravidade deve rodar antes da colisão, colisão antes de renderização, e assim por diante. Considere a ordem de execução da cena com cuidado antes de defini-la; **reavalie a ordem dos sistemas sempre que um novo sistema for adicionado**.

## Acessando o `UpdateContext`

Todo `update()` recebe um `mgdf::UpdateContext&`, que agrupa:

| Campo | Tipo | Propósito |
|-------|------|-----------|
| `ctx.world` | `World&` | Entidades e componentes |
| `ctx.eventBus` | `EventBus&` | Publicar / assinar eventos |
| `ctx.commands` | `CommandBuffer&` | Adiar mudanças estruturais (veja abaixo) |
| `ctx.deltaTime` | `float` | Milisegundos desde o frame anterior |

Use só o que precisar. `deltaTime` e `world` cobrem 90% dos sistemas.

## Quando usar `CommandBuffer`

Se um sistema destrói entidades, adiciona componentes ou reordena filhos durante a iteração de uma `View`, precisa adiar essas mudanças até depois da iteração atual. Caso contrário o storage muta debaixo da `View`, e o comportamento fica indefinido.

```cpp
class DeathSystem : public mgdf::System
{
public:
    void update(mgdf::UpdateContext& ctx) override
    {
        auto& comp = ctx.world.components();
        auto view = mgdf::View<HealthComponent>(comp);

        for (auto [entity, health] : view) if (health.isDead())
        {
            ctx.commands.destroyEntity(entity); // seguro: roda depois do loop
        }
    }
};
```

O `CommandBuffer` é drenado por `Scene::update()` depois que todos os sistemas rodam, então mudanças estruturais entram em vigor no próximo frame.

## Um sistema com estado configurável

Alguns sistemas precisam de parâmetros vindos da cena (força da gravidade, força do pulo, etc.). Guarde-os como argumentos de construtor, não globais:

```cpp
class GravitySystem : public mgdf::System
{
public:
    explicit GravitySystem(float gravity) : gravity(gravity) {}

    void update(mgdf::UpdateContext& ctx) override
    {
        auto& comp = ctx.world.components();
        auto view = mgdf::View<VelocityComponent, GravityComponent>(comp);
        for (auto [e, vel, g] : view)
        {
            vel.value.y += this->gravity * g.scale * ctx.deltaTime;
            (void)e;
        }
    }

private:
    float gravity;
};
```

Adicione-o:

```cpp
this->addSystem<GravitySystem>(980.f);
```

O sistema guarda apenas a configuração geral. Estado por entidade (`g.scale`) vive dentro de um componente.

## Comunicando sistemas entre si

**Sistemas não devem se chamar diretamente, tampouco depender diretamente um do outro**. Isso serve como uma forma de reduzir acoplamento entre os sistemas e, portanto, reduzir o impacto das mudanças de um sistema em outros que reagem a ele. A comunicação entre sistemas é feita através de sistemas com o `EventBus`:

```cpp
// no emissor
ctx.eventBus.emit<DamageDealtEvent>(DamageDealtEvent{
    .attacker = attacker,
    .target   = target,
    .amount   = 25
});
```

```cpp
// no construtor ou init do receptor
ctx.eventBus.subscribe<DamageDealtEvent>([this](const DamageDealtEvent& e)
{ this->pendingDamage.push_back(e); });
```

O receptor drena `pendingDamage` no início do seu `update()`. Isso desacopla sistemas completamente: adicionar um novo ouvinte não exige modificar o emissor.

## Iterando corretamente

### Use `View`, nunca iteração manual

```cpp
// errado: itera todas as entidades e verifica componente por componente
for (Entity e : world.entities().all()) if (comp.has<A>(e) && comp.has<B>(e)) { /* ... */ }
```

```cpp
// certo: View é otimizada para pular entidades não pertinentes
for (auto [e, a, b] : mgdf::View<A, B>(comp)) { /* ... */ }
```

### Use const refs quando não modifica

```cpp
for (auto [e, pos] : mgdf::View<const PositionComponent, const VelocityComponent>(comp))
{
    // pos e vel são const& — sem escritas acidentais, melhor codegen
}
```

### Não guarde referências entre frames

```cpp
// errado
this->someComponent = &comp.get<PositionComponent>(e);   // pode virar dangling
```

O storage pode realocar quando entidades são adicionadas/removidas. Requisite a cada frame dentro do `update()`.

## Testando um sistema

Como sistemas operam sobre um `World`, são testáveis sem qualquer backend:

```cpp
TEST_CASE("MovementSystem atualiza posições")
{
    mgdf::World world;
    auto& comp = world.components();
    comp.registerComponent<PositionComponent>();
    comp.registerComponent<VelocityComponent>();

    auto e = world.entities().create();
    comp.add<PositionComponent>(e, PositionComponent{{0.f, 0.f}});
    comp.add<VelocityComponent>(e, VelocityComponent{{10.f, 0.f}});

    mgdf::EventBus bus;
    mgdf::CommandBuffer commands;
    mgdf::UpdateContext ctx{ world, bus, commands, 0.5f };

    MovementSystem sys;
    sys.update(ctx);

    REQUIRE(comp.get<PositionComponent>(e).value.x == 5.f);
}
```

Esse teste roda em milissegundos, sem utilizar qualquer dependência externa. É um dos benefícios de se utilizar uma arquitetura em camadas.

## Categorias comuns de sistemas

| Sistema | Lê | Escreve |
|---------|----|---------|
| `MovementSystem` | Position, Velocity | Position |
| `GravitySystem` | Velocity, Gravity | Velocity |
| `InputSystem` | Events | estado de input |
| `AnimationSystem` | Animation, Sprite | frame da sprite |
| `DamageSystem` | Hitbox, Hurtbox, Health | Health |
| `RenderFormatSystem` | componentes | DrawCommands |
| `HealthBarSystem` | HealthBarTag, segments | larguras, cores |

## Anti-padrões

### ❌ Sistema que faz coisa demais

```cpp
class DoEverythingSystem : public mgdf::System
{ /* move, anima, causa dano, spawna, salva o jogo */ };
```

Divida o sistema exorbitante em outros menores, cada um com sua responsabilidade específica. Cada sistema deve ser explicável em uma frase.

### ❌ Sistema que guarda estado por entidade

```cpp
class BadSystem : public mgdf::System
{
    std::unordered_map<Entity, float> timers; // mova para um componente
};
```

Se o estado é por entidade, utilize um componente. Sistemas devem conter o mínimo de estado possível por design.

### ❌ Sistema que chama outro sistema diretamente

```cpp
class BadSystem : public mgdf::System
{
    void update(mgdf::UpdateContext& ctx) override
    { this->otherSystem->update(ctx); /* nunca */ }
    
    OtherSystem* otherSystem;
};
```

Use `EventBus` para comunicação entre sistemas. Caso contrário os sistemas viram uma teia emaranhada cuja alteração pode ter impactos imprevisíveis.

### ❌ Sistema que lê globais

```cpp
void update(mgdf::UpdateContext& ctx) override
{ float g = gGravityConstant; /* global, difícil de testar */ }
```

Passe configuração pelo construtor. A testabilidade melhora drasticamente.

## Resumo

| Bom sistema | Sistema ruim |
|-------------|--------------|
| Uma tarefa | Muitas tarefas |
| Stateless (config no construtor) | Estado em maps de membro |
| Lê estado de componentes | Guarda estado por entidade |
| Publica via `EventBus` | Chama outros sistemas diretamente |
| Usa `View` | Itera manualmente |
| Determinístico | Lê globais |

Sistemas são o motor do seu jogo. Mantenha-os pequenos, testáveis e de propósito único, e a arquitetura inteira se mantém saudável.

## Próximo

- [Backend Personalizado](../custom-backend/index.md) — implemente uma nova plataforma.