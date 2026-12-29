# mgdf-docs

Documentação oficial do **[MGDF — Macri Game Development Framework](https://mgdf-project.github.io/mgdf-docs/)**.

[![Docs](https://img.shields.io/badge/docs-mgdf--project.github.io-blue)](https://mgdf-project.github.io/mgdf-docs/)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)

**English:** [README.md](README.md)

Este repositório é um **agregador** que:

- Reúne os guias de alto nível (arquitetura, tutoriais, ADRs)
- Gera a API reference dos três pacotes via Doxygen (`mkdoxy`)
- Agrega os `CHANGELOG.md` de cada pacote
- Publica o site via GitHub Pages em inglês e português

## Estrutura

```
docs/
├── index.md
├── index.pt.md
├── getting-started/
│   └── <pagina>/
│       ├── index.md
│       └── index.pt.md
├── architecture/
├── tutorials/
├── decisions/
└── assets/
```

O plugin [`mkdocs-static-i18n`](https://github.com/ultrabug/mkdocs-static-i18n) resolve o roteamento automaticamente:

| URL | Idioma |
|-----|--------|
| `https://mgdf-project.github.io/mgdf-docs/` | Inglês (padrão) |
| `https://mgdf-project.github.io/mgdf-docs/pt/` | Português (Brasil) |

A API reference (`/api/`) e o changelog (`/changelog/`) existem apenas em inglês; no site em português eles usam `fallback_to_default`.

## Desenvolvimento local

### Com Docker (recomendado)

Pré-requisito: [Docker Desktop](https://www.docker.com/products/docker-desktop/) instalado.

Os três repositórios de pacotes (`mgdf-core`, `mgdf-backend-sdl2`, `mgdf-data-json`) precisam existir como irmãos de `mgdf-docs/` no host:

```
workspace/
├── mgdf-core/
├── mgdf-backend-sdl2/
├── mgdf-data-json/
└── mgdf-docs/        ← você está aqui
```

A partir da raiz de `mgdf-docs/`:

```bash
docker compose up --build
```

**Nota:** o servidor local usa o caminho de `site_url` como base para reproduzir a produção. Acesse `http://localhost:8000/mgdf-docs/` (inglês) ou `http://localhost:8000/mgdf-docs/pt/` (português), não `http://localhost:8000/`.

Edições em `docs/` recarregam automaticamente.

Para validar sem subir o servidor:

```bash
docker compose run --rm docs mkdocs build --strict
```

Para parar o servidor, use `Ctrl+C` e depois `docker compose down`.

### Sem Docker

Requer Python 3.12+, Doxygen e Graphviz instalados no host. Os mesmos repositórios irmãos acima são necessários.

```bash
python -m venv .venv
source .venv/bin/activate          # Linux/macOS
# .venv\Scripts\activate           # Windows
pip install -r requirements.txt

mkdocs serve
```

Acesse `http://localhost:8000/mgdf-docs/` (inglês) ou `http://localhost:8000/mgdf-docs/pt/` (português). As edições recarregam automaticamente.

Para executar uma validação estrita:

```bash
mkdocs build --strict
```

## Publicação

O workflow [`.github/workflows/build-docs.yml`](.github/workflows/build-docs.yml) dispara em:

- `push` para `main`
- `pull_request` para `main`
- cron diário às 06:00 UTC (rebuild com as versões mais recentes dos pacotes)
- `workflow_dispatch` (manual)

O site é publicado em [mgdf-project.github.io/mgdf-docs](https://mgdf-project.github.io/mgdf-docs/).

## Adicionando uma nova página

1. Crie a página em inglês em `docs/<categoria>/<pagina>/index.md`
2. Crie a tradução em português em `docs/<categoria>/<pagina>/index.pt.md`
3. Adicione a entrada correspondente em `nav:` do `mkdocs.yml`
4. Se o título da entrada precisar de tradução, adicione em `nav_translations.pt`

Se a tradução ainda não existir, o site em PT automaticamente mostra a versão em inglês (`fallback_to_default: true`), com o URL correto.

## Licença

MIT — veja [LICENSE](LICENSE).
