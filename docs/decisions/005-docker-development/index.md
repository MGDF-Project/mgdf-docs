# ADR 005 — Docker in Development Infrastructure

**Date**: 2026-12
**Status**: Accepted

## Context

MGDF consists of several repositories: `mgdf-core`, `mgdf-backend-sdl2`, `mgdf-data-json` and `mgdf-docs`. Each has a different setup cost:

| Repository | External dependencies | Local setup cost |
|------------|-----------------------|------------------|
| `mgdf-core` | none (pure C++20) | trivial (`g++ -std=c++20`) |
| `mgdf-data-json` | none (nlohmann is bundled) | trivial (`g++ -std=c++20`) |
| `mgdf-backend-sdl2` | SDL2 + 3 extensions | moderate (versions vary between distributions) |
| `mgdf-docs` | Python 3.12, MkDocs, 4 plugins, Doxygen, Graphviz | high (8 tools at specific versions) |

For `mgdf-docs`, a contributor on Ubuntu 22.04 would likely encounter an outdated Doxygen version, `pip install` blocked by PEP 668, and inconsistent plugin versions. For `mgdf-backend-sdl2`, SDL2 versions vary between distributions (2.0.20 on Ubuntu 22.04 vs. 2.30.4 on 24.04), which can lead to behavioral differences — including bugs that only appear with a specific version.

For `mgdf-core` and `mgdf-data-json`, this problem does not exist: `g++ -std=c++20` compiles the same way everywhere. Adding Docker to these repositories would introduce friction (Docker Desktop is about 4 GB, requires WSL2 on Windows, and has commercial licensing requirements at large companies) to solve a problem that does not exist.

## Decision

Adopt Docker as **local development infrastructure**, scoped by repository:

| Repository | Docker? | Rationale |
|------------|:-------:|-----------|
| `mgdf-core` | No | Pure C++20; the CI matrix already covers portability |
| `mgdf-data-json` | No | nlohmann is bundled; no version problem |
| `mgdf-backend-sdl2` | Optional | SDL2 varies between distributions; useful for reproducing CI locally |
| `mgdf-docs` | Default | Complex setup (8 tools); Docker removes friction |

This decision is about the **policy**, not Docker itself. Docker is an onboarding tool; it is not a framework dependency.

## Consequences

**Positive:**

- **Reproducible setup** where it matters: `mgdf-docs` starts with `docker compose up` without installing Python, Doxygen, Graphviz, or plugins.
- **Consistent versions** in `mgdf-backend-sdl2`: the container's SDL2 version matches CI (`ubuntu:24.04` → SDL2 2.30.4).
- **Promise preserved**: `mgdf-core` continues to compile with pure C++20 — contributors who only want to change the ECS do not need Docker.
- **CI remains fast**: the native `build-docs.yml` workflow is unchanged; Docker is not used in CI.

**Negative:**

- Docker Desktop is a prerequisite for contributing to `mgdf-docs` and, optionally, `mgdf-backend-sdl2`. Contributors who cannot or do not want to install it can use the native path (documented as an alternative).
- There is a learning curve for contributors who have never used Docker. Ready-to-use commands in the README and the documented native alternative reduce this friction.
- Images take up disk space (about 500 MB per Python + Doxygen image).

**Neutral:**

- Docker is a **development** tool, not a runtime dependency. The final MGDF executable remains a pure C++20 binary. Someone can *use* all of MGDF (link `mgdf::engine`, `mgdf::backend::sdl2`) without ever installing Docker.

## Alternatives considered

### Docker in every repository

This would provide consistency, but contradicts the "compiles with pure C++20" promise for `mgdf-core`. Requiring Docker Desktop from contributors who want to work on the ECS creates disproportionate friction for the benefit. Rejected.

### Docker in no repositories

Manually setting up `mgdf-docs` on Ubuntu 22.04 is prone to issues (outdated Doxygen, PEP 668, inconsistent plugins). Rejected based on practical experience.

### Docker in CI as well

Migrate `build-docs.yml` to use the Dockerfile. Rejected: the current CI runs in about 30 seconds; building an image and maintaining layer caching would likely make it slower, for marginal reproducibility gains (the runner is already a controlled `ubuntu-latest` environment).

### Docker only in `mgdf-backend-sdl2` (not `mgdf-docs`)

`mgdf-docs` is where the cost-benefit case is clearest (8 tools). Excluding it while including only the backend would invert the priority. Rejected.

### Nix / nix-shell instead of Docker

Greater reproducibility (package hashes), but a steep learning curve and an unfamiliar ecosystem outside the Nix community. Rejected for MGDF's scope.

## Enforcement

- No source file in `mgdf-core` or `mgdf-data-json` may depend on Docker to compile.
- `mgdf-core` and `mgdf-data-json` must not contain a `Dockerfile`. If either repository adds one in the future, this ADR must be reviewed.
- `contributing.md` documents the policy: which repositories require Docker and which do not.
- CI remains native (without Docker) in all repositories.

## Related

- [ADR 001 — Pure Domain](../001-pure-domain/index.md)
- [ADR 002 — Ports & Adapters](../002-ports-and-adapters/index.md)
- [Layered Design](../../architecture/layered-design/index.md)
