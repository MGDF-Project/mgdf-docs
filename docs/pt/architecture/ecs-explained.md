# ECS Explicado

ECS é um padrão arquitetural utilizado no desenvolvimento de jogos para separar a POO clássica em três conceitos distintos: **entidade, componente** e **sistema**. Essa separação é o que sustenta `mgdf::domain`. Esta página explica o padrão do zero e depois mostra como o MGDF o implementa.

## Os três conceitos

### Entity — uma identidade

Uma entidade é um número, um identificador. Não tem estado, não tem métodos, não tem filhos, não está em uma hierarquia de herança. Ela existe para que sejam anexados componentes a ela.

```cpp
Entity player{42};
```

### Component — apenas dados

Um componente é uma struct simples, sem métodos ou com alguns métodos auxiliares para organização de dados. Um componente tem como propósito caracterizar uma entidade ao guardar dados sobre um aspecto dela.

```cpp
struct PositionComponent { mgdf::Position value; };

struct HealthComponent { int current = 100, max = 100; };

struct SpriteComponent { std::string texturePath; };
```

Componentes não conhecem outros componentes. `HealthComponent` não sabe que `PositionComponent` existe. Essa é a ideia central: componentes são **apenas dados**, então podem ser reusados em qualquer combinação.

### System — apenas comportamento

Um sistema é uma classe que opera sobre todas as entidades que compartilham um conjunto de componentes específico. Não tem estado próprio (no máximo tem uma configuração com dependências mínimas) e não pertence a nenhuma entidade.

```cpp
class MovementSystem : public mgdf::System
{
public:
    void update(mgdf::UpdateContext& ctx) override
    {
        auto& comp = ctx.world.components();
        auto view = mgdf::View<PositionComponent, VelocityComponent>(comp);
        for (auto [entity, pos, vel] : view)
        {
            pos.value.x += vel.value.x * ctx.deltaTime;
            pos.value.y += vel.value.y * ctx.deltaTime;
        }
    }
};
```

O `MovementSystem` não conhece `HealthComponent`, `SpriteComponent` ou qualquer outro componente. Ele só se importa com `PositionComponent` e `VelocityComponent`, que são os componentes dos quais ele depende para aplicar o comportamento.

## Por que não POO tradicional?

Em programação orientada a objetos clássica, você definiria classes inteiras concentrando dados e comportamento, utilizando-se de herança para atribuir dados e comportamento para cada entidade:

```cpp
class Player : public Character { /* ... */ };
class Enemy : public Character { /* ... */ };
class FlyingEnemy : public Enemy { /* ... */ };
```

Esse paradigma de programação é muito rígido para um projeto de constante iteração como o de um videogame. O acoplamento causado pela herança põe em risco o funcionamento de `FlyingEnemy` toda vez que se altera a classe `Character`, por exemplo. ECS substitui **herança** por **composição**:

```
player   → [Position, Velocity, Health, Sprite, Input]
enemy    → [Position, Velocity, Health, Sprite, AI]
flying   → [Position, Velocity, Health, Sprite, AI, Flying]
```

Utilizando o ECS, uma entidade que precisa voar só tem que adicionar `FlyingComponent`, e basta removê-lo para que ela pare de voar. É um padrão arquitetural que garante acoplamento mínimo.

## Como o MGDF implementa ECS

O pacote `mgdf::domain` fornece quatro peças:

### `EntityManager`

Cria e recicla IDs de entidades. Garante unicidade dentro do gerente enquanto a entidade existir.

```cpp
auto& entities = world.entities();
Entity e = entities.create();
entities.destroy(e);
```

### `ComponentManager`

Armazena componentes de cada tipo em um *component storage* utilizando o padrão sparse-set, que promove iteração espacial em um espaço reduzido. Isso permite maior velocidade em cada iteração.

```cpp
auto& comp = world.components();
comp.registerComponent<PositionComponent>();
comp.add<PositionComponent>(e, PositionComponent{ {0.f, 0.f} });
```

### `World`

Agrega o `EntityManager` e o `ComponentManager`. Um `World` é um espaço de
simulação único, e um jogo normalmente tem um ou vários mundos, como é o caso no MGDF.

```cpp
mgdf::World world;
```

### `View<Ts...>`

Itera eficientemente sobre todas as entidades que têm **todos** os componentes
em `Ts...`. Escolhe o menor storage como base e filtra o restante.

```cpp
auto& comp = world.components();
auto view = mgdf::View<PositionComponent, VelocityComponent>(comp);
for (auto [entity, pos, vel] : view) { /* ... */ }
```

`View` expõe `.size()` para contar correspondências e suporta `for` baseado em
range. Internamente usa um índice de base e pula entidades que não têm todos os
componentes, de forma que o custo do loop é proporcional ao menor storage, não
ao maior.

## Um exemplo completo

```cpp
#include <mgdf/domain/World.h>
#include <mgdf/domain/View.h>
#include <mgdf/engine/primitives/Position.h>

struct PositionComponent { mgdf::Position value; };
struct VelocityComponent { mgdf::Position value; };

void tick(mgdf::World& world, float dt)
{
    auto& comp = world.components();
    auto view = mgdf::View<PositionComponent, VelocityComponent>(comp);
    for (auto [e, pos, vel] : view)
    {
        pos.value.x += vel.value.x * dt;
        pos.value.y += vel.value.y * dt;
    }
}

int main()
{
    mgdf::World world;
    auto& comp = world.components();
    comp.registerComponent<PositionComponent>();
    comp.registerComponent<VelocityComponent>();

    auto& entities = world.entities();
    for (int i = 0; i < 1000; ++i)
    {
        auto e = entities.create();
        comp.add<PositionComponent>(e, PositionComponent{ {0.f, 0.f} });
        comp.add<VelocityComponent>(e, VelocityComponent{ {1.f, 0.f} });
    }

    for (int frame = 0; frame < 60; ++frame) tick(world, 1.0f / 60.0f);
}
```

Isso compila com um `g++ -std=c++20 main.cpp -I include` simples — sem SDL2,
sem JSON, sem janela. Isso é `mgdf::domain` sozinho.

## Armadilhas comuns

### Componentes superespecializados

Não crie `PositionXComponent` e `PositionYComponent`. Crie `PositionComponent` com as duas coordenadas. Componentes devem ser **simples, mas coesos**.

### Colocar comportamento em componentes

Se seu componente tem métodos que operam sobre outros componentes, você provavelmente quer um sistema. Componentes são dados; sistemas são lógica.

### Hierarquias profundas de entidades

ECS não tem conceito de "pai-filho". Se você precisa de hierarquia (ex.: uma arma anexada a um jogador), use um `ParentComponent` e um sistema que o lê. Não construa uma hierarquia de herança.

### Iterar manualmente em vez de usar `View`

Não faça `for (Entity e : allEntities) if (world.has<A>(e) && world.has<B>(e))`. `View` já é otimizada para pular entidades de forma eficiente.

## Resumo

| Peça | Tipo no MGDF | Responsabilidade |
|------|--------------|------------------|
| Identidade | `Entity` | Um número identificador |
| Dados | struct do usuário | Estado, sem comportamento |
| Comportamento | subclasse de `mgdf::System` | Lógica, sem estado |
| Armazenamento | `ComponentManager` | Acesso eficiente |
| Iteração | `View<Ts...>` | Consultas multi-componente rápidas |
| Agregação | `World` | Entidades + Componentes |

ECS é o que permite `mgdf::domain` ser reutilizável fora de jogos: o padrão não
depende de renderização, física ou input. É um runtime genérico, orientado a
dados.