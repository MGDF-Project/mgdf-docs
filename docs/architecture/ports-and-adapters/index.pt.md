# Ports & Adapters

O MGDF é construído sobre o padrão **Ports & Adapters** (também conhecido como *arquitetura hexagonal*). Esta página explica o que é o padrão, como o MGDF o aplica e como implementar seu próprio backend.

## O que é o padrão Ports & Adapters

Um sistema é composto por um **núcleo** que contém a lógica de domínio e por um conjunto de **portas** (interfaces) pelas quais o núcleo se comunica com o mundo externo. **Adaptadores** implementam essas portas para tecnologias específicas. O núcleo nunca importa um adaptador — ele conhece apenas as portas, listadas abaixo:

| Porta | Definida em | Papel |
|-------|-------------|-------|
| `IRenderer` | `mgdf::engine` | Limpa a tela, apresenta o frame, define viewport e escala. Despacha cada `DrawCommand` para o `IDrawCommandHandler` registrado para o seu tipo. |
| `IDrawCommandHandler` | `mgdf::engine` | Estratégia de desenho para um tipo específico de `DrawCommand`. Cada backend registra um handler por comando suportado. |
| `IWindow` | `mgdf::engine` | Cria e gerencia a janela nativa |
| `IPlatformFactory` | `mgdf::engine` | Cria janela, renderer, fábrica de fontes, fábrica de texturas e adaptadores de input |
| `IFontFactory` / `IFont` | `mgdf::engine` | Carrega e renderiza fontes |
| `ITextureFactory` / `ITexture` | `mgdf::engine` | Carrega e renderiza texturas |
| `IMusic` / `ISound` | `mgdf::engine` | Toca músicas e efeitos sonoros |
| `DataParser` / `DataNode` | `mgdf::engine` | Interpreta arquivos de configuração em uma árvore abstrata |
| `ITextureLoader` | `mgdf::engine` | Resolve caminhos de textura em instâncias de `ITexture` |

Nenhuma dessas interfaces menciona SDL2, nlohmann ou qualquer outra biblioteca externa. Elas são expressas apenas com tipos da biblioteca padrão C++ e objetos de valor do MGDF (`Position`, `Rectangle`, `Color`, …).

## Os adaptadores no MGDF

| Pacote adaptador | Implementa | Depende de |
|------------------|-----------|------------|
| `mgdf-backend-sdl2` | `IRenderer`, `IWindow`, `IPlatformFactory`, `IFontFactory`, `ITextureFactory`, `IMusic`, `ISound`, `ITextureLoader`, `IDrawCommandHandler` (um por comando suportado), e adaptadores de input SDL | `mgdf::engine` + SDL2 |
| `mgdf-data-json` | `DataParser`, `DataNode` | `mgdf::engine` + nlohmann/json |

Adaptadores são **opcionais**. Um jogo que renderiza com SDL2, mas lê YAML em vez de JSON linka `mgdf-backend-sdl2` e `mgdf-data-json` não — e vice-versa. Uma simulação headless não linka nenhum dos dois.

## Por que isso importa na prática

### 1. Trocar o backend sem tocar no código do jogo

Isso garante que se possa ter o mesmo `Engine`, a mesma `Scene`, os mesmos componentes, mas uma plataforma diferente:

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

*(exemplos conceituais — em um jogo real você escolhe apenas um dos dois.)*

O `Engine` vê apenas a interface `IPlatformFactory`, mas não sabe qual adaptador está plugado.

### 2. Testar headless

Um teste que exercita o loop do jogo não precisa de janela. Você implementa uma `HeadlessPlatformFactory` que devolve `NullWindow`, `NullRenderer` e um `NullInputAdapter`, e o loop roda em velocidade total sem SDL2 no ambiente de CI.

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

Se seu jogo só precisa de `mgdf::domain` (ECS) e `mgdf::data::json` (para interpretar arquivos de configuração), ele não precisa de SDL2 instalada. Neste caso, o binário não precisa ter símbolos, bibliotecas dinâmicas ou requisitos da SDL2 em tempo de execução.

