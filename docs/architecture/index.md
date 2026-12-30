# Architecture

MGDF is organized in layers: domain, engine, backends, and game code. Each layer has a specific responsibility and dependency direction.

- [Overview](overview/index.md) — the system as a whole and how its packages fit together.
- [Layered Design](layered-design/index.md) — the rationale behind the dependency boundaries.
- [Ports & Adapters](ports-and-adapters/index.md) — how the engine integrates replaceable backends.
- [ECS Explained](ecs-explained/index.md) — the entity-component-system model used by `mgdf::domain`.
