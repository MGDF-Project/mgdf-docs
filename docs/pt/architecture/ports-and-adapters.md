# Ports & Adapters

O MGDF é construído sobre o padrão **Ports & Adapters** (também conhecido como
*arquitetura hexagonal*), originalmente descrito por Alistair Cockburn. Esta
página explica o que é o padrão, como o MGDF o aplica e como plugar seu próprio
backend.

## O padrão em um parágrafo

Um sistema é composto por um **núcleo** que contém a lógica de domínio, e por
um conjunto de **portas** (interfaces) pelas quais o núcleo se comunica com o
mundo externo. **Adaptadores** implementam essas portas para tecnologias
específicas. O núcleo nunca importa um adaptador — ele conhece apenas as portas.

```
     ┌─────────────────────────────────────────┐
     │             Núcleo (MGDF)               │
     │                                         │
     │   Engine   Scenes   Systems   EventBus  │
     │      │                                  │
     │      ├── IRenderer ◄──── Porta          │
     │      ├── IWindow   ◄──── Porta          │
     │      ├── IPlatformFactory ◄── Porta     │
     │      └── DataParser ◄──── Porta         │
     └─────────────────────────────────────────┘
              ▲                ▲
              │ implementa     │ implementa
              │                │
     ┌────────┴──────┐  ┌──────┴─────────┐
     │ Adaptador SDL2│  │ Adaptador JSON │
     │ (mgdf-backend │  │ (mgdf-data-    │
     │  -sdl2)       │  │  json)         │
     └───────────────┘  └────────────────┘
```

## As portas no MGDF

| Porta | Definida em | Papel |
|-------|-------------|-------|
| `IRenderer` | `mgdf::engine` | Desenha um `DrawCommand`, limpa a tela, define viewport e escala |
| `IWindow` | `mgdf::engine` | Cria e gerencia a janela nativa |
| `IPlatformFactory` | `mgdf::engine` | Cria janela, renderer, adaptadores de input, system adapter |
| `IFontFactory` / `IFont` | `mgdf::engine` | Carrega e renderiza fontes |
| `ITextureFactory` / `ITexture` | `mgdf::engine` | Carrega e renderiza texturas |
| `IMusic` / `ISound` | `mgdf::engine` | Toca músicas e efeitos sonoros |
| `DataParser` / `DataNode` | `mgdf::engine` | Parseia arquivos de configuração em uma árvore abstrata |
| `ITextureLoader` | `mgdf::engine` | Resolve caminhos de textura em instâncias de `ITexture` |

Nenhuma dessas interfaces menciona SDL2, JSON, OpenGL ou qualquer outra
biblioteca externa. Elas são expressas apenas com tipos da biblioteca padrão
C++ e primitivas do MGDF (`Position`, `Rectangle`, `Color`, …).

## Os adaptadores no MGDF

| Pacote adaptador | Implementa | Depende de |
|------------------|-----------|------------|
| `mgdf-backend-sdl2` | `IRenderer`, `IWindow`, `IPlatformFactory`, `IFontFactory`, `ITextureFactory`, `IMusic`, `ISound`, `ITextureLoader`, e adaptadores de input SDL | `mgdf::engine` + SDL2 |
| `mgdf-data-json` | `DataParser`, `DataNode` | `mgdf::engine` + nlohmann/json |

Adaptadores são **opcionais**. Um jogo que renderiza com SDL2 mas lê YAML em vez
de JSON linka `mgdf-backend-sdl2` mas não `mgdf-data-json` — e vice-versa. Uma
simulação headless não linka nenhum dos dois.

## Por que isso importa na prática

### 1. Trocar o backend sem tocar no código do jogo

O mesmo `Engine`, a mesma `Scene`, os mesmos componentes, mas uma plataforma
diferente:

