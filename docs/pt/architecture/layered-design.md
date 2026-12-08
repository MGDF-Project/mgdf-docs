# Design em Camadas

Esta página explica **por que** o MGDF é estruturado em camadas, o que cada
camada garante e como manter a estrutura saudável à medida que o framework e
os jogos evoluem.

## O problema que as camadas resolvem

Sem camadas, um código de jogo tende a virar uma *grande bola de lama*: o
código de renderização conhece as regras de jogo, as regras de jogo conhecem o
sistema de arquivos, o sistema de arquivos conhece a janela, e assim por
diante. Mudar uma coisa quebra três outras.

Camadas resolvem isso impondo uma **dependência direcional**: cada camada
conhece apenas as camadas abaixo. Isso significa:

- Você pode substituir uma camada sem tocar nas de cima.
- Você pode testar uma camada isoladamente (sem abrir janela para testar o ECS).
- Você consegue raciocinar sobre uma camada sem carregar o projeto todo na cabeça.

## As três garantias

### 1. `mgdf::domain` é portátil

A camada `domain` compila com uma toolchain C++20 pura. Sem SDL2, sem
nlohmann, sem OpenGL, sem sistema de arquivos, sem threads. Compila no Linux,
no Windows, no macOS e até em ambientes freestanding como consoles ou
WebAssembly.

**Por que importa**: você pode prototipar uma simulação baseada em ECS num
arquivo único `g++ -std=c++20 main.cpp`. Pode distribuí-la como biblioteca
educacional. Pode testá-la em velocidade total.

**Como é garantido**: `domain/CMakeLists.txt` não tem chamadas a
`target_link_libraries` além de headers padrão. Não há como introduzir uma
dependência sem quebrar o build.

### 2. `mgdf::engine` é agnóstica de backend

A camada `engine` define as **ports** (interfaces) — `IRenderer`, `IWindow`,
`IPlatformFactory`, `DataParser`, `IFont`, `ITexture` — e conduz o loop do
jogo sem saber qual backend está plugado.

**Por que importa**: a mesma engine funciona com SDL2, raylib, GLFW ou um mock
headless. A lógica do seu jogo não depende de nenhuma biblioteca específica.

**Como é garantido**: `engine/CMakeLists.txt` linka apenas `mgdf::domain`.
Nunca linka SDL2 nem nlohmann. Qualquer header de backend em `engine/` é um
bug.

### 3. Backends são opcionais e substituíveis

`mgdf-backend-sdl2` e `mgdf-data-json` são pacotes separados. Um jogo que não
usa SDL2 não a linka. Um jogo que prefere YAML a JSON não linka
`mgdf-data-json`.

**Por que importa**: nenhuma dependência forçada. Um pipeline de CI pode rodar
testes headless (sem precisar de SDL2). Uma ferramenta de build pode parsear
arquivos de configuração com `mgdf-data-json` sem puxar código gráfico.

**Como é garantido**: cada backend é um target CMake separado, com seu próprio
`find_package`. Erros de link aparecem imediatamente se você esqueceu de
instalar um deles.

## O que "em camadas" **não** significa

Camadas **não são** uma estrutura de diretórios imposta de cima. São um
**conjunto de regras sobre dependências** que você impõe continuamente. Você
pode reorganizar diretórios como quiser; o que importa é que:

- Os `#include` fluem apenas de cima para baixo.
- `target_link_libraries` referencia apenas camadas inferiores.
- Headers públicos de camadas inferiores não vazam tipos das superiores.

## Como detectar uma violação

Rode estas checagens no CI, ou antes de cada release:

```bash
# 1. O domínio não pode incluir engine, backend ou SDL.
grep -rE '#include.*(<mgdf/engine/|<SDL|<nlohmann)' include/mgdf/domain/ src/domain/

# 2. A engine não pode incluir nenhum backend.
grep -rE '#include.*(<mgdf/backend/|<mgdf/data/|<SDL|<nlohmann)' include/mgdf/engine/ src/engine/

# 3. Nenhum arquivo deve incluir src/ ou caminhos relativos profundos.
grep -rE '#include "\.\./\.\./' include/ src/
```

Se qualquer uma delas retornar resultados, você tem um vazamento. Corrija antes
do merge.

## Mantendo as camadas saudáveis ao longo do tempo

Camadas decaem lentamente: cada PR individualmente parece razoável, mas 50 PRs
depois o grafo de dependências é uma bagunça. Para prevenir isso:

1. **Revise PRs contra a regra de dependência.** Um PR que adiciona `<SDL.h>`
   em `mgdf::engine` é um sinal vermelho, mesmo que "funcione localmente".
2. **Mantenha as checagens de CI acima vivas.** Elas devem falhar o build em
   caso de violação.
3. **Prefira novas interfaces a novas dependências concretas.** Se
   `mgdf::engine` precisa de algo que a biblioteca padrão não oferece, adicione
   uma interface (uma port) e deixe um backend implementá-la.
4. **Documente decisões em ADRs.** Quando você relaxar uma regra (ex.:
   "aceitamos nlohmann em `mgdf::data::json`, mas em nenhum outro lugar"),
   escreva um ADR explicando por quê. Contribuidores futuros precisam do
   contexto.

## Resumo

| Camada | Depende de | Garante |
|--------|-----------|---------|
| `mgdf::domain` | nada | Portabilidade, testabilidade, reúso |
| `mgdf::engine` | `mgdf::domain` | Independência de backend |
| Backends | `mgdf::engine` + lib externa | Opcionalidade, substituibilidade |
| Seu jogo | todas as acima | Liberdade total |

A disciplina de camadas é o que torna o framework utilizável fora de um único
jogo. Sem ela, o MGDF seria apenas "Macri Battle Stars, extraído". Com ela, o
MGDF é uma **engine reutilizável**.

## Próximo

- [Ports & Adapters](ports-and-adapters.md) — como o camamento possibilita a
  troca de backend na prática.