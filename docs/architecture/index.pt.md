# Arquitetura

O MGDF é organizado em camadas: domínio, engine, backends e código do jogo. Cada camada tem uma responsabilidade e uma direção de dependência específicas.

- [Visão Geral](overview/index.md) — o sistema como um todo e como seus pacotes se conectam.
- [Design em Camadas](layered-design/index.md) — o racional por trás das fronteiras de dependência.
- [Ports & Adapters](ports-and-adapters/index.md) — como a engine integra backends substituíveis.
- [ECS Explicado](ecs-explained/index.md) — o modelo entity-component-system usado por `mgdf::domain`.
