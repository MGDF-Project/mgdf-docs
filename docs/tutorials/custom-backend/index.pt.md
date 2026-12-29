# Backend Personalizado

O MGDF vem com um repositório backend SDL2 pronto para uso, mas o framework é projetado para que você possa implementar o seu próprio backend caso o queira. Este tutorial mostra como criar um backend, quais portas implementar e como a engine as consome.

## Por que escrever um backend personalizado?

- **Portabilidade**: usar MGDF em plataformas que a SDL2 não suporta (consoles, WebAssembly, dispositivos embarcados).
- **Desempenho**: trocar SDL2 por uma biblioteca mais especializada (bgfx, DirectX, Metal) num jogo em produção.
- **Teste headless**: rodar o loop do jogo em CI sem abrir janela.

## O que você realmente precisa implementar

A engine chama **oito interfaces**, mas nem todas elas são essenciais para o começo do projeto. Um backend headless só precisa de três dessas interfaces.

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

Comece com um backend headless (IWindow + IRenderer + IPlatformFactory) e adicione o resto no decorrer do projeto, conforme se faça necessário.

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
├── tests/                        ← dentro do pacote, não à parte
│   ├── CMakeLists.txt
│   └── smoke_test.cpp
├── CMakeLists.txt
└── README.md
```

Cada header fica em `include/mgdf/backend/<nome>/` para que consumidores escrevam:

```cpp
#include <mgdf/backend/headless/HeadlessPlatformFactory.h>
```

Os testes ficam em `tests/`, **dentro** do pacote, espelhando a estrutura do projeto Macri Battle Stars original. Cada pacote carrega o próprio `tests/` contendo os testes específicos da camada.

## Passo 2 — Implemente `IWindow`

A interface é intencionalmente fina, contendo apenas os métodos necessários para a implementação. Confira `mgdf/engine/interfaces/IWindow.h` para a assinatura exata; uma implementação típica guarda tamanho, título e outros dados essenciais:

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
    HeadlessWindow::HeadlessWindow(const mgdf::WindowSettings& settings) :
        currentSize{ settings.width, settings.height } {}
}
```

## Passo 3 — Implemente `IRenderer`

O renderer recebe um fluxo de `DrawCommand`s e faz *algo* com eles. Em um backend headless, "fazer algo" pode ser apenas contar os comandos.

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
    void HeadlessRenderer::draw(const mgdf::DrawCommand&) { ++this->drawCalls; }

    void HeadlessRenderer::clear() { ++this->clearCount; }
    void HeadlessRenderer::present() {}
    void HeadlessRenderer::setViewport(const mgdf::Viewport& v) { this->viewport = v; }
    void HeadlessRenderer::setScale(const mgdf::Position& s) { this->scale = s; }
}
```

> ⚠️ **Este é um caso especial para mocks.** O `HeadlessRenderer` sobrescreve `draw()` diretamente porque não se importa com o tipo dos comandos — só precisa contar. Um backend **real** que vai desenhar de fato **não** sobrescreve `draw()`; em vez disso, usa o mecanismo de handlers descrito a seguir.

### O padrão para backends reais: `registerHandler<T>()`

O `IRenderer` já traz o mecanismo de despacho pronto. Na classe base, `draw()` está implementado como:

```cpp
// herança — não precisa ser sobrescrito
void IRenderer::draw(const mgdf::DrawCommand& command)
{
    auto it = this->handlers.find(command.type());
    if (it != this->handlers.end()) it->second->execute(command);
}
```

Cada backend real **implementa um `IDrawCommandHandler` por tipo de comando suportado** e os registra no construtor do renderer:

```cpp
// O renderer real — não sobrescreve draw(), nem registra handlers
class MyRenderer : public mgdf::IRenderer
{
public:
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

// Composition root: onde a factory monta o renderer e decide o que ele suporta.
// Para adicionar um novo comando, é AQUI que a linha entra — nunca em MyRenderer.
std::unique_ptr<mgdf::IRenderer>
MyPlatformFactory::createRenderer(mgdf::IWindow&)
{
    auto renderer = std::make_unique<MyRenderer>();

    renderer->registerHandler<mgdf::DrawRectangleCommand>(std::make_unique<MyRectangleHandler>(/* ... */));
    renderer->registerHandler<mgdf::DrawCircleCommand>(std::make_unique<MyCircleHandler>(/* ... */));
    // ... um handler por comando suportado

    return renderer;
}
```

**Por que não um `if-else` em `command.type()` no `draw()`?**

O `Renderer` **não decide o que desenhar** — isso é responsabilidade dos `RenderFormats` na camada de jogo, que produzem `DrawCommand`s a partir dos componentes. Ao `Renderer` cabe apenas **despachar** cada comando recebido para a lógica apropriada. Um `if-else` em `command.type()` dentro do renderer teria três problemas:

1. **Acopla o renderer a cada tipo de comando** — adicionar um novo comando (ex.: `DrawPolygonCommand`) exigiria recompilar o renderer.
2. **Duplica o dispatch em cada backend** — SDL2, raylib e headless reimplementariam o mesmo switch.
3. **Impede extensão por terceiros** — um jogo que define um comando próprio não consegue adicionar suporte sem editar o renderer do framework.

O `registerHandler<T>()` inverte a dependência: o renderer é uma **tabela de estratégias** preenchida pelo backend. Adicionar um comando é registrar um handler novo. O `draw()` da base nunca precisa mudar.

O `static_cast` dentro do handler é seguro porque `registerHandler<T>` garantiu que aquele handler só será chamado para comandos daquele tipo.

## Passo 4 — Implemente `IPlatformFactory`

A factory é o ponto de entrada. A engine a chama uma vez na inicialização, e ela retorna implementações concretas:

```cpp
// include/mgdf/backend/headless/HeadlessPlatformFactory.h
#pragma once

#include <mgdf/engine/interfaces/IPlatformFactory.h>

namespace mgdf::backend::headless
{
    class HeadlessPlatformFactory : public mgdf::IPlatformFactory
    {
    public:
        std::unique_ptr<mgdf::IWindow> createWindow(const mgdf::WindowSettings&) override;
        std::unique_ptr<mgdf::IRenderer> createRenderer(mgdf::IWindow&) override;

