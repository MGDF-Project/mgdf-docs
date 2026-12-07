# ADR 001 — Domínio Puro

**Data**: 2026-12
**Status**: Aceito

## Contexto

O domínio contém o ECS (entidades, componentes, world, view). Historicamente,
o Macri Battle Stars colocava `TransformComponent` e `Position` dentro do
domínio. Isso acoplava o domínio a conceitos de jogos 2D.

## Decisão

`mgdf::domain` não contém **nenhum componente** nem **nenhum objeto de valor**
de jogo. Objetos de valor (`Position`, `Color`, `Rectangle`) ficam em
`mgdf::engine::primitives`.

## Consequências

- ✅ `domain` compila com `g++ -std=c++20` puro, sem dependências
- ✅ `domain` é reutilizável em contextos não-jogo (servidores headless, simulações)
- ⚠️ Todo jogo precisa declarar seus próprios componentes, mesmo que sejam triviais