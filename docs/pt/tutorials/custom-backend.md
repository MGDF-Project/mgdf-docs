# Backend Personalizado

O MGDF vem com um backend SDL2, mas o framework é projetado para que você
possa implementar o seu próprio. Este tutorial mostra como criar um backend
do zero — você verá exatamente quais portas implementar e como a engine as
consome.

## Por que escrever um backend personalizado?

- **Portabilidade**: usar MGDF em plataformas que a SDL2 não suporta
  (consoles, WebAssembly, dispositivos embarcados).
- **Desempenho**: trocar SDL2 por uma biblioteca mais especializada (bgfx,
  DirectX, Metal) num jogo em produção.
- **Teste headless**: rodar o loop do jogo em CI sem abrir janela.

## O que você realmente precisa implementar

A engine chama **oito interfaces**. Você não precisa de todas no primeiro dia
— um backend headless só precisa de três.

| Porta | Mínimo viável | Prioridade |
|-------|:-------------:|:----------:|
| `IWindow` | ✅ | Obrigatório |
| `IRenderer` | ✅ | Obrigatório |
| `IPlatformFactory` | ✅ | Obrigatório |
| `IFontFactory` / `IFont` | ⚠️ | Só se renderiza texto |
| `ITextureFactory` / `ITexture` | ⚠️ | Só se renderiza sprites |
| `IMusic` / `ISound` | ⚠️ | Só se toca áudio |
| `DataParser` / `DataNode` | ⚠️ | Só se lê configurações |
| `ITextureLoader` | ⚠️ | Só se usa loaders no estilo `WorldDrawer` |

Comece com um backend headless (IWindow + IRenderer + IPlatformFactory).
Adicione o resto quando precisar.

## Passo 1 — Esqueleto do projeto

```
mgdf-backend-headless/
├── include/mgdf/backend/headless/
│   ├── HeadlessWindow.h
│   ├── HeadlessRenderer.h
│   └── HeadlessPlatformFactory.h
├── src/
│   ├── HeadlessWindow.cpp
│   ├── HeadlessRenderer.cpp
│   └── HeadlessPlatformFactory.cpp
├── CMakeLists.txt
└── README.md
```

Cada header fica em `include/mgdf/backend/<nome>/` para que consumidores
escrevam:

```cpp
#include <mgdf/backend/headless/HeadlessPlatformFactory.h>
```

## Passo 2 — Implemente `IWindow`

A interface é intencionalmente fina. Confira
`mgdf/engine/interfaces/IWindow.h` para a assinatura exata; uma implementação
típica guarda tamanho e título:

```cpp
// include/mgdf/backend/headless/HeadlessWindow.h
#pragma once

#include <mgdf/engine/interfaces/IWindow.h>

namespace mgdf::backend::headless
{
    class HeadlessWindow : public mgdf::IWindow
    {
    public:
        explicit HeadlessWindow(const mgdf::WindowSettings& settings);

        mgdf::Dimension2D size() const override { return this->currentSize; }
        void resize(mgdf::Dimension2D newSize) override { this->currentSize = newSize; }
        void* nativeHandle() const override { return nullptr; }

    private:
        mgdf::Dimension2D currentSize;
    };
}
```

```cpp
// src/HeadlessWindow.cpp
#include "mgdf/backend/headless/HeadlessWindow.h"

namespace mgdf::backend::headless
{
    HeadlessWindow::HeadlessWindow(const mgdf::WindowSettings& settings)
        : currentSize{ settings.width, settings.height }
    {}
}
```

## Passo 3 — Implemente `IRenderer`

O renderer recebe um fluxo de `DrawCommand`s e faz *algo* com eles. Num
backend headless, "faz algo" pode ser "conta comandos":

```cpp
// include/mgdf/backend/headless/HeadlessRenderer.h
#pragma once

#include <mgdf/engine/interfaces/IRenderer.h>

namespace mgdf::backend::headless
{
    class HeadlessRenderer : public mgdf::IRenderer
    {
    public:
        void draw(const mgdf::DrawCommand& command) override;
        void clear() override;
        void present() override;
        void setViewport(const mgdf::Viewport& viewport) override;
        void setScale(const mgdf::Position& scale) override;

        std::size_t drawCallCount() const { return this->drawCalls; }
        std::size_t lastFrameClears() const { return this->clearCount; }

    private:
        std::size_t drawCalls  = 0;
        std::size_t clearCount = 0;
        mgdf::Viewport viewport{};
        mgdf::Position scale{1.f, 1.f};
    };
}
```

