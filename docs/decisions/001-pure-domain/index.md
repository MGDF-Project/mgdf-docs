# ADR 001 — Pure Domain

**Date**: 2026-12
**Status**: Accepted

## Context

The domain contains the ECS (entities, components, world, view). Historically, Macri Battle Stars placed `TransformComponent` and `Position` inside the domain. This coupled the domain to 2D game concepts.

## Decision

`mgdf::domain` contains **no game components** and **no game value objects**. Value objects (`Position`, `Color`, `Rectangle`) live in `mgdf::engine::primitives`.

## Consequences

- ✅ `domain` compiles with `g++ -std=c++20` pure, no dependencies
- ✅ `domain` is reusable in non-game contexts (headless servers, simulations)
- ⚠️ Every game must declare its own components, even trivial ones