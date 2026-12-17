# Contributing

Thank you for your interest in improving MGDF. This guide explains how the project repositories are organized, how to build and test the framework locally, and which conventions to follow when submitting changes.

## Repository structure

MGDF is split into four repositories under the [**MGDF-Project**](https://github.com/MGDF-Project) organization:

| Repository | Purpose |
|-----------|---------|
| [`mgdf-core`](https://github.com/MGDF-Project/mgdf-core) | `mgdf::domain` + `mgdf::engine` — the framework's pure core |
| [`mgdf-backend-sdl2`](https://github.com/MGDF-Project/mgdf-backend-sdl2) | SDL2 implementations of the engine ports |
| [`mgdf-data-json`](https://github.com/MGDF-Project/mgdf-data-json) | nlohmann/json implementation of `DataParser` |
| [`mgdf-docs`](https://github.com/MGDF-Project/mgdf-docs) | This documentation site (you are here) |

If you are unsure where a change belongs, see [Architecture — Overview](architecture/overview.md). The general rule is:

> If it depends on SDL2 → `mgdf-backend-sdl2`.
> If it depends on nlohmann → `mgdf-data-json`.
> If it is a port or pure C++ → `mgdf-core`.
> If it is a guide, tutorial or ADR → `mgdf-docs`.

## Development environment policy

Docker is a local development convenience, not a framework dependency. `mgdf-docs` recommends Docker because it brings together several external tools; `mgdf-backend-sdl2` may offer it as an option to standardize dependencies. `mgdf-core` and `mgdf-data-json` do not require Docker. CI remains native in every repository. See [ADR 005 — Docker in Development Infrastructure](decisions/005-docker-development.md).

## Building the framework locally

You need:

- CMake ≥ 3.20
- A C++20 compiler (GCC 11+, Clang 14+, MSVC 19.30+)
- Catch2 (fetched automatically by CMake if not installed)
- Doxygen (only to build the docs)

To build and test `mgdf-core`:

```bash
git clone https://github.com/MGDF-Project/mgdf-core.git
cd mgdf-core
cmake -S . -B build -DCMAKE_BUILD_TYPE=Debug
cmake --build build
ctest --test-dir build --output-on-failure
```

The same commands work for `mgdf-backend-sdl2` and `mgdf-data-json`. The backends additionally require SDL2 (on Windows, SDL2 is bundled; on Linux/macOS, install it via your package manager or `vcpkg`).

## Building the documentation locally

```bash
git clone https://github.com/MGDF-Project/mgdf-docs.git
cd mgdf-docs

# The docs site needs the three packages cloned as siblings
git clone https://github.com/MGDF-Project/mgdf-core.git        ../mgdf-core
git clone https://github.com/MGDF-Project/mgdf-backend-sdl2.git ../mgdf-backend-sdl2
git clone https://github.com/MGDF-Project/mgdf-data-json.git   ../mgdf-data-json
```

### With Docker (recommended)

With Docker Desktop installed, run this from the `mgdf-docs` root:

```bash
docker compose up --build
```

Open `http://localhost:8000`. To validate without starting the server:

```bash
docker compose run --rm docs mkdocs build --strict
```

### Without Docker

Requires Python 3.12+, Doxygen, and Graphviz installed on the host:

```bash
python -m venv .venv
source .venv/bin/activate       # Linux/macOS
# .venv\Scripts\activate        # Windows

pip install -r requirements.txt
mkdocs serve
```

Open `http://localhost:8000` (English version) and `http://localhost:8000/pt/` (Portuguese version). Changes to `docs/en/` or `docs/pt/` reload automatically.

Before submitting a PR to `mgdf-docs`, validate with:

```bash
mkdocs build --strict
```

This fails on broken links, missing nav entries, and any i18n warnings.

## Code style

- **C++20**, no extensions (`-std=c++20`, not `gnu++20`).
- **Formatting**: clang-format (the repository ships a `.clang-format`). Run `clang-format -i <file>` before committing.
- **Naming**: `PascalCase` for types (classes, structs, enums, aliases); `camelCase` for methods, local variables, parameters, and public fields; `UPPER_SNAKE_CASE` for global constants and `static constexpr`; private members (fields and methods) use `camelCase` without a prefix and must be accessed via `this->` inside the class (constructor member initializer lists are a natural exception to the language syntax).
- **Headers**: `#pragma once` (not include guards).
- **Includes**: sorted, grouped by (own header, project, third-party, std).
- **Namespaces**: everything under `mgdf::` or `mgdf::backend::<name>` / `mgdf::data::<format>`. No `using namespace` in headers.

Example `.clang-format` (already in the repo):

```yaml
BasedOnStyle: Google
IndentWidth: 4
ColumnLimit: 100
AccessModifierOffset: -4
```

## Commit messages

Commits in MGDF repositories use [Conventional Commits](https://www.conventionalcommits.org/):

```
<type>(<scope>): <short description>

<optional body>

<optional footer>
```

Allowed types:

| Type | Meaning |
|------|---------|
| `feat` | A new feature |
| `fix` | A bug fix |
| `docs` | Documentation only |
| `refactor` | Code change that does not fix a bug or add a feature |
| `test` | Adding or fixing tests |
| `build` | Changes to build system or dependencies |
| `chore` | Maintenance tasks |

Scope is optional but encouraged. Examples:

```
feat(engine): add Scene::onResume hook
fix(domain): correct View iteration when storage is empty
docs(architecture): clarify ports-and-adapters diagram
test(backend-sdl2): cover window resize path
```

Commits are validated by a CI check, and non-conventional commits fail the PR.

## Pull request checklist

Before opening a PR:

- [ ] The code builds locally in Debug and Release
- [ ] `ctest` passes (or `ctest --test-dir build` for the package you touched)
- [ ] New features have at least one test
- [ ] Public API changes are documented in the package's `CHANGELOG.md`
- [ ] If you added a public header, it has a `#pragma once` and is under the correct `include/mgdf/...` path
- [ ] If the change affects architecture, a new ADR is proposed in `mgdf-docs/docs/pt/decisions/` (and its `.en` translation)
- [ ] `mkdocs build --strict` passes if you touched `mgdf-docs`

## Adding an ADR

ADRs are records of architectural decisions that live in `mgdf-docs/docs/{en,pt}/decisions/`. To propose a new decision:

1. Copy the most recent ADR as a template (e.g., `004-engine-value-objects.md`).
2. Rename it `NNN-short-title.md` where `NNN` is the next free number.
3. Fill in Context, Decision, Consequences, Alternatives considered.
4. Add the entry to `mkdocs.yml` under `nav > Decisions`.
5. Submit both the English and Portuguese versions.

ADRs are **immutable** after merging. If a decision is later reversed, write a new ADR that supersedes it (and mark the old one `Status: Superseded`). Do not edit historical ADRs.

## Adding a new abbreviation

If you introduce an acronym or initialism used in the docs, add it to `includes/abbreviations.md` (at the root of `mgdf-docs`). The file is automatically appended to every page via `pymdownx.snippets`, so the definition appears as a tooltip when hovering over each occurrence.

```markdown
*[YOUR_SIGLA]: Full Meaning
```

Case-sensitive. Do not add entries that appear only once or twice in the docs.

## Writing style (docs)

- **Voice**: second or third person, present tense; prefer second person.
- **Headings**: sentence case (`## Installing SDL2`, not `## Installing SDL 2`).
- **Code blocks**: always declare the language (`cpp`, `cmake`, `bash`, …).
- **Links**: absolute URLs for cross-repository links (`https://github.com/...`), relative paths for links within the docs (`../architecture/overview.md`).
- **Images**: diagrams and other illustrations for educational purposes may use relative paths. Store images in the `assets/images` folder for each supported language, or in the shared folder (`..docs/assets/images`) if the image does not vary by the language of the text.
- **Translations**: PT is not a literal translation — adapt the language and flow while preserving technical accuracy. When in doubt, keep English terms that are industry-standard (e.g., "backend", "ECS", "SDL2").

## Reporting bugs

Open an issue in the relevant repository. Include:

- The package and version (`mgdf-core`, `mgdf-backend-sdl2`, etc.).
- OS, compiler, and CMake version.
- A minimal reproducing example (a short `.cpp` and a one-line CMakeLists).
- Expected vs. actual behavior.

For security-sensitive bugs, email the maintainer directly instead of opening a public issue.

## License

By contributing, you agree that your contributions will be licensed under the [MIT License](https://opensource.org/licenses/MIT), which applies to all MGDF directories.