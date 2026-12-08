# ADR 003 — JSON Separado do Backend

**Data**: 2026-12
**Status**: Aceito

## Contexto

O Macri Battle Stars original juntava **SDL2** e **nlohmann/json** na mesma
camada (`src/platform/`). Era conveniente: um único diretório de includes, um
único target de build, um único passo de instalação. Mas amarrou duas
preocupações ortogonais:

- **Gráficos / input / áudio** — SDL2 é a escolha natural para um runtime de
  jogo 2D.
- **Parsing de configuração** — JSON é o formato em que os assets do jogo são
  escritos.

Não têm relação. Um jogo que renderiza com raylib ainda pode parsear JSON. Um
servidor que só parseia JSON pode não ter biblioteca gráfica nenhuma. Uma
ferramenta que envia assets pode parsear JSON e renderizar headless. As duas
preocupações não pertencem ao mesmo pacote.

Além disso, empacotá-las juntas envia a mensagem errada: um consumidor que só
quer JSON é forçado a instalar SDL2 (e suas dependências transitivas: libpng,
freetype, opus, etc.), e vice-versa.

## Decisão

Separar as duas preocupações em **dois pacotes independentes**:

- `mgdf-backend-sdl2` — implementação SDL2 de `IRenderer`, `IWindow`,
  `IFontFactory`, `ITextureFactory`, `IMusic`, `ISound`, `ITextureLoader`, e
  adaptadores de input.
- `mgdf-data-json` — implementação nlohmann/json de `DataParser` e
  `DataNode`.

Ambos vivem sob as interfaces de `mgdf::engine`. Nenhum depende do outro.
Consumidores linkam apenas o que precisam.

## Consequências

**Positivas:**

- ✅ **Menor pegada de dependência**: um jogo que usa SDL2 mas prefere YAML
  instala SDL2 sem nlohmann. Uma ferramenta headless instala nlohmann sem
  SDL2.
- ✅ **Versionamento independente**: uma atualização do parser JSON não exige
  rebuild ou re-tag do backend SDL2. Cada pacote segue seu próprio SemVer.
- ✅ **Equipes diferentes podem ser donas**: um especialista em backend pode
  manter `mgdf-backend-sdl2` enquanto um engenheiro de ferramentas mantém
  `mgdf-data-json`.
- ✅ **Mensagens de erro mais claras**: se um erro de link menciona
  `SDL2_mixer`, fica óbvio qual pacote está faltando. Com um backend
  empacotado, o erro poderia ter origem no código de JSON (ex.: um
  `DataParser` que por acaso usa o filesystem da SDL2).
- ✅ **Liberdade de formato**: adicionar `mgdf-data-yaml` ou `mgdf-data-toml`
  é trivial e não toca no backend SDL2.

**Negativas:**

- ⚠️ **Dois passos de instalação**: um jogo que usa os dois precisa
  `find_package(mgdf-backend-sdl2)` **e** `find_package(mgdf-data-json)`.
  Mitigado por um repositório `mgdf-game-template` com tudo pré-configurado.
- ⚠️ **Dois exports de CMake**: `mgdf-backend-sdl2-targets.cmake` e
  `mgdf-data-json-targets.cmake`. Consumidores precisam dos dois. Mesma
  mitigação.
- ⚠️ **Dois `CHANGELOG.md`**: usuários precisam conferir dois arquivos.
  Mitigado pelo changelog agregado no site de docs.

**Neutras:**

- 🛈 Ambos os pacotes dependem de `mgdf::engine` (pelos headers de interface).
  Isso é esperado: são implementações de portas da engine.

## Alternativas consideradas

### Pacote único `mgdf-platform`

Empacotar SDL2 e JSON juntos. Rejeitado: viola o princípio de ortogonalidade
acima. Forçaria todo consumidor a instalar os dois. Enviaria o sinal errado
sobre quais são as dependências do framework.

### Backend dentro de `mgdf-core`

Incluir o backend SDL2 diretamente em `mgdf::engine`. Rejeitado: viola
[ADR 002 — Ports & Adapters](002-ports-and-adapters.md). A engine precisa se
manter agnóstica de backend.

### Parser JSON dentro de `mgdf-core`

Incluir nlohmann/json em `mgdf::engine`. Rejeitado pelo mesmo motivo: a engine
passaria a depender de uma biblioteca de terceiros, quebrando a garantia de
"C++20 puro" para `mgdf::engine`.

### Parser JSON como parte do backend

Empacotar nlohmann dentro de `mgdf-backend-sdl2`. Rejeitado: força todo
consumidor do backend SDL2 a instalar nlohmann. Também acopla a implementação
de `DataParser` à stack gráfica, o que não faz sentido conceitual.

## Como a separação aparece na prática

`mgdf-backend-sdl2/CMakeLists.txt`:

```cmake
find_package(mgdf 0.1 REQUIRED)
find_package(SDL2 REQUIRED)
find_package(SDL2_image REQUIRED)
find_package(SDL2_ttf REQUIRED)
find_package(SDL2_mixer REQUIRED)
target_link_libraries(mgdf-backend-sdl2 PUBLIC mgdf::engine SDL2::SDL2 ...)
```

`mgdf-data-json/CMakeLists.txt`:

```cmake
find_package(mgdf 0.1 REQUIRED)
target_include_directories(mgdf-data-json SYSTEM PUBLIC
    ${PROJECT_SOURCE_DIR}/external/nlohmann/include
)
target_link_libraries(mgdf-data-json PUBLIC mgdf::engine)
```

Um jogo que usa os dois:

```cmake
find_package(mgdf 0.1 REQUIRED)
find_package(mgdf-backend-sdl2 0.1 REQUIRED)
find_package(mgdf-data-json 0.1 REQUIRED)

target_link_libraries(mygame PRIVATE
    mgdf::engine
    mgdf::backend::sdl2
    mgdf::data::json
)
```

## Fiscalização

- `mgdf-backend-sdl2` não pode `#include <nlohmann/...>`.
- `mgdf-data-json` não pode `#include <SDL2/...>` ou `<SDL.h>`.
- Ambas as pipelines de CI fazem grep pelos includes proibidos e falham em
  caso de correspondência.

## Relacionados

- [ADR 002 — Ports & Adapters](002-ports-and-adapters.md)
- [Design em Camadas](../architecture/layered-design.md)
- [Ports & Adapters (arquitetura)](../architecture/ports-and-adapters.md)