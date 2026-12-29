# ADR 006 — Modo Suffix do i18n de Documentação

**Data**: 2026-12
**Status**: Aceito

## Contexto

O repositório `mgdf-docs` usava o plugin `mkdocs-static-i18n` no modo `folder`, no qual cada locale tem seu próprio `docs_dir` (`docs/en/` para inglês, `docs/pt/` para português). Essa configuração tinha três consequências problemáticas:

1. **Assets duplicados**: arquivos estáticos (SVGs, imagens, CSS) precisavam ser copiados em `docs/en/assets/` e `docs/pt/assets/` — não havia compartilhamento entre locales.
2. **`docs/assets/` morto**: arquivos na pasta raiz de assets eram silenciosamente ignorados pelo plugin, criando confusão sobre onde colocar novos assets.
3. **Atrito ao adicionar assets**: cada novo asset exigia duas operações (copiar para os dois locales) e a garantia de que ficassem idênticos.

O site compartilha assets visuais entre locales (favicon, diagramas neutros, CSS) e pode beneficiar-se de assets específicos por locale no futuro (por exemplo, diagramas traduzidos).

## Decisão

Migrar de `docs_structure: folder` para `docs_structure: suffix`, com reorganização das páginas para o padrão **folder-per-page**.

### Configuração

```yaml
- i18n:
    docs_structure: suffix
    reconfigure_material: true
    reconfigure_search: true
    fallback_to_default: true
    languages:
      - locale: en
        name: English
        build: true
        default: true
      - locale: pt
        name: Português (Brasil)
        build: true
```

### Estrutura de arquivos

Cada página tem sua própria pasta com `index.md` (inglês) e `index.pt.md` (português):

```
docs/
├── index.md
├── index.pt.md
├── architecture/
│   └── overview/
│       ├── index.md        (EN)
│       └── index.pt.md     (PT)
├── decisions/
│   └── 001-pure-domain/
│       ├── index.md        (EN)
│       └── index.pt.md     (PT)
└── assets/                  (compartilhado entre locales)
    ├── images/
    └── stylesheets/
```

### Assets compartilhados vs. específicos por locale

- **Neutros** (usados por ambos locales): `docs/assets/images/foo.svg` — path único.
- **Específicos do PT** (traduzidos): `docs/assets/images/pt/foo.svg` — a variante `pt/` fica visível na estrutura.

Páginas referenciam o asset do seu próprio locale. Se um asset não tem variante PT, a página PT referencia o neutro.

### `default: true` em vez de `default_language`

A especificação inicial previa `default_language: en` no nível do plugin. A versão instalada (1.2.8) do `mkdocs-static-i18n` **não reconhece** essa chave em modo suffix — emite warning "Unrecognised configuration name: default_language". O locale default é determinado por `default: true` na entrada correspondente de `languages`.

## Consequências

**Positivas:**

- ✅ **Fonte única de assets**: `docs/assets/` volta a ser o local canônico para arquivos compartilhados. Um novo favicon, um diagrama neutro, um CSS — tudo vive uma vez só.
- ✅ **URLs preservadas**: com `use_directory_urls: true` (padrão), as URLs `/architecture/overview/` e `/pt/architecture/overview/` continuam idênticas às do modo folder. Bookmarks externos não quebram.
- ✅ **Estrutura alinhada ao MkDocs**: folder-per-page é o padrão recomendado para documentação estática; URLs ficam limpas e cada página é autocontida.
- ✅ **Flexibilidade para assets específicos**: a variante PT em `docs/assets/images/pt/` fica visível e óbvia, sem contaminar o path neutro.

**Negativas:**

- ⚠️ **Migração única**: mover ~30 arquivos, ajustar links internos em todos os `.md`, atualizar `nav` e `nav_translations`, atualizar workflow de CI e `.gitignore`. Trabalho mecânico, feito uma vez.
- ⚠️ **Links relativos mais longos**: de `overview/index.md` para outra página na mesma categoria agora exige `../other-page/index.md` em vez de `other-page.md`. Sem impacto visual, apenas no source.
- ⚠️ **Contribuidores precisam entender a convenção**: novos ADRs, tutoriais, etc. devem seguir folder-per-page. Documentado em `contributing/index.md`.

**Neutras:**

- 🛈 O `nav` do `mkdocs.yml` continua referenciando paths lógicos (`architecture/overview/index.md`), o plugin resolve o locale por baixo.

## Alternativas consideradas

### Manter folder mode com duplicação de assets

Simples, mas cada asset novo exige duas operações. Para 5 assets não é problema; para 50 (logo, screenshots por página, CSS custom), vira atrito. Rejeitado.

### Manter folder mode com hook de cópia

Adicionar um hook Python (`on_pre_build`) que copia `docs/assets/` para `docs/en/assets/` e `docs/pt/assets/` a cada build. Rejeitado: introduz "mágica" no build, pode confundir contribuidores (criar arquivo em `docs/en/assets/` que some no próximo build), e adiciona um arquivo de código ao repositório de docs.

### Manter suffix mode com flat `.pt.md`

Suficiente para compartilhamento de assets. Rejeitado em favor de folder-per-page porque: (a) URLs ficam mais limpas com `use_directory_urls: true`, (b) cada página tem "pasta própria", o que facilita assets específicos de página no futuro, (c) folder-per-page é o padrão de fato em docs MkDocs modernos.

### Tudo em um `docs_dir` único com `languages` manuais

Sem o plugin i18n, criar `docs/en/` e `docs/pt/` e configurar manualmente o `nav` para cada. Rejeitado: perde search cross-locale, `nav_translations`, `fallback_to_default` e outros benefícios do plugin.

## Fiscalização

- `mkdocs.yml` mantém `docs_structure: suffix`.
- `docs/assets/` é a fonte única de assets compartilhados. Não criar `docs/en/assets/` nem `docs/pt/assets/` — não existem mais.
- Páginas novas devem seguir folder-per-page (`docs/<categoria>/<page>/index.md` + `index.pt.md`).
- `mkdocs build --strict` no CI falha em links quebrados, assets ausentes ou páginas no `nav` sem arquivo correspondente.

## Relacionados

- [ADR 005 — Docker na Infraestrutura de Desenvolvimento](../005-docker-development/index.md)