```cpp
// src/HeadlessRenderer.cpp
#include "mgdf/backend/headless/HeadlessRenderer.h"

namespace mgdf::backend::headless
{
    void HeadlessRenderer::draw(const mgdf::DrawCommand&)
    {
        ++this->drawCalls;
    }

    void HeadlessRenderer::clear()      { ++this->clearCount; }
    void HeadlessRenderer::present()    {}
    void HeadlessRenderer::setViewport(const mgdf::Viewport& v) { this->viewport = v; }
    void HeadlessRenderer::setScale(const mgdf::Position& s)    { this->scale    = s; }
}
```

Um backend real faria switch em `command.type()` e cast para o comando
concreto (`DrawRectangleCommand`, `DrawCircleCommand`, …). O padrão
`registerHandler<T>()` da SDL2 é boa referência:

```cpp
// Esboço de backend real (estilo SDL2)
void MyRenderer::draw(const mgdf::DrawCommand& command)
{
    if (command.type() == typeid(mgdf::DrawRectangleCommand))
    {
        const auto& rect = static_cast<const mgdf::DrawRectangleCommand&>(command);
        // desenha retângulo...
    }
    else if (command.type() == typeid(mgdf::DrawCircleCommand))
    {
        // ...
    }
}
```

## Passo 4 — Implemente `IPlatformFactory`

A factory é o ponto de entrada. A engine a chama uma vez na inicialização, e
ela retorna implementações concretas:

```cpp
// include/mgdf/backend/headless/HeadlessPlatformFactory.h
#pragma once

#include <mgdf/engine/interfaces/IPlatformFactory.h>

namespace mgdf::backend::headless
{
    class HeadlessPlatformFactory : public mgdf::IPlatformFactory
    {
    public:
        std::unique_ptr<mgdf::IWindow>   createWindow(const mgdf::WindowSettings&) override;
        std::unique_ptr<mgdf::IRenderer> createRenderer(mgdf::IWindow&) override;

        // Opcional: retorne nullptr para o que não implementar ainda.
        std::unique_ptr<mgdf::IFontFactory>    createFontFactory()    override { return nullptr; }
        std::unique_ptr<mgdf::ITextureFactory> createTextureFactory() override { return nullptr; }
        std::unique_ptr<mgdf::IMusic>          createMusic(const std::string&) override { return nullptr; }
        std::unique_ptr<mgdf::ISound>          createSound(const std::string&) override { return nullptr; }
    };
}
```

```cpp
// src/HeadlessPlatformFactory.cpp
#include "mgdf/backend/headless/HeadlessPlatformFactory.h"
#include "mgdf/backend/headless/HeadlessWindow.h"
#include "mgdf/backend/headless/HeadlessRenderer.h"

namespace mgdf::backend::headless
{
    std::unique_ptr<mgdf::IWindow>
    HeadlessPlatformFactory::createWindow(const mgdf::WindowSettings& settings)
    {
        return std::make_unique<HeadlessWindow>(settings);
    }

    std::unique_ptr<mgdf::IRenderer>
    HeadlessPlatformFactory::createRenderer(mgdf::IWindow&)
    {
        return std::make_unique<HeadlessRenderer>();
    }
}
```

Retornar `nullptr` para portas que você não implementa é válido **desde que a
engine nunca as chame**. Se sua cena nunca renderiza texto,
`createFontFactory` pode retornar `nullptr` para sempre.

## Passo 5 — Plugar na engine

A engine vê apenas `IPlatformFactory`, então o código do jogo é idêntico ao
caso SDL2 exceto pelo include:

