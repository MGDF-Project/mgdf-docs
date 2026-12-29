# Design em Camadas

Esta página explica o **porquê** do MGDF ser estruturado em camadas com responsabilidades distintas, o que cada camada garante e como manter a estrutura saudável à medida que o framework e os jogos evoluem.

## O problema que as camadas resolvem

Sem camadas, se torna mais difícil determinar o fluxo de dependências entre as classes e a responsabilidade de cada conjunto de classes no projeto. A arquitetura em camadas permite modularizar o projeto e, portanto, determinar uma responsabilidade única a cada módulo. Sem que se estabeleça essa arquitetura, a previsibilidade e o tamanho do impacto de mudanças arquiteturais se torna mais difícil de mensurar.

A arquitetura em camadas do MGDF resolve isso impondo uma **dependência direcional**: cada camada conhece apenas as camadas abaixo. Isso significa que:

- Você pode substituir uma camada sem tocar nas de cima.
- Você pode testar cada camada isoladamente.
- Você consegue raciocinar sobre uma camada sem se preocupar com as demais.

## As três garantias

### 1. `mgdf::domain` é portátil

A camada `domain` compila com uma toolchain C++20 pura, sem recorrer a qualquer dependência externa. É proposto que essa camada seja compilável em Sistemas Operacionais Linux e Windows, adotando padrões de C++ compatível com compiladores de ambos.

**Por que isso importa**: você pode prototipar uma simulação baseada em ECS num arquivo único `g++ -std=c++20 main.cpp`. Pode distribuí-la como biblioteca educacional. Pode testá-la em velocidade total.

**Como isso é garantido**: `domain/CMakeLists.txt` não tem chamadas a `target_link_libraries` além de headers padrão. Não há como introduzir uma dependência sem quebrar o build.

### 2. `mgdf::engine` é agnóstica de backend

A camada `engine` define as **ports** (interfaces) — `IRenderer`, `IWindow`, `IPlatformFactory`, `DataParser`, `IFont`, `ITexture` — e conduz o loop do jogo. Não importa à camada qual backend está conectado.

**Por que importa**: a mesma engine funciona com SDL2, raylib, GLFW ou um mock headless. A lógica do seu jogo não depende de nenhuma biblioteca específica.

**Como é garantido**: `engine/CMakeLists.txt` linka apenas `mgdf::domain`. SDL2, nlohmann ou qualquer biblioteca externa não é reconhecida. Qualquer header de backend em `engine/` é um bug.

### 3. Backends são opcionais e substituíveis

`mgdf-backend-sdl2` e `mgdf-data-json` são pacotes separados. Um jogo que não usa SDL2 não linka `mgdf-backend-sdl2`, e o mesmo vale para `mgdf-data-json`.

**Por que importa**: isso permite que as dependências não sejam forçadas. Um pipeline de CI pode rodar testes headless (sem precisar de SDL2). Uma ferramenta de build pode parsear arquivos de configuração com `mgdf-data-json` sem puxar código gráfico.

**Como é garantido**: cada backend é um target CMake separado, com seu próprio `find_package`. Erros de link aparecem imediatamente se você esqueceu de instalar um deles.

## O que "em camadas" **não** significa

Camadas **não são** uma estrutura de diretórios imposta de cima, mas um **conjunto de regras sobre dependências** que é imposto continuamente. Você pode reorganizar diretórios como quiser; o que importa é que:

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

Se qualquer uma delas retornar resultados, você tem um vazamento. Corrija-o antes do merge das branchs ao trabalhar com múltiplas branchs durante o desenvolvimento.

## Mantendo as camadas saudáveis ao longo do tempo

A estrutura de camadas decai lentamente: cada PR individualmente parece razoável, mas 50 PRs depois o grafo de dependências pode ficar muito mais confuso. Para prevenir isso:

1. **Revise PRs contra a regra de dependência.** Um PR que adiciona `<SDL.h>` em `mgdf::engine` é um sinal vermelho, mesmo que "funcione localmente".
2. **Cheque constantemente os testes de CI.** As checagens apresentadas anteriormente devem falhar o build em caso de violação.
3. **Prefira novas interfaces a dependências concretas.** Se `mgdf::engine` precisa de algo que a biblioteca padrão não oferece, adicione uma interface e deixe um backend implementá-la.
4. **Documente decisões em ADRs.** Quando relaxar uma regra (ex.: "aceitamos nlohmann em `mgdf::data::json`, mas em nenhum outro lugar"), escreva um ADR explicando por quê. Contribuidores futuros precisam do contexto.

## Resumo

| Camada | Depende de | Garante |
|--------|-----------|---------|
| `mgdf::domain` | nada | Portabilidade, testabilidade, reúso |
| `mgdf::engine` | `mgdf::domain` | Independência de backend |
| Backends | `mgdf::engine` + lib externa | Opcionalidade, substituibilidade |
| Seu jogo | todas as acima | Liberdade total |

A disciplina de camadas é o que torna o framework utilizável fora de um único jogo. É o que permite que MGDF seja uma **engine reutilizável** ao invés de ser de um jogo específico.

## Próximo

- [Ports & Adapters](../ports-and-adapters/index.md) — como o camamento possibilita a troca de backend na prática.