        // Opcional: retorne nullptr para o que não implementar ainda.
        std::unique_ptr<mgdf::IFontFactory> createFontFactory() override { return nullptr; }
        std::unique_ptr<mgdf::ITextureFactory> createTextureFactory() override { return nullptr; }
        std::unique_ptr<mgdf::IMusic> createMusic(const std::string&) override { return nullptr; }
        std::unique_ptr<mgdf::ISound> createSound(const std::string&) override { return nullptr; }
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
    { return std::make_unique<HeadlessWindow>(settings); }

    std::unique_ptr<mgdf::IRenderer>
    HeadlessPlatformFactory::createRenderer(mgdf::IWindow&)
    { return std::make_unique<HeadlessRenderer>(); }
}
```

Retornar `nullptr` para portas que você não implementa é válido **desde que a engine nunca as chame**. Se sua cena nunca renderiza texto, `createFontFactory` pode retornar `nullptr` para sempre.

## Passo 5 — Plugar na engine

A engine vê apenas `IPlatformFactory`, então o código do jogo é idêntico ao caso SDL2 exceto pelo include:

```cpp
#include <mgdf/engine/core/Engine.h>
#include <mgdf/backend/headless/HeadlessPlatformFactory.h>
#include <mgdf/data/json/JsonDataParser.h>

int main()
{
    mgdf::backend::headless::HeadlessPlatformFactory platform;
    mgdf::data::json::JsonDataParser                parser;

    mgdf::WindowSettings settings{
        .width  = 800, .height = 600,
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

Esse é o backend inteiro. Sem dependência externa, sem `find_package(SDL2)` ou qualquer coisa do tipo. A ideia é que o repositório compile com `g++ -std=c++20` sozinho.

## Passo 7 — Teste

Como o backend é trivial, você pode testá-lo com um smoke test no próprio `tests/` do pacote (`mgdf-backend-headless/tests/smoke_test.cpp`). Um exemplo típico:

```cpp
// mgdf-backend-headless/tests/smoke_test.cpp
#include <mgdf/engine/core/Engine.h>
#include <mgdf/backend/headless/HeadlessPlatformFactory.h>
#include <mgdf/data/json/JsonDataParser.h>

#include <catch2/catch_test_macros.hpp>

TEST_CASE("Backend headless roda uma cena")
{
    mgdf::backend::headless::HeadlessPlatformFactory platform;
    mgdf::data::json::JsonDataParser                parser;   // dependência de teste
    mgdf::WindowSettings settings{ .width = 640, .height = 480, .title = "t" };

    mgdf::Engine engine{ platform, parser, settings };
    engine.scenes().push<SmokeScene>();
    engine.runOnce();   // hipotético: um frame, sem loop

    // nada crashou — a asserção inteira é essa
    REQUIRE(true);
}
```

**Nota sobre dependências de teste.** O `Engine` exige um `DataParser` (é o segundo argumento do construtor). Para o smoke test do backend headless, você tem duas opções: linkar `mgdf-data-json` como dependência **apenas de teste** (é o que o exemplo acima faz), ou implementar um stub de `DataParser` em `mgdf-backend-headless/tests/support/` para manter o pacote totalmente livre de dependências externas mesmo em teste. A segunda opção é preferível se você quiser que o pacote headless permaneça 100% stdlib-only, incluindo seus testes.

Se `runOnce()` não existe ainda, `run()` com uma cena que encerra depois de um frame também funciona.

## Por que todo backend vive em pacote próprio

O critério arquitetural é o **papel**, não o **peso**:

| Papel | Onde vive | Exemplos |
|-------|-----------|----------|
| **Porta** (interface) | `mgdf-core` (`mgdf::engine`) | `IRenderer`, `IWindow` |
| **Adaptador** (implementação) | Pacote próprio, `<pacote>/include/` + `<pacote>/src/` | `mgdf-backend-sdl2`, `mgdf-backend-headless` |
| **Test double** (mock, stub, fake) | `<pacote>/tests/support/`, dentro do pacote que testa | `NullRenderer`, `FakePlatformFactory` |
| **Teste unitário** | `<pacote>/tests/` | Testes de `Entity`, `World`, `SDLRenderer` |

`mgdf-backend-headless`, se você decidir publicá-lo, é um pacote separado como `mgdf-backend-sdl2` — não um módulo dentro de `mgdf-core`. O fato de ele não depender de nada além da biblioteca padrão o torna **barato de instalar**, não **parte do core**. Zero dependências é uma propriedade do adaptador, não um critério de localização.

### Adaptador vs. test double

Essa distinção importa:

- Um **adaptador** (mesmo headless) é um artefato **distribuível**. Outros projetos dependem dele. Vive em pacote próprio, com SemVer próprio, e é escolhido explicitamente pelo consumidor.
- Um **test double** é um artefato **interno de teste**. Isola um pacote de suas dependências externas durante a execução dos testes unitários. Vive em `<pacote>/tests/support/` — dentro do pacote que o usa —, não é distribuído e não é importável por consumidores.

Manter a separação evita dois problemas:

1. **Ciclo de dependência**: se `mgdf-core` dependesse de `mgdf-backend-headless` para seus testes, e este dependesse de `mgdf-core` (para as interfaces), haveria ciclo. Test doubles quebram esse ciclo porque vivem dentro do próprio `mgdf-core`, sem dependência externa.
2. **Contrato do core**: consumidores esperam que `mgdf::engine` contenha apenas interfaces — nada de implementações. Um `HeadlessRenderer` dentro do core quebraria essa expectativa.

### Testes: dentro de cada pacote, nunca um pacote à parte

Em nenhum lugar da arquitetura MGDF existe um pacote de testes. `tests/` é sempre uma pasta **dentro** de um pacote, com subpastas por módulo:

```
mgdf-core/
└── tests/
    ├── domain/
    ├── engine/
    └── support/         ← test doubles do core

mgdf-backend-sdl2/
└── tests/
    ├── sdl/             ← testes do backend
    └── support/         ← mocks específicos do backend SDL

mgdf-data-json/
└── tests/
    └── json/            ← testes do parser JSON
```

Isso espelha o Macri Battle Stars original (que tinha um `tests/` na raiz do monorepo com subpastas por camada), adaptado à divisão em pacotes: cada unidade de distribuição carrega seus próprios testes, e dentro dele o agrupamento é por módulo. O jogo (`mgdf-fighters` ou similar) também terá seu próprio `tests/`, separado dos testes dos pacotes do framework.

### Este tutorial é um exercício, não um pacote oficial

`mgdf-backend-headless` **não** faz parte da release inicial do MGDF (v0.1.0). A lista oficial de pacotes é `mgdf-core`, `mgdf-backend-sdl2` e `mgdf-data-json`, e está documentada em [Contribuindo](../../contributing/index.md) e na [Visão Geral da Arquitetura](../../architecture/overview/index.md).

O tutorial usa headless como exemplo porque é o backend mais simples possível — zero dependências externas, cabendo em ~50 linhas. Se você quiser publicá-lo como pacote oficial no futuro, ele entra como um **quarto** repositório na organização, seguindo exatamente o mesmo padrão do `mgdf-backend-sdl2`. Por ora, trate o código abaixo como um exercício que você pode adotar ou não.

## Checklist

- [ ] Todas as interfaces obrigatórias (`IWindow`, `IRenderer`, `IPlatformFactory`) implementadas
- [ ] Interfaces opcionais implementadas ou stub com `nullptr`
- [ ] Engine roda com o novo backend sem mudanças no código da engine
- [ ] Sem `#include` de internals de `mgdf::domain` ou `mgdf::engine` — só headers públicos
- [ ] `find_package(mgdf 0.1 REQUIRED)` no `CMakeLists.txt`
- [ ] Testes em `<pacote>/tests/` (não em pacote separado)
- [ ] Documentado com um `README.md` explicando os recursos suportados

## Resumo

| Passo | O que você escreve |
|-------|--------------------|
| 1 | Esqueleto do projeto (`include/`, `src/`, `tests/`) |
| 2 | `IWindow` (ciclo de vida da janela) |
| 3 | `IRenderer` + `IDrawCommandHandler`s registrados via `registerHandler<T>()` |
| 4 | `IPlatformFactory` (cria as duas acima) |
| 5 | Portas opcionais (fontes, texturas, áudio, parser) |
| 6 | Plugar no `Engine` — uma linha |
| 7 | Target CMake, linkar `mgdf::engine` |
| 8 | Smoke test em `tests/` do próprio pacote |

Escrever um backend leva algumas horas para a versão mínima viável e alguns dias para uma versão completa. A recompensa é portabilidade: seu jogo roda onde quer que você tenha um backend.