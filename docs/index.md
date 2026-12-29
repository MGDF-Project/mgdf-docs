# MGDF — Macri Game Development Framework

> C++20 framework for 2D game development, built on a layered architecture with pure ECS, ports-and-adapters, and value objects centralized in the engine.

## Why MGDF?

- **Pure domain**: the `mgdf::domain` layer knows nothing about value objects such as `Position` or external dependencies. It compiles with a bare `g++ -std=c++20` toolchain.
- **Ports & Adapters**: `IRenderer`, `IWindow`, `IPlatformFactory`, and `DataParser` are interfaces. SDL2 and JSON are optional implementations.
- **Per-project choice**: link only what you need — `mgdf::engine` alone, or together with `mgdf::backend::sdl2` + `mgdf::data::json`.

## Packages

| Package | Namespace | Description |
|---------|-----------|-------------|
| [`mgdf-core`](https://github.com/MGDF-Project/mgdf-core) | `mgdf::domain`, `mgdf::engine` | ECS + engine (pure C++) |
| [`mgdf-backend-sdl2`](https://github.com/MGDF-Project/mgdf-backend-sdl2) | `mgdf::backend::sdl2` | Rendering, input, audio via SDL2 |
| [`mgdf-data-json`](https://github.com/MGDF-Project/mgdf-data-json) | `mgdf::data::json` | `DataParser` via nlohmann |

## Start here

- [Installation](getting-started/installation/index.md)
- [Hello World](getting-started/hello-world/index.md)
- [Layered architecture](architecture/layered-design/index.md)