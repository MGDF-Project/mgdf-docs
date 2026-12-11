# Visão Geral

O MGDF é um **framework em camadas**. Cada camada tem uma única responsabilidade e depende apenas das camadas abaixo. Esta página apresenta o mapa das dependências antes de detalhar cada camada.

## As três camadas

<img src="../assets/images/architecture-layers.svg"
    alt="Arquitetura em camadas do MGDF: jogo → backends → engine → domain"
    style="width: 80%; height: auto;">

## O que cada camada contém

### `mgdf::domain`

O **runtime do ECS**. Entidades são IDs; componentes ficam em storages; `World` agrega tudo; `View<Ts...>` itera de forma eficiente. Uma estrutura coesa que utiliza templates para implementação em camadas superiores. Não sabe nada sobre renderização, input ou arquivos. O objetivo dessa camada é fornecer recursos reutilizáveis até mesmo em softwares de produção, e não somente em videogames.

### `mgdf::engine`

A **maquinaria do loop de um jogo 2D**: cenas, sistemas, barramento de eventos, input, fila de renderização, comandos de desenho e **interfaces** (`IRenderer`, `IWindow`, `IPlatformFactory`, `DataParser`, `IFont`, `ITexture`, …).

A engine também fornece os tipos pequenos usados em toda a API, organizados em dois submódulos:

- **`mgdf::engine::primitives`** — `Position`, `Dimension2D`, `Rectangle`, `Circle`, `AABB`, `Polygon`, `Corners`, `Color`. Structs triviais, sem dependências além da biblioteca padrão.
- **`mgdf::engine::value_objects`** — `Viewport`, `RenderContext`, `Camera2D`, `WindowSettings`. Objetos de escopo da engine, mas com mais estrutura.

A engine **define contratos** e delega cumpri-los ao backend.

### `mgdf::backend::sdl2` e `mgdf::data::json`

**Implementações padrão**  das interfaces da engine usando as bibliotecas externas SDL2 e nlohmann/json, respectivamente. São **pacotes opcionais** — é possível criar seus próprios pacotes utilizando outras dependências externas, ou então utilizar soluções com a biblioteca padrão do C++. Um servidor headless usaria `mgdf::engine` com uma `IPlatform` personalizada e `mgdf::data::json`, sem tocar em SDL2.

## O que pertence ao seu jogo

Tudo o que é **específico do seu jogo**:

- **Componentes** — `HealthComponent`, `SpriteComponent`, `HitboxComponent`,
  `InventoryComponent`, ou o que seu jogo precisar.
- **Objetos de valor** — `CharacterDefinition`, `RoundPhase`, `SkillTree`, etc.
- **Sistemas** — física do *seu* jogo, regras de dano, IA, diálogo, etc.
- **Render formats** — como seus componentes se traduzem em draw commands.
- **Loaders** — como seus arquivos JSON viram entidades.
- **Cenas** — os estados concretos do jogo (`MainMenuScene`, `Level1Scene`, …).
- **Assets** — sprites, sons, fontes, arquivos de mapa.

Se um pedaço de código só faz sentido dentro do **seu** jogo, ele pertence ao seu jogo — não ao MGDF.

## A regra de dependência

> **Uma camada pode depender das camadas abaixo. Nunca o contrário.**

| De | Pode depender de |
|----|------------------|
| `mgdf::domain` | nada (apenas a biblioteca padrão) |
| `mgdf::engine` | `mgdf::domain` |
| `mgdf::backend::sdl2` | `mgdf::engine`, SDL2 |
| `mgdf::data::json` | `mgdf::engine`, nlohmann/json |
| Seu jogo | qualquer uma das acima, mais o que você quiser |

Violações são fáceis de detectar: se `mgdf::domain` algum dia incluir
`<SDL.h>`, ou `mgdf::engine` incluir um header de backend, a arquitetura
degradou.

## Para onde ir agora

- [Design em Camadas](layered-design.md) — o *porquê* por trás dessa estrutura.
- [Ports & Adapters](ports-and-adapters.md) — como plugar um backend novo.
- [ECS Explicado](ecs-explained.md) — o modelo ECS que `mgdf::domain` implementa.