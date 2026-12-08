# ADR 002 — Ports & Adapters

**Data**: 2026-12
**Status**: Aceito

## Contexto

O MGDF é um framework, não um jogo. Para ser utilizável por projetos com
diferentes plataformas, bibliotecas gráficas e formatos de dados, seu núcleo
não pode depender de nenhuma biblioteca específica. O contrário (um núcleo que
assume SDL2 ou JSON) forçaria todo consumidor a usar essas bibliotecas, ou a
fazer fork do framework.

O Macri Battle Stars original tinha esse problema: `GameScene`, `HUDScene` e os
loaders assumiam SDL2 e nlohmann/json sempre presentes. Extrair o framework
exigiu escolher um modelo de abstração.

## Decisão

Adotar **Ports & Adapters** (arquitetura hexagonal) como modelo principal de
integração.

- O **núcleo** (`mgdf::domain` + `mgdf::engine`) define apenas interfaces.
- Toda dependência externa é um **adaptador** em pacote separado.
- A engine consome interfaces; os adaptadores as implementam.
- Nenhum adaptador é obrigatório. Jogos linkam apenas os que usam.

O núcleo compila com uma toolchain C++20 crua. Os adaptadores puxam suas
próprias dependências (`SDL2`, `nlohmann/json`) transitivamente.

## Consequências

**Positivas:**

- ✅ **Portabilidade**: `mgdf::domain` compila em qualquer plataforma com
  toolchain C++20. `mgdf::engine` compila em qualquer lugar onde exista uma
  implementação de plataforma.
- ✅ **Testabilidade**: implementações mock headless permitem testes sem
  janela, em CI, em milissegundos.
- ✅ **Dependências opcionais**: um jogo que só precisa de ECS + JSON não puxa
  SDL2. Um servidor que só precisa de ECS não puxa JSON.
- ✅ **Substituibilidade**: trocar SDL2 por raylib exige uma linha no
  `main()` do jogo.

**Negativas:**

- ⚠️ **Mais código**: cada feature exige uma interface + pelo menos uma
  implementação. Um jogo que usa exatamente uma biblioteca paga o custo da
  abstração antecipadamente, mesmo que nunca troque.
- ⚠️ **Indireção**: ler a implementação SDL2 exige pular por
  `SDLRenderer → IRenderer`, o que atrasa o onboarding de novos
  contribuidores.
- ⚠️ **Caminhos sensíveis a desempenho exigem cuidado**: despacho virtual em
  loops apertados (ex.: por `DrawCommand`) tem custo. Mitigado por batching de
  comandos via `RenderQueue` e ordenação uma vez por frame.

**Neutras:**

- 🛈 As camadas de abstração adicionam um nível de profundidade de `#include`
  (`mgdf/backend/sdl2/...` vs `SDL.h`), pequeno custo de aprendizado para
  consumidores.

## Alternativas consideradas

### Framework de pacote único (core + SDL2 embutido)

Mais simples para consumidores. Rejeitado porque força SDL2 em todos e
impede o uso do framework em contextos headless ou especializados.

### Injeção de backend via template

`Engine<SDL2Backend>` em vez de `Engine{ IPBackend& }`. Rejeitado porque:
- Templates propagam por todo tipo na engine, tornando mensagens de erro
  ilegíveis.
- Tamanho do binário compilado explode se um jogo usa dois backends (ex.:
  editor + jogo).
- Troca de backend em runtime (feature comum em editores) se torna impossível.

### Sem abstração, flags de compilação

`#ifdef SDL2` em todo lugar. Rejeitado porque transforma cada arquivo-fonte
numa sopa de condicionais, quebra análise estática e não escala além de dois
backends.

## Fiscalização

- `domain/CMakeLists.txt` não tem `target_link_libraries` além da biblioteca
  padrão.
- `engine/CMakeLists.txt` linka apenas `mgdf::domain`.
- CI roda um job que faz grep por `<SDL`, `<nlohmann` nos fontes de
  `mgdf::engine` e falha se encontrar. Veja
  [Design em Camadas](../architecture/layered-design.md).

## Relacionados

- [ADR 001 — Domínio Puro](001-pure-domain.md)
- [ADR 003 — JSON Separado do Backend](003-json-separate-from-backend.md)
- [Ports & Adapters (arquitetura)](../architecture/ports-and-adapters.md)