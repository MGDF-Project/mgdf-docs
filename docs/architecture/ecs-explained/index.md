# ECS Explained

ECS is an architectural pattern used in game development to separate classic OOP into three distinct concepts: **entity, component**, and **system**. This separation is what supports `mgdf::domain`. This page explains the pattern from scratch and then shows how MGDF implements it.

## The Three Concepts

### Entity — an identity

An entity is a number, an identifier. It has no state, no methods, no children, and is not in an inheritance hierarchy. It exists so that components can be attached to it.

```cpp
Entity player{42};
```

### Component — data only

A component is a simple struct, without methods or with some helper methods for data organization. A component characterizes an entity by storing data about one aspect of it.

```cpp
struct PositionComponent { mgdf::Position value; };

struct HealthComponent { int current = 100, max = 100; };

struct SpriteComponent { std::string texturePath; };
```

Components do not know about other components. `HealthComponent` does not know that `PositionComponent` exists. This is the central idea: components are **data only**, so they can be reused in any combination.

### System — behavior only

A system is a class that operates on every entity that shares a specific set of components. It has no state of its own (at most, it has configuration with minimal dependencies) and does not belong to any entity.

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

`MovementSystem` does not know `HealthComponent`, `SpriteComponent`, or any other component. It only cares about `PositionComponent` and `VelocityComponent`, the components on which it depends to apply the behavior.

## Why Not Traditional OOP?

In classic object-oriented programming, you would define entire classes that concentrate data and behavior, using inheritance to assign data and behavior to each entity:

```cpp
class Player : public Character { /* ... */ };
class Enemy : public Character { /* ... */ };
class FlyingEnemy : public Enemy { /* ... */ };
```

This programming paradigm is very rigid for a project that requires constant iteration, as is the case in a video game. The coupling caused by inheritance puts `FlyingEnemy`'s functionality at risk every time the `Character` class is changed, for example. ECS replaces **inheritance** with **composition**:

```
player   → [Position, Velocity, Health, Sprite, Input]
enemy    → [Position, Velocity, Health, Sprite, AI]
flying   → [Position, Velocity, Health, Sprite, AI, Flying]
```

With ECS, an entity that needs to fly only has to add `FlyingComponent`, and it only has to remove it to stop flying. It is an architectural pattern that guarantees minimal coupling.

## How MGDF Implements ECS

The `mgdf::domain` package provides four pieces:

### `EntityManager`

Creates and recycles entity IDs. Guarantees uniqueness within the manager while the entity exists.

```cpp
auto& entities = world.entities();
Entity e = entities.create();
entities.destroy(e);
```

### `ComponentManager`

Stores components of each type in a *component storage* using the sparse-set pattern, which promotes iteration in a compact space. This enables greater speed during each iteration.

```cpp
auto& comp = world.components();
comp.registerComponent<PositionComponent>();
comp.add<PositionComponent>(e, PositionComponent{ {0.f, 0.f} });
```

### `World`

Aggregates `EntityManager` and `ComponentManager`. A `World` is a single simulation
space, and a game normally has one or several worlds, as is the case in MGDF.

```cpp
mgdf::World world;
```

### `View<Ts...>`

Efficiently iterates over every entity that has **all** components
in `Ts...`. It selects the smallest storage as the base and filters the rest.

```cpp
auto& comp = world.components();
auto view = mgdf::View<PositionComponent, VelocityComponent>(comp);
for (auto [entity, pos, vel] : view) { /* ... */ }
```

`View` exposes `.size()` to count matches and supports range-based
`for`. Internally, it uses a base index and skips entities that do not have all
components, so the loop cost is proportional to the smallest storage, not
the largest.

## A Complete Example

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

This compiles with a simple `g++ -std=c++20 main.cpp -I include` — without SDL2,
without JSON, and without a window. This is `mgdf::domain` by itself.

## Common Pitfalls

### Over-Specialized Components

Do not create `PositionXComponent` and `PositionYComponent`. Create `PositionComponent` with both coordinates. Components should be **simple but cohesive**.

### Putting Behavior in Components

If your component has methods that operate on other components, you probably want a system. Components are data; systems are logic.

### Deep Entity Hierarchies

ECS has no concept of "parent-child". If you need a hierarchy (e.g., a weapon attached to a player), use a `ParentComponent` and a system that reads it. Do not build an inheritance hierarchy.

### Iterating Manually Instead of Using `View`

Do not use `for (Entity e : allEntities) if (world.has<A>(e) && world.has<B>(e))`. `View` is already optimized to skip entities efficiently.

## Summary

| Piece | MGDF Type | Responsibility |
|-------|-----------|----------------|
| Identity | `Entity` | An identifier number |
| Data | user struct | State, without behavior |
| Behavior | `mgdf::System` subclass | Logic, without state |
| Storage | `ComponentManager` | Efficient access |
| Iteration | `View<Ts...>` | Fast multi-component queries |
| Aggregation | `World` | Entities + Components |

ECS is what allows `mgdf::domain` to be reusable outside of games: the pattern
does not depend on rendering, physics, or input. It is a generic, data-oriented
runtime.