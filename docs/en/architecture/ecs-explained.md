# ECS Explained

ECS — **Entity-Component-System** — is an architectural pattern for games that
separates identity, data, and behavior. It is what powers `mgdf::domain`. This
page explains the pattern from scratch and then shows how MGDF implements it.

## The three concepts

### Entity — an identity

An entity is a number. That is it. It has no state, no methods, no children. It
exists so other things (components) can be attached to it.

```cpp
Entity player{42};
```

### Component — data only

A component is a plain struct with no methods (or almost none). It holds data
about one aspect of an entity.

```cpp
struct PositionComponent
{
    mgdf::Position value;
};

struct HealthComponent
{
    int current = 100;
    int max     = 100;
};

struct SpriteComponent
{
    std::string texturePath;
};
```

Components do not know about other components. `HealthComponent` does not know
`PositionComponent` exists. This is the key insight: components are **data
only**, so they can be reused in any combination.

### System — behavior only

A system is a class that operates on all entities that share a set of
components. It has no state of its own (or only configuration) and does not
belong to any entity.

```cpp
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
        }
    }
};
```

The `MovementSystem` does not know about `HealthComponent`, `SpriteComponent`,
or any other component. It only cares about the two it declares.

## Why not plain OOP?

In classic object-oriented programming, you would define:

```cpp
class Player : public Character { ... };
class Enemy : public Character { ... };
class FlyingEnemy : public Enemy { ... };
```

This works until the second requirement arrives: "make the enemy fly". The
hierarchy explodes into diamonds, and every change to `Character` risks
breaking `FlyingEnemy`. ECS replaces **inheritance** with **composition**:

```
player   → [Position, Velocity, Health, Sprite, Input]
enemy    → [Position, Velocity, Health, Sprite, AI]
flying   → [Position, Velocity, Health, Sprite, AI, Flying]
```

Want flying? Add a `FlyingComponent`. Remove it and the entity stops flying.
No hierarchy, no diamonds, no breaking changes.

## How MGDF implements ECS

The `mgdf::domain` package provides four pieces:

### `EntityManager`

Creates and recycles entity IDs. Guarantees that IDs are unique while alive.

```cpp
auto& entities = world.entities();
Entity e = entities.create();
entities.destroy(e);
```

### `ComponentManager`

Stores components of each type in a *component storage* (usually a sparse-set
or an array of optionals). This layout is what makes iteration fast.

```cpp
auto& comp = world.components();
comp.registerComponent<PositionComponent>();
comp.add<PositionComponent>(e, PositionComponent{ {0.f, 0.f} });
```

### `World`

Aggregates the `EntityManager` and the `ComponentManager`. A `World` is a
single simulation space. A game typically has one; a tool might have several.

```cpp
mgdf::World world;
```

### `View<Ts...>`

Iterates efficiently over all entities that have **all** components in `Ts...`.
It picks the smallest storage as the base and filters the rest.

```cpp
auto view = mgdf::View<PositionComponent, VelocityComponent>(world.components());
for (auto [entity, pos, vel] : view) { /* ... */ }
```

`View` exposes `.size()` for counting matches and supports range-based `for`.
Internally it uses a base index and skips entities that miss any component, so
the loop cost is proportional to the smallest storage, not the largest.

## A complete example

```cpp
#include <mgdf/domain/World.h>
#include <mgdf/domain/View.h>
#include <mgdf/engine/primitives/Position.h>

struct PositionComponent { mgdf::Position value; };
struct VelocityComponent { mgdf::Position value; };

void tick(mgdf::World& world, float dt)
{
    auto view = mgdf::View<PositionComponent, VelocityComponent>(world.components());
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

This compiles with a bare `g++ -std=c++20 main.cpp -I include` — no SDL2, no
JSON, no window. That is `mgdf::domain` alone.

## Common pitfalls

### Over-engineering components

Do not create `PositionXComponent` and `PositionYComponent`. Create
`PositionComponent` with both coordinates. Components should be **cohesive**.

### Putting behavior in components

If your component has methods that operate on other components, you probably
want a system. Components are data; systems are logic.

### Deep entity hierarchies

ECS has no concept of "parent-child". If you need hierarchy (e.g., a weapon
attached to a player), use a `ParentComponent` and a system that reads it.
Do not build an inheritance tree.

### Iterating manually instead of using `View`

Do not do `for (Entity e : allEntities) if (world.has<A>(e) && world.has<B>(e))`.
`View` is optimized to skip entities efficiently. Trust the tool.

## Summary

| Piece | MGDF type | Responsibility |
|-------|-----------|----------------|
| Identity | `Entity` | A number |
| Data | user-defined struct | State, no behavior |
| Behavior | `mgdf::System` subclass | Logic, no state |
| Storage | `ComponentManager` | Efficient access |
| Iteration | `View<Ts...>` | Fast multi-component queries |
| Aggregation | `World` | Entities + Components |

ECS is why `mgdf::domain` can be reused outside of games: the pattern does not
depend on rendering, physics, or input. It is a general-purpose data-driven
runtime.