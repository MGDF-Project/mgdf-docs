# ADR 004 — Objetos de Valor na Engine

**Data**: 2026-12
**Status**: Aceito

## Contexto

A camada `mgdf::domain` do MGDF é ECS-puro. Ela conhece `Entity`, `World`,
`View`, `ComponentManager` — e nada mais. Mas a camada `mgdf::engine` precisa
de tipos pequenos e ubíquos para expressar suas interfaces: posições,
dimensões, retângulos, círculos, cores, viewports de câmera.

Há três locais plausíveis para esses tipos:

1. **`mgdf::domain`** — mantém próximos dos componentes, mas acopla o ECS a
   conceitos de jogos 2D (`Position`, `Color`).
2. **`mgdf::engine`** — num submódulo dedicado `mgdf::engine::primitives` (e
   `value_objects`).
3. **Cada jogo** — todo projeto declara seu próprio `Position`, `Color`, etc.

Durante a extração, tivemos que decidir qual opção adotar.

## Decisão

Objetos de valor vivem em **`mgdf::engine`**, divididos em dois submódulos:

- `mgdf::engine::primitives` — `Position`, `Dimension2D`, `Rectangle`,
  `Circle`, `AABB`, `Polygon`, `Corners`, `Color`. Dados puros, sem métodos
  além de helpers triviais.
- `mgdf::engine::value_objects` — `Viewport`, `RenderContext`, `Camera2D`,
  `WindowSettings`. Ligeiramente de nível superior, mas ainda de escopo da
  engine.

`mgdf::domain` **não contém** nenhum objeto de valor nem componente de jogo.

## Consequências

**Positivas:**

- ✅ **`domain` permanece verdadeiramente pura**: pode ser reutilizada em
  qualquer contexto (servidor headless, simulação financeira, sistema de
  partículas). Sem dependência de conceitos de jogos 2D.
- ✅ **Interfaces da `engine` usam os objetos de valor**: `IRenderer::setViewport(const Viewport&)`,
  `DrawCircleCommand` contém um `Circle`, etc. Tipos consistentes em toda a
  API.
- ✅ **Jogos importam de um só lugar**: `#include <mgdf/engine/primitives/Position.h>`
  dá a todo jogo o mesmo `Position`. Sem duplicação entre projetos.
- ✅ **Backends podem assumir a forma exata**: um backend SDL2 sabe
  exatamente o que `Color` contém (4 bytes RGBA), então nenhuma camada de
  conversão é necessária.

**Negativas:**

- ⚠️ **`domain` perde alguma conveniência**: um jogo que usa apenas
  `mgdf::domain` (ex.: uma simulação ECS headless) não pode usar `Position` do
  framework. Precisa declarar a sua, ou adicionar `mgdf::engine` como
  dependência. Mitigado por manter tais casos raros; a maioria dos jogos linka
  a engine de qualquer forma.
- ⚠️ **Dois caminhos de include**: `<mgdf/engine/primitives/Position.h>` vs
  `<mgdf/engine/value_objects/Camera2D.h>`. Pequeno custo de aprendizado;
  documentado na [Visão Geral da Arquitetura](../architecture/overview.md).

**Neutras:**

- 🛈 Um jogo ainda pode declarar seu próprio `MyPosition` se preferir. Os
  objetos de valor do framework são o **padrão**, não a **única opção**.

## Alternativas consideradas

### Objetos de valor em `mgdf::domain`

Permitiria que usuários só de `mgdf::domain` tivessem `Position`. Rejeitado:
viola [ADR 001 — Domínio Puro](001-pure-domain.md). Faz o ECS depender de
conceitos de jogos 2D.

### Objetos de valor num terceiro pacote (`mgdf-primitives`)

Um pacote dedicado entre `domain` e `engine`. Rejeitado: exagero para 8
structs sem dependências. Adiciona um target de build, um passo de instalação
e um export de CMake por benefício negligenciável. Se uma necessidade futura
surgir (ex.: um pacote `mgdf-physics` que precisa de `Position` sem a engine),
a separação pode ser revisitada — mas não preventivamente.

### Objetos de valor por jogo

Todo projeto declara seu próprio `Position`, `Color`, `Rectangle`. Rejeitado:
duplicação entre todo jogo MGDF, e força uma camada de conversão em todo
backend. O propósito de um framework é remover boilerplate, e isto o
introduziria.

### Objetos de valor como templates

`Position<float>` / `Position<double>` para escolha de precisão. Rejeitado:
99% dos jogos usam `float`. Templates propagam por toda a API, tornando
mensagens de erro e compilação de headers mais lentas por uma feature que
quase ninguém precisa.

## O que vive onde (mapa final)

| Tipo | Namespace | Header |
|------|-----------|--------|
| `Position` | `mgdf` | `mgdf/engine/primitives/Position.h` |
| `Dimension2D` | `mgdf` | `mgdf/engine/primitives/Dimension2D.h` |
| `Rectangle` | `mgdf` | `mgdf/engine/primitives/Rectangle.h` |
| `Circle` | `mgdf` | `mgdf/engine/primitives/Circle.h` |
| `AABB` | `mgdf` | `mgdf/engine/primitives/AABB.h` |
| `Polygon` | `mgdf` | `mgdf/engine/primitives/Polygon.h` |
| `Corners` | `mgdf` | `mgdf/engine/primitives/Corners.h` |
| `Color` | `mgdf` | `mgdf/engine/primitives/Color.h` |
| `Viewport` | `mgdf` | `mgdf/engine/value_objects/Viewport.h` |
| `RenderContext` | `mgdf` | `mgdf/engine/value_objects/RenderContext.h` |
| `Camera2D` | `mgdf` | `mgdf/engine/value_objects/Camera2D.h` |
| `WindowSettings` | `mgdf` | `mgdf/engine/value_objects/WindowSettings.h` |

## O que **não** vive em `mgdf::engine`

- `TransformComponent`, `HealthComponent`, `SpriteComponent` — específicos de
  jogo, pertencem ao projeto do jogo.
- `CharacterDefinition`, `RoundPhase`, `SkillTree` — objetos de valor
  específicos de jogo, pertencem ao projeto do jogo.
- `Animation`, `AnimationSet`, `StateId`, `DebugConfig` — específicos de jogo,
  pertencem ao projeto do jogo.
- `FlexEnums` — atualmente específicos de jogo (usados só por componentes de
  UI). Se o framework mais tarde adicionar uma camada de UI genérica, isto
  pode migrar; não agora.

## Fiscalização

- Headers de `mgdf::domain` não podem `#include <mgdf/engine/...>`.
- `mgdf::engine::primitives` deve conter apenas structs trivialmente copiáveis
  sem dependências de `mgdf::domain` ou `mgdf::engine` além da biblioteca
  padrão.
- CI faz `grep` por tipos específicos de jogo em `include/mgdf/engine/` e
  falha em caso de correspondência.

## Relacionados

- [ADR 001 — Domínio Puro](001-pure-domain.md)
- [ADR 002 — Ports & Adapters](002-ports-and-adapters.md)
- [Visão Geral da Arquitetura](../architecture/overview.md)