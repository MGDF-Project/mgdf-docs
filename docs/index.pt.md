# MGDF — Framework de Desenvolvimento de Jogos Macri

> Framework C++20 para desenvolvimento de jogos 2D, construído sobre uma arquitetura em camadas com ECS puro, ports-and-adapters e objetos de valor centralizados na engine.

## Por que MGDF?

- **Domínio puro**: a camada `mgdf::domain` não conhece objetos de valor como `Position`, nem dependências externas. Compila com `g++ -std=c++20` puro.
- **Ports & Adapters**: `IRenderer`, `IWindow`, `IPlatformFactory`, `DataParser` são interfaces. SDL2 e JSON são implementações opcionais.
- **Escolha por projeto**: linke só o que precisa — `mgdf::engine` sozinho, ou com `mgdf::backend::sdl2` + `mgdf::data::json`.

## Pacotes

| Pacote | Namespace | Descrição |
|--------|-----------|-----------|
| [`mgdf-core`](https://github.com/MGDF-Project/mgdf-core) | `mgdf::domain`, `mgdf::engine` | ECS + engine (C++ puro) |
| [`mgdf-backend-sdl2`](https://github.com/MGDF-Project/mgdf-backend-sdl2) | `mgdf::backend::sdl2` | Renderização, input, áudio via SDL2 |
| [`mgdf-data-json`](https://github.com/MGDF-Project/mgdf-data-json) | `mgdf::data::json` | `DataParser` via nlohmann |

## Comece aqui

- [Instalação](getting-started/installation/index.md)
- [Hello World](getting-started/hello-world/index.md)
- [Arquitetura em camadas](architecture/layered-design/index.md)