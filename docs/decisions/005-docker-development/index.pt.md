# ADR 005 — Docker na Infraestrutura de Desenvolvimento

**Data**: 2026-12
**Status**: Aceito

## Contexto

O MGDF é composto por vários repositórios: `mgdf-core`, `mgdf-backend-sdl2`, `mgdf-data-json` e `mgdf-docs`. Cada um tem um custo de setup diferente:

| Repositório | Dependências externas | Custo de setup local |
|-------------|-----------------------|----------------------|
| `mgdf-core` | nenhuma (C++20 puro) | trivial (`g++ -std=c++20`) |
| `mgdf-data-json` | nenhuma (nlohmann empacotada) | trivial (`g++ -std=c++20`) |
| `mgdf-backend-sdl2` | SDL2 + 3 extensões | médio (versões variam entre distros) |
| `mgdf-docs` | Python 3.12, MkDocs, 4 plugins, Doxygen, Graphviz | alto (8 ferramentas em versões específicas) |

Para `mgdf-docs`, um contribuidor em Ubuntu 22.04 provavelmente encontraria Doxygen antigo demais, `pip install` bloqueado por PEP 668 e versões divergentes de plugins. Para `mgdf-backend-sdl2`, versões de SDL2 entre distros (2.0.20 em Ubuntu 22.04 vs. 2.30.4 em 24.04) podem causar divergência de comportamento — inclusive bugs que só aparecem em uma versão específica.

Para `mgdf-core` e `mgdf-data-json`, o problema não existe: `g++ -std=c++20` compila igual em qualquer lugar. Adicionar Docker a esses repositórios introduziria atrito (Docker Desktop é ~4 GB, requer WSL2 no Windows, licença comercial em empresas grandes) para resolver um problema que não existe.

## Decisão

Adotar Docker como **infraestrutura de desenvolvimento local**, com escopo por repositório:

| Repositório | Docker? | Justificativa |
|-------------|:-------:|---------------|
| `mgdf-core` | Não | C++20 puro; CI matriz já cobre portabilidade |
| `mgdf-data-json` | Não | nlohmann empacotada; nenhum problema de versão |
| `mgdf-backend-sdl2` | Opcional | SDL2 diverge entre distros; útil para reproduzir CI localmente |
| `mgdf-docs` | Padrão | Setup complexo (8 ferramentas); Docker elimina atrito |

A decisão é sobre a **política**, não sobre Docker em si. Docker é ferramenta de onboarding; não é dependência do framework.

## Consequências

**Positivas:**

- **Setup reproduzível** onde importa: `mgdf-docs` sobe com `docker compose up` sem instalar Python, Doxygen, Graphviz ou plugins.
- **Versões consistentes** em `mgdf-backend-sdl2`: SDL2 do container corresponde à do CI (`ubuntu:24.04` → SDL2 2.30.4).
- **Promessa preservada**: `mgdf-core` continua compilando com C++20 puro — quem só quer mudar o ECS não precisa de Docker.
- **CI permanece rápido**: o workflow nativo do `build-docs.yml` não muda; Docker não entra no CI.

**Negativas:**

- Docker Desktop é pré-requisito para contribuir com `mgdf-docs` e, opcionalmente, `mgdf-backend-sdl2`. Quem não puder ou não quiser instalá-lo pode usar o caminho nativo (documentado como alternativa).
- Há uma curva de aprendizado para contribuidores que nunca usaram Docker. Os comandos prontos no README e a alternativa nativa documentada reduzem esse atrito.
- As imagens ocupam espaço em disco (~500 MB por imagem Python + Doxygen).

**Neutras:**

- Docker é ferramenta de **desenvolvimento**, não dependência de runtime. O executável final do MGDF continua sendo um binário C++20 puro. Uma pessoa pode *usar* o MGDF inteiro (linkar `mgdf::engine`, `mgdf::backend::sdl2`) sem nunca instalar Docker.

## Alternativas consideradas

### Docker em todos os repositórios

Uniformiza, mas contradiz a promessa "compila com C++20 puro" para `mgdf-core`. Forçar Docker Desktop a quem quer contribuir com o ECS é atrito desproporcional ao benefício. Rejeitado.

### Docker em nenhum repositório

Setup manual de `mgdf-docs` em Ubuntu 22.04 é propenso a falhas (Doxygen antigo, PEP 668, plugins divergentes). Rejeitado por experiência prática.

### Docker também no CI

Migrar `build-docs.yml` para usar o Dockerfile. Rejeitado: o CI atual roda em ~30s; adicionar build de imagem + cache de camadas tende a deixar mais lento, para ganho de reprodutibilidade marginal (o runner já é `ubuntu-latest` controlado).

### Docker apenas em `mgdf-backend-sdl2` (não em `mgdf-docs`)

`mgdf-docs` é o caso onde o custo/benefício é mais claro (8 ferramentas). Deixá-lo de fora e incluir apenas o backend inverteria a prioridade. Rejeitado.

### Nix / nix-shell em vez de Docker

Reprodutibilidade superior (hash de pacotes), mas curva de aprendizado alta e ecossistema obscuro fora da comunidade Nix. Rejeitado para o escopo do MGDF.

## Fiscalização

- Nenhum arquivo de código em `mgdf-core` ou `mgdf-data-json` pode depender de Docker para compilar.
- `mgdf-core` e `mgdf-data-json` não contêm `Dockerfile`. Se um dia contiverem, este ADR precisa ser revisado.
- `contributing.md` documenta a política: qual repositório requer Docker, qual não.
- O CI permanece nativo (sem Docker) em todos os repositórios.

## Relacionados

- [ADR 001 — Domínio Puro](../001-pure-domain/index.md)
- [ADR 002 — Ports & Adapters](../002-ports-and-adapters/index.md)
- [Design em Camadas](../../architecture/layered-design/index.md)
