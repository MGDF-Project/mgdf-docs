# Custom Systems

Systems are the **behavior** side of ECS. In MGDF, a system is any class that
inherits from `mgdf::System` and overrides `update(UpdateContext&)`. This
tutorial shows how to design systems that are focused, testable, and free of
hidden state.

## Rules for a good system

1. **One job**: `MovementSystem` moves, `DamageSystem` applies damage. Never
   both.
2. **Stateless (or minimally stateful)**: if the system keeps a per-entity
   timer, it should keep it in a component, not as a member of the system.
3. **Deterministic**: given the same input, produce the same output. Avoid
   reading global state.
4. **Fast iteration**: use `View` and touch only what you need.
5. **Declared as a plain class**: no inheritance beyond `mgdf::System`.

## A minimal system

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

That is all. The `(void)entity;` trick silences `-Wunused-variable` when you
are not using the entity ID. Some projects prefer `for (auto [_, pos, vel] : view)`.

## Registering a system

Systems live in the `SystemManager` of the scene that owns them:

```cpp
void MyScene::init()
{
    // register components first
    auto& comp = this->world().components();
    comp.registerComponent<PositionComponent>();
    comp.registerComponent<VelocityComponent>();

    // then add systems in execution order
    this->addSystem<MovementSystem>();
    this->addSystem<GravitySystem>();
    this->addSystem<CollisionSystem>();
}
```

The order in which you call `addSystem<T>()` is the order in which `update()`
will be called each frame. This matters for physics: gravity must run before
collision, collision before rendering, and so on.

## Accessing `UpdateContext`

Every `update()` receives a `mgdf::UpdateContext&`, which bundles:

| Field | Type | Purpose |
|-------|------|---------|
| `ctx.world` | `World&` | Entities and components |
| `ctx.eventBus` | `EventBus&` | Publish / subscribe to events |
| `ctx.commands` | `CommandBuffer&` | Defer structural changes (see below) |
| `ctx.deltaTime` | `float` | Seconds since the previous frame |

Use only what you need. `deltaTime` and `world` cover 90% of systems.

## When to use `CommandBuffer`

If a system destroys entities, adds components, or reorders children while
iterating a `View`, it must defer those changes until after the iteration.
Otherwise the storage mutates under the `View`, and behavior becomes undefined.

```cpp
class DeathSystem : public mgdf::System
{
public:
    void update(mgdf::UpdateContext& ctx) override
    {
        auto& comp = ctx.world.components();
        auto view = mgdf::View<HealthComponent>(comp);

        for (auto [entity, health] : view)
        {
            if (health.isDead())
                ctx.commands.destroyEntity(entity);   // safe: runs after the loop
        }
    }
};
```

`CommandBuffer` is flushed by `Scene::update()` after every system runs, so
structural changes take effect next frame.

## A system with configurable state

Some systems need parameters that come from the scene (gravity strength, jump
force, etc.). Store them as constructor arguments, not globals:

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

Add it:

```cpp
this->addSystem<GravitySystem>(980.f);
```

The system owns only configuration. Per-entity state (`g.scale`) lives in a
component.

## Communicating between systems

Systems must not call each other directly. Use the `EventBus` instead:

```cpp
// in the sender
ctx.eventBus.emit<DamageDealtEvent>(DamageDealtEvent{
    .attacker = attacker,
    .target   = target,
    .amount   = 25
});
```

```cpp
// in the receiver's constructor or init
ctx.eventBus.subscribe<DamageDealtEvent>([this](const DamageDealtEvent& e) {
    this->pendingDamage.push_back(e);
});
```

The receiver drains `pendingDamage` at the start of its `update()`. This
decouples systems completely: adding a new listener does not require
modifying the sender.

## Iterating correctly

### Use `View`, never manual iteration

```cpp
// wrong: iterates every entity and checks components one by one
for (Entity e : world.entities().all())
    if (comp.has<A>(e) && comp.has<B>(e)) { /* ... */ }
```

```cpp
// right: View is optimized to skip non-matching entities
for (auto [e, a, b] : mgdf::View<A, B>(comp)) { /* ... */ }
```

### Take const refs when you do not modify

```cpp
for (auto [e, pos] : mgdf::View<const PositionComponent, const VelocityComponent>(comp))
{
    // pos and vel are const& — no accidental writes, better codegen
}
```

### Do not store references across frames

```cpp
// wrong
this->someComponent = &comp.get<PositionComponent>(e);   // might dangle
```

Storage can reallocate when entities are added/removed. Re-query each frame
inside `update()`.

## Testing a system

Because systems operate on a `World`, they are testable without any backend:

```cpp
TEST_CASE("MovementSystem updates positions")
{
    mgdf::World world;
    auto& comp = world.components();
    comp.registerComponent<PositionComponent>();
    comp.registerComponent<VelocityComponent>();

    auto e = world.entities().create();
    comp.add<PositionComponent>(e, PositionComponent{ {0.f, 0.f} });
    comp.add<VelocityComponent>(e, VelocityComponent{ {10.f, 0.f} });

    mgdf::EventBus bus;
    mgdf::CommandBuffer commands;
    mgdf::UpdateContext ctx{ world, bus, commands, 0.5f };

    MovementSystem sys;
    sys.update(ctx);

    REQUIRE(comp.get<PositionComponent>(e).value.x == 5.f);
}
```

This test runs in milliseconds with no SDL2, no window, no JSON. That is the
payoff of the layered design.

## Common system categories

| System | Reads | Writes |
|--------|-------|--------|
| `MovementSystem` | Position, Velocity | Position |
| `GravitySystem` | Velocity, Gravity | Velocity |
| `InputSystem` | Events | Input state |
| `AnimationSystem` | Animation, Sprite | Sprite frame |
| `DamageSystem` | Hitbox, Hurtbox, Health | Health |
| `RenderFormatSystem` | components | DrawCommands |
| `HealthBarSystem` | HealthBarTag, segments | widths, colors |

## Anti-patterns

### ❌ System that does too much

```cpp
class DoEverythingSystem : public mgdf::System
{
    // moves, animates, damages, spawns, saves the game
};
```

Split it. Each system should be explainable in one sentence.

### ❌ System that stores per-entity state

```cpp
class BadSystem : public mgdf::System
{
    std::unordered_map<Entity, float> timers;   // move to a component
};
```

If the state is per-entity, put it in a component. Systems are stateless by
design.

### ❌ System that calls another system directly

```cpp
class BadSystem : public mgdf::System
{
    void update(mgdf::UpdateContext& ctx) override
    {
        this->otherSystem->update(ctx);   // never
    }
    OtherSystem* otherSystem;
};
```

Use `EventBus`. Otherwise the systems become a tangled web.

### ❌ System that reads globals

```cpp
void update(mgdf::UpdateContext& ctx) override
{
    float g = gGravityConstant;   // global, hard to test
}
```

Pass configuration through the constructor. Testability improves dramatically.

## Summary

| Good system | Bad system |
|-------------|------------|
| One job | Many jobs |
| Stateless (config in constructor) | State in member maps |
| Reads state from components | Stores per-entity state |
| Publishes via `EventBus` | Calls other systems directly |
| Uses `View` | Iterates manually |
| Deterministic | Reads globals |

Systems are the engine of your game. Keep them small, testable, and
single-purpose, and the whole architecture stays healthy.

## Next

- [Custom Backend](custom-backend.md) — implement a new platform.