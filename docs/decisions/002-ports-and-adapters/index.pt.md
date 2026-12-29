# ADR 002 — Ports & Adapters

**Data**: 2026-12
**Status**: Aceito

## Contexto

O MGDF é um framework, não um jogo. Para ser utilizável por projetos com diferentes plataformas, bibliotecas gráficas e formatos de dados, seu núcleo não pode depender de nenhuma biblioteca específica. O contrário (um núcleo que assume SDL2 ou JSON) forçaria todo consumidor a usar essas bibliotecas, ou a fazer fork do framework.

O projeto Macri Battle Stars original era **monolítico no sentido de projeto e distribuição**. O código era organizado em diretórios por camada (`domain/`, `engine/`, `game/`, `platform/`) e até em targets CMake separados, mas tudo vivia em um único repositório, compilava em um único executável e instalava um único binário. SDL2 e nlohmann/json estavam ambas em `src/platform/`, sem separação, e não havia `install()` nem `find_package`, então consumidores externos não conseguiam reaproveitar o engine ou o ECS sem copiar o repositório inteiro. Isso dificultava a mutabilidade em quatro eixos:

- **Reaproveitamento**: usar apenas o ECS em outro projeto exigia copiar `src/domain/` e reconstruir o build do zero.
- **Testabilidade isolada**: rodar testes sem SDL exigia stubs manuais em `tests/stubs/`, porque não havia backend headless oficial.
- **Troca de implementação**: `src/game/` instanciava `SDLPlatformFactory` diretamente — trocar de backend exigia editar o código do jogo.
- **Evolução independente**: qualquer mudança em qualquer camada exigia recompilar tudo; não havia releases separadas para engine, backend ou parser.

Extrair o framework exigiu transformar essa organização arquitetural em **modularidade de distribuição**: pacotes publicáveis (`mgdf-core`, `mgdf-backend-sdl2`, `mgdf-data-json`), interfaces explícitas (Ports & Adapters) e um modelo de composição em que cada consumidor escolhe apenas as dependências que precisa.

## Decisão

Adotar **Ports & Adapters** (arquitetura hexagonal) como modelo principal de integração.

- O **núcleo** (`mgdf::domain` + `mgdf::engine`) define apenas interfaces.
- Toda dependência externa é um **adaptador** em pacote separado.
- A engine consome interfaces; os adaptadores as implementam. O `IRenderer` em particular delega o desenho de cada `DrawCommand` a um `IDrawCommandHandler` registrado pelo adaptador — o adaptador implementa os handlers, não o método `draw()` em si.
- Nenhum adaptador é obrigatório. Jogos linkam apenas os que usam.

O núcleo compila com uma toolchain C++20 crua. Os adaptadores puxam suas próprias dependências (`SDL2`, `nlohmann/json`) transitivamente.

## Consequências

**Positivas:**

- ✅ **Portabilidade**: `mgdf::domain` compila em qualquer plataforma com toolchain C++20. `mgdf::engine` compila em qualquer lugar onde exista uma implementação de plataforma.
- ✅ **Testabilidade**: implementações mock headless permitem testes sem janela, em CI, em milissegundos.
- ✅ **Dependências opcionais**: um jogo que só precisa de ECS + JSON não puxa SDL2. Um servidor que só precisa de ECS não puxa JSON.
- ✅ **Intercambialidade**: trocar SDL2 por raylib exige uma linha no `main()` do jogo.

**Negativas:**

- ⚠️ **Mais código**: cada feature exige uma interface + pelo menos uma implementação. Um jogo que usa exatamente uma biblioteca paga o custo da abstração antecipadamente, mesmo que nunca troque.
- ⚠️ **Indireção**: ler a implementação SDL2 exige pular por `SDLRenderer → IRenderer`, o que atrasa o onboarding de novos contribuidores.
- ⚠️ **Caminhos sensíveis a desempenho exigem cuidado**: despacho virtual em loops apertados (ex.: por `DrawCommand`) tem custo. Mitigado por batching de comandos via `RenderQueue` e ordenação uma vez por frame.

**Neutras:**

- 🛈 As camadas de abstração adicionam um nível de profundidade de `#include` (`mgdf/backend/sdl2/...` vs `SDL.h`), pequeno custo de aprendizado para consumidores.

## Alternativas consideradas

### Framework de pacote único (core + SDL2 embutido)

Mais simples para consumidores. Rejeitado porque força SDL2 em todos e impede o uso do framework em contextos headless ou especializados.

### Injeção de backend via template

`Engine<SDL2Backend>` em vez de
`Engine{ IPlatformFactory&, DataParser&, WindowSettings }`. Rejeitado porque:

- Templates propagam por todo tipo na engine, tornando mensagens de erro ilegíveis.
- Tamanho do binário compilado explode se um jogo usa dois backends (ex.: editor + jogo).
- Troca de backend em runtime (feature comum em editores) se torna impossível.

### Sem abstração, flags de compilação

Usar `#ifdef SDL2` / `#elif RAYLIB` em torno de **blocos de implementação**
para selecionar o backend em tempo de compilação. Rejeitado porque:

- Transforma cada arquivo-fonte numa sopa de condicionais. A análise estática (clangd, clang-tidy, IntelliSense) não sabe qual branch está ativo e reporta falsos positivos.
- Escala linearmente mal: com N backends e M arquivos, são N × M combinações de código que precisam ser testadas.
- Torna a troca de backend em runtime (comum em editores) impossível: a escolha acontece antes do binário existir.

> Include guards (`#ifndef HEADER_H` / `#define` / `#endif`) **não são** o que esta alternativa descreve — eles apenas evitam inclusão dupla de um mesmo header e não condicionam arquitetura. O MGDF usa include guards em todos os headers, e essa prática é ortogonal a esta decisão.

## Fiscalização

- `domain/CMakeLists.txt` não tem `target_link_libraries` além da biblioteca
  padrão.
- `engine/CMakeLists.txt` linka apenas `mgdf::domain`.
- CI roda dois jobs de verificação (`grep` sobre os fontes):
  - **`mgdf::domain`**: falha se encontrar `<mgdf/engine/`, `<mgdf/backend/`, `<mgdf/data/`, `<SDL` ou `<nlohmann`. Protege o [ADR 001](../001-pure-domain/index.md).
  - **`mgdf::engine`**: falha se encontrar `<mgdf/backend/`, `<mgdf/data/`, `<SDL` ou `<nlohmann`. Protege este ADR.

  Veja [Design em Camadas](../../architecture/layered-design/index.md) para o racional.

## Relacionados

- [ADR 001 — Domínio Puro](../001-pure-domain/index.md)
- [ADR 003 — JSON Separado do Backend](../003-json-separate-from-backend/index.md)
- [Ports & Adapters (arquitetura)](../../architecture/ports-and-adapters/index.md)