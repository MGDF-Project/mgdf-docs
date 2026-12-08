# Visão Geral

O MGDF é um **framework em camadas**. Cada camada tem uma única
responsabilidade e depende apenas das camadas abaixo. Esta página dá o mapa
antes dos detalhes.

## As três camadas

```
┌─────────────────────────────────────────────────────────┐
│  Seu jogo                                               │
│  (componentes, sistemas, cenas, assets)                 │
└──────────────────────┬──────────────────────────────────┘
                       │ depende de
                       ▼
┌─────────────────────────────────────────────────────────┐
│  mgdf::backend::sdl2          mgdf::data::json          │
│  (IRenderer, IWindow, …)      (impl. de DataParser)     │
└──────────────────────┬──────────────────────────────────┘
                       │ depende de
                       ▼
┌─────────────────────────────────────────────────────────┐
│  mgdf::engine                                           │
│  (Engine, Scene, System, EventBus, IRenderer,           │
│   IWindow, IPlatformFactory, DataParser, primitives)    │
└──────────────────────┬──────────────────────────────────┘
                       │ depende de
                       ▼
┌─────────────────────────────────────────────────────────┐
│  mgdf::domain                                           │
│  (Entity, ComponentManager, World, View, Logger)        │
│                                                         │
│  Apenas a biblioteca padrão C++. Sem SDL. Sem JSON.     │
│  Sem conceitos de jogo. Sem Position. Sem Color.        │
└─────────────────────────────────────────────────────────┘
```

## O que cada camada contém

### `mgdf::domain`

O **runtime do ECS**. Entidades são IDs; componentes ficam em storages; `World`
agrega tudo; `View<Ts...>` itera de forma eficiente. Nada além disso.

Não sabe nada sobre renderização, input, arquivos, nem sequer sobre `float`.
Você poderia usá-la para modelar uma simulação financeira, um sistema de
partículas ou um grafo de rede. Esse é o ponto: **pureza garante reúso**.

### `mgdf::engine`

A **maquinaria do loop de um jogo 2D**: cenas, sistemas, barramento de eventos,
input, fila de renderização, comandos de desenho, objetos de valor
(`Position`, `Color`, `Rectangle`, `Camera2D`) e **interfaces** (`IRenderer`,
`IWindow`, `IPlatformFactory`, `DataParser`, `IFont`, `ITexture`, …).

A engine **define contratos**. Ela não sabe abrir uma janela nem parsear um
arquivo. Isso é delegado aos backends.

### `mgdf::backend::sdl2` e `mgdf::data::json`

**Implementações** das interfaces da engine, usando bibliotecas externas (SDL2
e nlohmann/json, respectivamente). São **pacotes opcionais** — você linka
apenas os que seu jogo precisa.

Um servidor headless usaria `mgdf::engine` com uma `IHeadlessPlatform` custom e
`mgdf::data::json`, sem tocar em SDL2. Uma ferramenta que gera assets usaria
apenas `mgdf::data::json` e `mgdf::domain`. Um jogo 2D completo usa os quatro
pacotes.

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

Se um pedaço de código só faz sentido dentro do **seu** jogo, ele pertence ao
seu jogo — não ao MGDF.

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