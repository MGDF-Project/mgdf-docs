# MGDF — Macri Game Development Framework

> Framework C++20 for 2D game development, built on a layered architecture with
> pure ECS, ports-and-adapters, and value objects centralized in the engine.

## Why MGDF?

- **Pure domain**: the `mgdf::domain` layer does not know even `Position`, SDL
  or JSON. Compiles with `g++ -std=c++20` without external dependencies.
- **Ports & Adapters**: `IRenderer`, `IWindow`, `IPlatformFactory`,
  `DataParser` are interfaces. SDL2 and JSON are optional implementations.
- **Per-project choice**: link only what you need — `mgdf::engine` alone, or
  with `mgdf::backend::sdl2` + `mgdf::data::json`.

## Packages

| Package | Namespace | Description |
|---------|-----------|-------------|
| [`mgdf-core`](https://github.com/MGDF-Project/mgdf-core) | `mgdf::domain`, `mgdf::engine` | ECS + engine (pure C++) |
| [`mgdf-backend-sdl2`](https://github.com/MGDF-Project/mgdf-backend-sdl2) | `mgdf::backend::sdl2` | Rendering, input, audio via SDL2 |
| [`mgdf-data-json`](https://github.com/MGDF-Project/mgdf-data-json) | `mgdf::data::json` | `DataParser` via nlohmann |

## Start here

- [Installation](getting-started/installation.md)
- [Hello World](getting-started/hello-world.md)
- [Layered architecture](architecture/layered-design.md)