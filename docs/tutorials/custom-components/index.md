# Custom Components

Components are the **data** side of ECS. In MGDF, they are plain C++ structs that you define in your own project. This tutorial shows how to design components that are cohesive, composable, and easy to debug.

## Rules for a good component

1. **Plain struct**: no methods (or only trivial helpers like `bool isDead()`).
2. **One responsibility**: `PositionComponent` holds ONLY position. Other information, such as velocity and health, has its own components.
3. **Self-contained**: does not reference other components directly.
4. **Trivially copyable** when possible: avoids lifetime surprises.
5. **Registered** with the `ComponentManager` before use.

## A minimal component

```cpp
// components/position_component.h
#pragma once

#include <mgdf/engine/primitives/Position.h>

struct PositionComponent { mgdf::Position value; };
```

That is the ideal component. No constructor, getters, or setters. Just data.

## Using a component

Components must be registered on the `ComponentManager` of the `World` you are using. Register once, at scene startup (typically in `Scene::init()`):

```cpp
void MyScene::init()
{
    auto& comp = this->world().components();
    comp.registerComponent<PositionComponent>();
    comp.registerComponent<VelocityComponent>();
}
```

Once registered, these components are recognized by the ECS world. You can then add them to entities:

```cpp
auto& entities = this->world().entities();
auto& comp = this->world().components();

Entity e = entities.create();
comp.add<PositionComponent>(e, PositionComponent{{100.f, 200.f}});
comp.add<VelocityComponent>(e, VelocityComponent{{10.f, 0.f}});
```

And read them back:

```cpp
if (comp.has<PositionComponent>(e))
{
    auto& pos = comp.get<PositionComponent>(e);
    pos.value.x += 5.f;
}
```

## A less trivial example: health

```cpp
// components/health_component.h
#pragma once

struct HealthComponent
{
    int current = 100, max = 100;

    bool isDead() const { return this->current <= 0; } // trivial helper; acceptable
    float ratio() const { return this->max > 0 ? static_cast<float>(this->current) / this->max : 0.f; }
};
```

Helper methods are acceptable because they do not represent behavior, that is, they do not take on the role of systems. Anything that actually modifies another component (or the world) belongs in a system.

## Component configuration via JSON

If your components are configured from asset files, keep the **value object** separate from the **runtime component**. Example:

```cpp
// value_objects/character_definition.h
struct CharacterDefinition
{
    std::string displayName;
    int maxHealth = 100;
    float moveSpeed = 200.f;
};
```

```cpp
// components/health_component.h
struct HealthComponent { int current = 100, max = 100; };
```

A loader reads the JSON into a `CharacterDefinition`, fills the associated components, and assigns them to entities:

```cpp
HealthComponent health{ def.maxHealth, def.maxHealth };
comp.add<HealthComponent>(entity, health);
```

Why separate? Because `CharacterDefinition` is a **deserialization model** — it contains all the fields the designer put in the file. `HealthComponent` is a **runtime model** — it contains only what the game loop needs. Merging them would tie the file format to the runtime, and every schema change would ripple through systems.

## Common component categories

These are not MGDF types, but they are useful patterns to reuse or at least reinvent in a 2D game.

### Transform / positioning

```cpp
struct PositionComponent { mgdf::Position value; };
struct VelocityComponent { mgdf::Position value; };
struct ScaleComponent    { mgdf::Position value; };
struct RotationComponent { float radians = 0.f; };
```

### Rendering

```cpp
struct SpriteComponent
{
    std::string texturePath;
    mgdf::Rectangle source;     // region of the texture
    bool flipX = false;
};

struct TintComponent { mgdf::Color color; };
```

### Gameplay

```cpp
struct HealthComponent { int current, max; };
struct DamageComponent { int amount; };
struct InvulnerableComponent { float remainingSeconds; };

// Tags: components with no data at all, used only for filtering
struct PlayerTag {};
struct EnemyTag  {};
```

**Tags** are a common trick. A struct with no fields still works as a marker:

```cpp
auto& comp = world.components();
auto view = mgdf::View<EnemyTag, PositionComponent>(comp);
for (auto [e, tag, pos] : view) { /* enemies with position */ }
```

### UI (if you build HUD widgets)

```cpp
struct UILayoutMetricsComponent
{
    mgdf::Dimension2D size;
    mgdf::Position anchor, pivot;
};

struct UITextComponent
{
    std::string text;
    mgdf::Color color;
    float fontSize;
};
```

## Anti-patterns

### ❌ Component with world access

```cpp
struct BadComponent
{
    mgdf::World* world;   // do not do this
};
```

Components must not reference the `World`. If they do, they break ECS semantics: storage has to manage lifetimes, serialization gets impossible, and iteration becomes unsafe.

### ❌ Component storing logic

```cpp
struct BadComponent
{
    void update(float dt) { /* ... */ }   // use a system instead
};
```

If it updates data, it is behavior. **Behaviors are managed by systems**. Only trivial read helpers belong in a component.

### ❌ Component that duplicates another

```cpp
struct PositionComponent { float x, y; };
struct WorldPositionComponent { float x, y; };   // why two?
```

If two components always change together, use one and discard the other.

### ❌ Inheritance

```cpp
struct CharacterComponent : HealthComponent { /* ... */ };   // no
```

ECS favors composition. To express "this entity has health and is a character", attach two components to the same entity.

## Checklist before merging a new component

- [ ] Plain struct, no `World` reference, no update logic
- [ ] Registered in the scene that uses it
- [ ] Has at least one system that reads or writes it (otherwise delete it)
- [ ] Value object (if deserialized) kept in a separate header
- [ ] Documented with a one-line comment describing its role

## Next

- [Custom Systems](../custom-system/index.md) — the behavior side of ECS.