```cpp
// Com SDL2
#include <mgdf/backend/sdl2/SDLPlatformFactory.h>
mgdf::backend::sdl2::SDLPlatformFactory platform;

// Com raylib (backend futuro hipotético)
#include <mgdf/backend/raylib/RaylibPlatformFactory.h>
mgdf::backend::raylib::RaylibPlatformFactory platform;

// Mesma linha, mesma engine
mgdf::Engine engine{ platform, parser, settings };
```

O `Engine` vê apenas `IPlatformFactory`. Não sabe qual adaptador está plugado.

### 2. Testar headless

Um teste que exercita o loop do jogo não precisa de janela. Você implementa
uma `HeadlessPlatformFactory` que devolve `NullWindow`, `NullRenderer` e um
`NullInputAdapter`, e o loop roda em velocidade total sem SDL2 no ambiente de
CI.

```cpp
// tests/support/HeadlessPlatformFactory.h
class HeadlessPlatformFactory : public mgdf::IPlatformFactory
{
public:
    std::unique_ptr<mgdf::IWindow> createWindow(const mgdf::WindowSettings&) override
    { return std::make_unique<NullWindow>(); }

    std::unique_ptr<mgdf::IRenderer> createRenderer(mgdf::IWindow&) override
    { return std::make_unique<NullRenderer>(); }

    // ...
};
```

### 3. Nenhuma dependência forçada

Se seu jogo só precisa de `mgdf::domain` (ECS) e `mgdf::data::json` (para
parsear arquivos de configuração), ele não precisa de SDL2 instalada. O binário
não tem símbolos da SDL2, nem bibliotecas dinâmicas da SDL2, nem requisito de
SDL2 em runtime.

## Como implementar um novo backend

Para plugar uma nova biblioteca gráfica/áudio, implemente cada porta. O
conjunto mínimo:

1. **`IWindow`**: cria uma janela com tamanho e título requisitados e expõe
   uma forma de obter o handle nativo (se o backend precisar internamente).
2. **`IRenderer`**: implementa `draw(const DrawCommand&)` para cada comando
   concreto que o MGDF define (`DrawRectangleCommand`, `DrawCircleCommand`,
   `DrawPolygonCommand`, `DrawTextureCommand`, `DrawFontCommand`), além de
   `clear()`, `setViewport()`, `setScale()`.
3. **`IPlatformFactory`**: cria janela, renderer, fábrica de fontes, fábrica de
   texturas, adaptadores de input e system adapter.
4. **Adaptadores de input**: traduza eventos nativos (teclado, mouse, gamepad)
   para `DigitalInputEvent`, `AnalogInputEvent`, `WindowResizedEvent`, etc., e
   publique no `EventBus`.

Depois que todas as portas estão implementadas, um jogo pode linkar seu backend
no lugar da SDL2 e a engine não vai notar a diferença.

## Como detectar uma porta quebrada

Uma porta que menciona uma biblioteca externa quebrou seu contrato. Se
`IRenderer` algum dia incluir `<SDL.h>`, a abstração acabou. A regra de
fiscalização da página [Design em Camadas](layered-design.md) se aplica:
`mgdf::engine` precisa compilar com `g++ -std=c++20` sozinha.

## Resumo

| Termo | Significado no MGDF |
|-------|---------------------|
| **Núcleo** | `mgdf::domain` + `mgdf::engine` |
| **Porta** | Uma interface pura em `mgdf::engine` (`IRenderer`, `IWindow`, …) |
| **Adaptador** | Uma implementação em pacote separado (`mgdf-backend-sdl2`, `mgdf-data-json`) |
| **Jogador** | Seu jogo, que importa o núcleo e escolhe seus adaptadores |

Ports & Adapters é o que faz o MGDF **não** ser apenas "um jogo de luta
extraído". É um framework cujo núcleo é independente de qualquer ferramenta,
biblioteca ou plataforma.

## Próximo

- [ECS Explicado](ecs-explained.md) — o padrão de projeto no coração de
  `mgdf::domain`.