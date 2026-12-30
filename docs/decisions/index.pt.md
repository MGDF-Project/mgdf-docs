# Decisões Arquiteturais

Architecture Decision Records registram escolhas importantes feitas para o MGDF e explicam por que alternativas foram rejeitadas.

| ADR | Título | Resumo |
|---|---|---|
| [001](001-pure-domain/index.md) | Domínio Puro | Mantém o código de domínio independente da engine e dos backends. |
| [002](002-ports-and-adapters/index.md) | Ports & Adapters | Define interfaces para implementações de plataforma substituíveis. |
| [003](003-json-separate-from-backend/index.md) | JSON Separado do Backend | Mantém o parsing de dados JSON separado dos backends de renderização. |
| [004](004-engine-value-objects/index.md) | Objetos de Valor na Engine | Coloca objetos de valor específicos de jogos na camada da engine. |
| [005](005-docker-development/index.md) | Docker na Infraestrutura de Desenvolvimento | Define onde Docker reduz atrito na configuração local. |
| [006](006-i18n-suffix/index.md) | Modo Suffix do i18n de Documentação | Migra a documentação para i18n suffix e folder-per-page. |
| [007](007-section-landing-pages/index.md) | Páginas de Índice por Seção | Adiciona páginas explícitas para as seções de navegação. |