```cpp
#include <mgdf/engine/core/Engine.h>
#include <mgdf/backend/headless/HeadlessPlatformFactory.h>

int main()
{
    mgdf::backend::headless::HeadlessPlatformFactory platform;
    mgdf::data::json::JsonDataParser                parser;

    mgdf::WindowSettings settings{
        .width  = 800,
        .height = 600,
        .title  = "Headless Test"
    };

    mgdf::Engine engine{ platform, parser, settings };
    engine.scenes().push<MyScene>();
    engine.run();
}
```

## Passo 6 — CMakeLists.txt

```cmake
cmake_minimum_required(VERSION 3.20)
project(mgdf-backend-headless VERSION 0.1.0 LANGUAGES CXX)

set(CMAKE_CXX_STANDARD 20)
set(CMAKE_CXX_STANDARD_REQUIRED ON)

find_package(mgdf 0.1 REQUIRED)

add_library(mgdf-backend-headless)
add_library(mgdf::backend::headless ALIAS mgdf-backend-headless)

target_sources(mgdf-backend-headless PRIVATE
    src/HeadlessWindow.cpp
    src/HeadlessRenderer.cpp
    src/HeadlessPlatformFactory.cpp
)

target_include_directories(mgdf-backend-headless PUBLIC
    $<BUILD_INTERFACE:${PROJECT_SOURCE_DIR}/include>
)

target_link_libraries(mgdf-backend-headless PUBLIC mgdf::engine)
```

Esse é o backend inteiro. Sem dependência externa, sem `find_package(SDL2)`,
nada. Compila com `g++ -std=c++20` sozinho.

## Passo 7 — Teste

Como o backend é trivial, você pode testá-lo com os próprios testes da engine.
Um smoke test típico:

```cpp
TEST_CASE("Backend headless roda uma cena")
{
    mgdf::backend::headless::HeadlessPlatformFactory platform;
    mgdf::backend::sdl2::JsonDataParser              parser;   // se JSON estiver disponível
    mgdf::WindowSettings settings{ .width = 640, .height = 480, .title = "t" };

    mgdf::Engine engine{ platform, parser, settings };
    engine.scenes().push<SmokeScene>();
    engine.runOnce();   // hipotético: um frame, sem loop

    // nada crashou — a asserção inteira é essa
    REQUIRE(true);
}
```

Se `runOnce()` não existe ainda, `run()` com uma cena que encerra depois de um
frame também funciona.

## Quando transformar em repositório separado

Um backend que depende de uma biblioteca externa (SDL2, raylib, OpenGL) deve
ser um pacote próprio — veja
[`mgdf-backend-sdl2`](https://github.com/MGDF-Project/mgdf-backend-sdl2).
Um backend **sem dependência externa** (headless, terminal, ASCII) pode viver
dentro de `mgdf-core` como `mgdf::backend::headless`, já que não viola a regra
de camadas (usa só a biblioteca padrão).

A decisão repousa numa pergunta: **o backend puxa alguma dependência que
`mgdf-core` já não tem?** Se sim → pacote separado. Se não → pode viver no core.

## Checklist

- [ ] Todas as interfaces obrigatórias (`IWindow`, `IRenderer`,
      `IPlatformFactory`) implementadas
- [ ] Interfaces opcionais implementadas ou stub com `nullptr`
- [ ] Engine roda com o novo backend sem mudanças no código da engine
- [ ] Sem `#include` de internals de `mgdf::domain` ou `mgdf::engine` — só
      headers públicos
- [ ] `find_package(mgdf 0.1 REQUIRED)` no `CMakeLists.txt`
- [ ] Documentado com um `README.md` explicando os recursos suportados

## Resumo

| Passo | O que você escreve |
|-------|--------------------|
| 1 | `IWindow` (ciclo de vida da janela) |
| 2 | `IRenderer` (dispatch de draw commands) |
| 3 | `IPlatformFactory` (cria as duas acima) |
| 4 | Portas opcionais (fontes, texturas, áudio, parser) |
| 5 | Plugar no `Engine` — uma linha |
| 6 | Target CMake, linkar `mgdf::engine` |
| 7 | Testar com o mock headless |

Escrever um backend leva algumas horas para a versão mínima viável e alguns
dias para uma versão completa. A recompensa é portabilidade: seu jogo roda
onde quer que você tenha um backend.