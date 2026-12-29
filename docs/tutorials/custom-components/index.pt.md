# Componentes Personalizados

Componentes são o lado de **dados** do ECS. No MGDF, eles são structs C++ simples que você define no seu próprio projeto. Este tutorial mostra como projetar componentes coesos, composáveis e fáceis de depurar.

## Regras para um bom componente

1. **Struct pura**: sem métodos (ou apenas helpers triviais como `bool isDead()`).
2. **Uma responsabilidade**: `PositionComponent` guarda APENAS posição. Outras informações como velocidade e vida têm seus próprios componentes.
3. **Autocontido**: não referencia outros componentes diretamente.
4. **Trivialmente copiável** quando possível: evita surpresas de tempo de vida.
5. **Registrado** no `ComponentManager` antes do uso.

## Um componente mínimo

```cpp
// components/position_component.h
#pragma once

#include <mgdf/engine/primitives/Position.h>

struct PositionComponent { mgdf::Position value; };
```

Esse é o tipo ideal de componente. Sem construtor, getters ou setters. Apenas dados.

## Usando um componente

Componentes precisam ser registrados no `ComponentManager` do `World` que você está usando. Registre uma vez, no início da cena (tipicamente em `Scene::init()`):

```cpp
void MyScene::init()
{
    auto& comp = this->world().components();
    comp.registerComponent<PositionComponent>();
    comp.registerComponent<VelocityComponent>();
}
```

Depois de registrados, esses componentes passam a ser reconhecidos no mundo ECS. Você poderá então adicioná-los às entidades:

```cpp
auto& entities = this->world().entities();
auto& comp = this->world().components();

Entity e = entities.create();
comp.add<PositionComponent>(e, PositionComponent{{100.f, 200.f}});
comp.add<VelocityComponent>(e, VelocityComponent{{10.f, 0.f}});
```

E ler de volta:

```cpp
if (comp.has<PositionComponent>(e))
{
    auto& pos = comp.get<PositionComponent>(e);
    pos.value.x += 5.f;
}
```

## Um exemplo menos trivial: vida

```cpp
// components/health_component.h
#pragma once

struct HealthComponent
{
    int current = 100, max = 100;

    bool isDead() const { return this->current <= 0; } // helper trivial; aceitável
    float ratio() const { return this->max > 0 ? static_cast<float>(this->current) / this->max : 0.f; }
};
```

Os métodos helper são aceitáveis porque eles não representam comportamento, ou seja, eles não assumem função de sistemas. Qualquer coisa que modifique efetivamente outro componente (ou o world) pertence a um sistema.

## Configuração de componentes via JSON

Se seus componentes são configurados a partir de arquivos de asset, mantenha o **value object** separado do **componente de runtime**. Exemplo:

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

Um loader lê o JSON em um `CharacterDefinition`, preenche os componentes associados e os atribui a entidades:

```cpp
HealthComponent health{ def.maxHealth, def.maxHealth };
comp.add<HealthComponent>(entity, health);
```

Por que separar? Porque `CharacterDefinition` é um **modelo de desserialização** — contém todos os campos que o designer colocou no arquivo. `HealthComponent` é um **modelo de runtime** — contém apenas o que o loop do jogo precisa. Misturar os dois acoplaria o formato do arquivo ao runtime, e cada mudança de schema se propagaria por todos os sistemas.

## Categorias comuns de componentes

Estes não são tipos específicos do MGDF, mas são padrões interessantes para se reutilizar ou ao menos reinventar em um jogo 2D.

### Transformação / posicionamento

```cpp
struct PositionComponent { mgdf::Position value; };
struct VelocityComponent { mgdf::Position value; };
struct ScaleComponent    { mgdf::Position value; };
struct RotationComponent { float radians = 0.f; };
```

### Renderização

```cpp
struct SpriteComponent
{
    std::string texturePath;
    mgdf::Rectangle source;     // região da textura
    bool flipX = false;
};

struct TintComponent { mgdf::Color color; };
```

### Gameplay

```cpp
struct HealthComponent { int current, max; };
struct DamageComponent { int amount; };
struct InvulnerableComponent { float remainingSeconds; };

// Tags: componentes sem dados, usados apenas para filtragem
struct PlayerTag {};
struct EnemyTag  {};
```

**Tags** são um truque comum. Uma struct sem campos ainda funciona como marcador:

```cpp
auto& comp = world.components();
auto view = mgdf::View<EnemyTag, PositionComponent>(comp);
for (auto [e, tag, pos] : view) { /* inimigos com posição */ }
```

### UI (se você construir widgets de HUD)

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

## Anti-padrões

### ❌ Componente com acesso ao world

```cpp
struct BadComponent
{
    mgdf::World* world;   // não faça isso
};
```

Componentes não devem referenciar o `World`. Se o fizerem, quebram a semântica do ECS: o storage precisa gerenciar tempo de vida, a serialização fica impossível, e a iteração se torna insegura.

### ❌ Componente com lógica

```cpp
struct BadComponent
{
    void update(float dt) { /* ... */ }   // use um sistema
};
```

Se atualiza os dados, é um comportamento. **Comportamentos são gerenciados por sistema**. Só helpers triviais de leitura pertencem a um componente.

### ❌ Componente que duplica outro

```cpp
struct PositionComponent { float x, y; };
struct WorldPositionComponent { float x, y; }; // por quê dois?
```

Se dois componentes sempre mudam juntos, utilize um e descarte o outro.

### ❌ Herança

```cpp
struct CharacterComponent : HealthComponent { /* ... */ };   // não
```

ECS favorece composição à herança. Para expressar que uma entidade tem vida e é um personagem, anexe dois componentes correspondentes a ela.

## Checklist antes de mergear um novo componente

- [ ] Struct pura, sem referência a `World`, sem lógica de update
- [ ] Registrado na cena que o usa
- [ ] Tem pelo menos um sistema que o lê ou escreve (senão delete)
- [ ] Value object (se desserializado) mantido em header separado
- [ ] Documentado com um comentário de uma linha descrevendo seu papel

## Próximo

- [Sistemas Personalizados](../custom-system/index.md) — o lado de comportamento do ECS.