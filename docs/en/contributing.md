# Contributing

Thank you for your interest in improving MGDF. This guide explains how the
project is organized across repositories, how to build and test locally, and
what conventions to follow when submitting changes.

## Repository structure

MGDF is split into four repositories under the
[**MGDF-Project**](https://github.com/MGDF-Project) organization:

| Repository | Purpose |
|-----------|---------|
| [`mgdf-core`](https://github.com/MGDF-Project/mgdf-core) | `mgdf::domain` + `mgdf::engine` — the framework's pure core |
| [`mgdf-backend-sdl2`](https://github.com/MGDF-Project/mgdf-backend-sdl2) | SDL2 implementations of the engine ports |
| [`mgdf-data-json`](https://github.com/MGDF-Project/mgdf-data-json) | nlohmann/json implementation of `DataParser` |
| [`mgdf-docs`](https://github.com/MGDF-Project/mgdf-docs) | This documentation site (you are here) |

If you are unsure where a change belongs, see
[Architecture — Overview](architecture/overview.md). The general rule:

> If it depends on SDL2 → `mgdf-backend-sdl2`.
> If it depends on nlohmann → `mgdf-data-json`.
> If it is a port or pure C++ → `mgdf-core`.
> If it is a guide, tutorial or ADR → `mgdf-docs`.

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

The same commands work for `mgdf-backend-sdl2` and `mgdf-data-json`. The
backends additionally require SDL2 (on Windows, SDL2 is bundled; on
Linux/macOS, install via your package manager or `vcpkg`).

## Building the documentation locally

```bash
git clone https://github.com/MGDF-Project/mgdf-docs.git
cd mgdf-docs

# The docs site needs the three packages cloned as siblings
git clone https://github.com/MGDF-Project/mgdf-core.git        ../mgdf-core
git clone https://github.com/MGDF-Project/mgdf-backend-sdl2.git ../mgdf-backend-sdl2
git clone https://github.com/MGDF-Project/mgdf-data-json.git   ../mgdf-data-json

python -m venv .venv
source .venv/bin/activate       # Linux/macOS
# .venv\Scripts\activate        # Windows

pip install -r requirements.txt
mkdocs serve
```

Open `http://localhost:8000` (English) and `http://localhost:8000/pt/`
(Portuguese). Changes to `docs/en/` or `docs/pt/` reload automatically.

Before submitting a PR to `mgdf-docs`, validate with:

```bash
mkdocs build --strict
```

This fails on broken links, missing nav entries, and any i18n warnings.

## Code style

- **C++20**, no extensions (`-std=c++20`, not `gnu++20`).
- **Formatting**: clang-format (the repository ships a `.clang-format`).
  Run `clang-format -i <file>` before committing.
- **Naming**: `PascalCase` for types, `camelCase` for methods and variables,
  `kConstantName` for constants, `m_member` for private members.
- **Headers**: `#pragma once` (not include guards).
- **Includes**: sorted, grouped by (own header, project, third-party, std).
- **Namespaces**: everything under `mgdf::` or `mgdf::backend::<name>` /
  `mgdf::data::<format>`. No `using namespace` in headers.

Example `.clang-format` (already in the repo):

```yaml
BasedOnStyle: Google
IndentWidth: 4
ColumnLimit: 100
AccessModifierOffset: -4
```

## Commit messages

MGDF uses [Conventional Commits](https://www.conventionalcommits.org/):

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

Commits are validated by a CI check. Non-conventional commits fail the PR.

## Pull request checklist

Before opening a PR:

- [ ] The code builds locally in Debug and Release
- [ ] `ctest` passes (or `ctest --test-dir build` for the package you touched)
- [ ] New features have at least one test
- [ ] Public API changes are documented in the package's `CHANGELOG.md`
- [ ] If you added a public header, it has a `#pragma once` and is under the
      correct `include/mgdf/...` path
- [ ] If the change affects architecture, a new ADR is proposed in
      `mgdf-docs/docs/en/decisions/` (and its `.pt` translation)
- [ ] `mkdocs build --strict` passes if you touched `mgdf-docs`

PRs are reviewed within a few days. Small, focused PRs get merged faster than
large ones.

## Adding an ADR

Architecture Decision Records live in `mgdf-docs/docs/{en,pt}/decisions/`.
To propose a new decision:

1. Copy the most recent ADR as a template (e.g., `004-engine-value-objects.md`).
2. Rename it `NNN-short-title.md` where `NNN` is the next free number.
3. Fill in Context, Decision, Consequences, Alternatives considered.
4. Add the entry to `mkdocs.yml` under `nav > Decisions`.
5. Submit both the English and Portuguese versions.

ADRs are **immutable** once merged. If a decision is later reversed, write a
new ADR that supersedes it (and mark the old one `Status: Superseded`). Do not
edit historical ADRs.

## Adding a new abbreviation

If you introduce an acronym or initialism used across the docs, add it to
`includes/abbreviations.md` (at the root of `mgdf-docs`). The file is
automatically appended to every page via `pymdownx.snippets`, so the
definition will show as a tooltip on hover anywhere it appears.

```markdown
*[YOUR_SIGLA]: Full Meaning
```

Case-sensitive. Do not add entries that appear only once or twice in the docs.

## Writing style (docs)

- **Voice**: second person, present tense ("you run", not "the user runs").
- **Headings**: sentence case (`## Installing SDL2`, not `## Installing SDL 2`).
- **Code blocks**: always declare the language (`cpp`, `cmake`, `bash`, …).
- **Links**: absolute URLs for cross-repo links
  (`https://github.com/...`), relative paths for in-docs links
  (`../architecture/overview.md`).
- **No images** unless strictly necessary. ASCII diagrams preferred.
- **Translations**: PT is not a literal translation — adapt idiom and idiom
  flow while preserving technical accuracy. When in doubt, keep English terms
  that are industry-standard (e.g., "backend", "ECS", "SDL2").

## Reporting bugs

Open an issue in the relevant repository. Include:

- The package and version (`mgdf-core`, `mgdf-backend-sdl2`, etc.).
- OS, compiler, and CMake version.
- A minimal reproducing example (a short `.cpp` and a `.txt` CMakeLists).
- Expected vs. actual behavior.

For security-sensitive bugs, email the maintainer directly instead of opening a
public issue.

## License

By contributing, you agree that your contributions will be licensed under the
[MIT License](https://opensource.org/licenses/MIT), matching the rest of MGDF.