## Como implementar um novo backend

Para plugar uma nova biblioteca gráfica ou de áudio, basta implementar cada porta necessária. O conjunto mínimo:

1. **`IWindow`**: cria uma janela com tamanho e título requisitados e expõe uma forma de obter o handle nativo (se o backend precisar internamente).
2. **`IRenderer`**: implementa os quatro métodos puramente virtuais — `clear()`, `present()`, `setViewport()` e `setScale()`. Para cada comando concreto que o MGDF define (`DrawRectangleCommand`, `DrawCircleCommand`, `DrawPolygonCommand`, `DrawTextureCommand`, `DrawFontCommand`), implementa um `IDrawCommandHandler` e o registra via `registerHandler<T>()`.
3. **`IDrawCommandHandler`**: a interface tem um único método puramente virtual, `execute(const DrawCommand&)`. Normalmente se implementa uma classe por tipo de comando suportado pelo backend.
4. **`IPlatformFactory`**: cria janela, renderer, fábrica de fontes, fábrica de texturas, adaptadores de input e system adapter.
5. **Adaptadores de input**: traduzem eventos nativos (teclado, mouse, gamepad) para `DigitalInputEvent`, `AnalogInputEvent`, `WindowResizedEvent`, etc., e publicam no `EventBus`.

Um backend real fica assim:

```cpp
class MyRenderer : public mgdf::IRenderer
{
public:
   MyRenderer()
   {
      this->registerHandler<mgdf::DrawRectangleCommand>(
         std::make_unique<MyRectangleHandler>(/* ... */));
      this->registerHandler<mgdf::DrawCircleCommand>(
         std::make_unique<MyCircleHandler>(/* ... */));
      // ... um handler para cada comando suportado
   }

   void clear() override { /* limpa o framebuffer */ }
   void present() override { /* troca os buffers */ }
   void setViewport(const mgdf::Viewport& v) override { /* ... */ }
   void setScale(const mgdf::Position& s) override { /* ... */ }
};

class MyRectangleHandler : public mgdf::IDrawCommandHandler
{
public:
   void execute(const mgdf::DrawCommand& command) override
   {
      const auto& rect = static_cast<const mgdf::DrawRectangleCommand&>(command);
      // desenha o retângulo usando a API gráfica do backend
   }
};
```

O ponto importante: `draw()` **não** aparece na implementação do backend. Ele é herdado de `IRenderer` e apenas consulta o mapa de handlers para despachar o comando correto. Se o backend quer suportar um novo tipo de comando, ele registra um novo handler — não sobrescreve `draw()`.

Depois que todas as portas estão implementadas, um jogo pode linkar seu backend personalizado no lugar da SDL2 sem que a engine seja prejudicada.

## Como detectar uma porta quebrada

Uma porta que menciona uma biblioteca externa quebrou seu contrato. Por exemplo, se `IRenderer` algum dia incluir `<SDL.h>`, a abstração é violada. A regra de fiscalização da página [Design em Camadas](../layered-design/index.md) se aplica: `mgdf::engine` precisa compilar com `g++ -std=c++20` sozinha.

## Resumo

| Termo | Significado no MGDF |
|-------|---------------------|
| **Núcleo** | `mgdf::domain` + `mgdf::engine` |
| **Porta** | Uma interface pura em `mgdf::engine` (`IRenderer`, `IWindow`, …) |
| **Adaptador** | Uma implementação em pacote separado (`mgdf-backend-sdl2`, `mgdf-data-json`) |
| **Aplicação (seu jogo)** | O consumidor, que importa o núcleo e escolhe seus adaptadores |

Ports & Adapters é o que faz o MGDF ser um framework cujo núcleo é independente de qualquer ferramenta, biblioteca ou plataforma, embora ofereça ferramentas padronizadas para facilitar o trabalho de desenvolvedores iniciantes ou que simplesmente queiram focar no desenvolvimento das regras específicas do jogo.

## Próximo

- [ECS Explicado](../ecs-explained/index.md) — o padrão de projeto no coração de `mgdf::domain`.