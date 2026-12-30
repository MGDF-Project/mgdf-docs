# ADR 007 — Páginas de Índice por Seção

**Data**: 2026-12
**Status**: Aceito

## Contexto

O `navigation.indexes` do Material for MkDocs transforma o primeiro filho de cada seção em página índice do grupo. Antes das landing pages explícitas, o plugin absorvia páginas como `Installation`, `Overview`, `Custom Components` e `ADR 001`, removendo-as da lista de navegação.

Remover `navigation.indexes` resolveu o sintoma, mas perdeu o comportamento padrão de página índice e fez o título do grupo não levar a um conteúdo próprio.

## Decisão

- Criar `index.md` e `index.pt.md` nas seções de primeiro nível que têm filhos: Getting Started, Architecture, Tutorials e Decisions.
- Listar cada landing sem label como primeiro item da seção em `nav`.
- Manter `navigation.indexes` habilitado em `theme.features`.
- Cada landing terá texto introdutório próprio e links para seus filhos, sem duplicar o conteúdo das páginas.

## Consequências

**Positivas:**

- ✅ Todos os filhos ficam visíveis na sidebar, inclusive Installation, Overview, Custom Components e ADR 001.
- ✅ O título do grupo leva à landing page correspondente.
- ✅ Cada seção ganha um ponto óbvio de entrada e orientação.

**Negativas:**

- ⚠️ São necessários oito arquivos novos para as quatro seções em dois idiomas.
- ⚠️ Há uma pequena redundância entre o título do grupo e a própria lista de filhos.

**Neutras:**

- 🛈 O conteúdo das landing pages pode crescer sem alterar os filhos.

## Alternativas consideradas

### Remover `navigation.indexes`

Opção mais simples e já usada antes desta decisão. Rejeitada porque perde páginas índice e diverge do padrão do Material.

### Aceitar o comportamento implícito

Manter os primeiros filhos como índice sem landing explícita. Rejeitado porque torna a navegação confusa e depende de o leitor descobrir que o título do grupo é clicável.

## Fiscalização

- Toda seção com filhos possui `index.md` e `index.pt.md`.
- `nav` lista cada landing sem label antes dos filhos.
- `mkdocs build --strict` valida os caminhos e os links.

## Relacionados

- [ADR 001 — Domínio Puro](../001-pure-domain/index.md)
- [ADR 006 — Modo Suffix do i18n de Documentação](../006-i18n-suffix/index.md)
