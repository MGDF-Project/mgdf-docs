# Contribuindo

Obrigado pelo interesse em melhorar o MGDF. Este guia explica os repositórios do projeto estão organizados, como construir e testar o framework localmente, e quais convenções seguir ao enviar mudanças.

## Estrutura de repositórios

O MGDF é dividido em quatro repositórios sob a organização [**MGDF-Project**](https://github.com/MGDF-Project):

| Repositório | Propósito |
|-------------|-----------|
| [`mgdf-core`](https://github.com/MGDF-Project/mgdf-core) | `mgdf::domain` + `mgdf::engine` — o núcleo puro do framework |
| [`mgdf-backend-sdl2`](https://github.com/MGDF-Project/mgdf-backend-sdl2) | Implementações SDL2 das portas da engine |
| [`mgdf-data-json`](https://github.com/MGDF-Project/mgdf-data-json) | Implementação nlohmann/json de `DataParser` |
| [`mgdf-docs`](https://github.com/MGDF-Project/mgdf-docs) | Este site de documentação (você está aqui) |

Se tiver dúvidas sobre onde uma mudança pertence, veja [Arquitetura — Visão Geral](../architecture/overview/index.md). A regra geral é a seguinte:

> Se depende de SDL2 → `mgdf-backend-sdl2`.
> Se depende de nlohmann → `mgdf-data-json`.
> Se é porta ou C++ puro → `mgdf-core`.
> Se é guia, tutorial ou ADR → `mgdf-docs`.

## Política de ambiente de desenvolvimento

Docker é uma conveniência de desenvolvimento local, não uma dependência do framework. `mgdf-docs` recomenda Docker porque reúne várias ferramentas externas; `mgdf-backend-sdl2` pode oferecê-lo como opção para padronizar dependências. `mgdf-core` e `mgdf-data-json` não exigem Docker. O CI continua nativo em todos os repositórios. Consulte [ADR 005 — Docker na Infraestrutura de Desenvolvimento](../decisions/005-docker-development/index.md).

## Construindo o framework localmente

Você precisa de:

- CMake ≥ 3.20
- Compilador C++20 (GCC 11+, Clang 14+, MSVC 19.30+)
- Catch2 (buscado automaticamente pelo CMake se não estiver instalado)
- Doxygen (apenas para construir a documentação)

Para construir e testar `mgdf-core`:

```bash
git clone https://github.com/MGDF-Project/mgdf-core.git
cd mgdf-core
cmake -S . -B build -DCMAKE_BUILD_TYPE=Debug
cmake --build build
ctest --test-dir build --output-on-failure
```

Os mesmos comandos funcionam para `mgdf-backend-sdl2` e `mgdf-data-json`. Os backends adicionalmente requerem SDL2 (no Windows, SDL2 é empacotada; no Linux/macOS, instale pelo seu gerenciador de pacotes ou `vcpkg`).

## Construindo a documentação localmente

```bash
git clone https://github.com/MGDF-Project/mgdf-docs.git
cd mgdf-docs

# O site de docs precisa dos três pacotes clonados como irmãos
git clone https://github.com/MGDF-Project/mgdf-core.git        ../mgdf-core
git clone https://github.com/MGDF-Project/mgdf-backend-sdl2.git ../mgdf-backend-sdl2
git clone https://github.com/MGDF-Project/mgdf-data-json.git   ../mgdf-data-json
```

**Nota:** o servidor local usa o caminho de `site_url` como base para reproduzir a produção. Acesse `http://localhost:8000/mgdf-docs/` (inglês) ou `http://localhost:8000/mgdf-docs/pt/` (português), não `http://localhost:8000/`.

### Com Docker (recomendado)

Com Docker Desktop instalado, execute na raiz de `mgdf-docs`:

```bash
docker compose up --build
```

O servidor fica disponível nos endereços acima. Para validar sem iniciá-lo:

```bash
docker compose run --rm docs mkdocs build --strict
```

### Sem Docker

Requer Python 3.12+, Doxygen e Graphviz instalados no host:

```bash
python -m venv .venv
source .venv/bin/activate       # Linux/macOS
# .venv\Scripts\activate        # Windows

pip install -r requirements.txt
mkdocs serve
```

Use os endereços acima. Mudanças em `docs/` recarregam automaticamente.

Antes de submeter um PR ao `mgdf-docs`, valide com:

```bash
mkdocs build --strict
```

Isso falha em links quebrados, entradas de nav ausentes e qualquer warning de i18n.

## Estilo de código

- **C++20**, sem extensões (`-std=c++20`, não `gnu++20`).
- **Formatação**: clang-format (o repositório inclui um `.clang-format`). Rode `clang-format -i <arquivo>` antes de commitar.
- **Nomenclatura**: `PascalCase` para tipos (classes, structs, enums, aliases); `camelCase` para métodos, variáveis locais, parâmetros e campos públicos; `UPPER_SNAKE_CASE` para constantes globais e `static constexpr`; membros privados (atributos e métodos) declarados em `camelCase` sem prefixo e acessados obrigatoriamente via `this->` dentro da classe (a lista de inicialização de construtores é exceção natural da sintaxe da linguagem).
- **Headers**: `#pragma once` (não include guards).
- **Includes**: ordenados, agrupados por (próprio header, projeto, terceiros, std).
- **Namespaces**: tudo sob `mgdf::` ou `mgdf::backend::<nome>` / `mgdf::data::<formato>`. Sem `using namespace` em headers.

`.clang-format` de exemplo (já no repositório):

```yaml
BasedOnStyle: Google
IndentWidth: 4
ColumnLimit: 100
AccessModifierOffset: -4
```

## Mensagens de commit

Os commits feitos nos repositórios MGDF usam [Conventional Commits](https://www.conventionalcommits.org/pt-br/):

```
<tipo>(<escopo>): <descrição curta>

<corpo opcional>

<rodapé opcional>
```

Tipos permitidos:

| Tipo | Significado |
|------|-------------|
| `feat` | Uma nova feature |
| `fix` | Correção de bug |
| `docs` | Apenas documentação |
| `refactor` | Mudança que não corrige bug nem adiciona feature |
| `test` | Adicionar ou corrigir testes |
| `build` | Mudanças no sistema de build ou dependências |
| `chore` | Tarefas de manutenção |

Escopo é opcional, mas encorajado. Aqui estão alguns exemplos:

```
feat(engine): add Scene::onResume hook
fix(domain): correct View iteration when storage is empty
docs(architecture): clarify ports-and-adapters diagram
test(backend-sdl2): cover window resize path
```

Commits são validados por uma checagem de CI, e os não convencionais falham no PR.

## Checklist de pull request

Faça a checagem abaixo antes de abrir um PR:

- [ ] O código compila localmente em Debug e Release
- [ ] `ctest` passa (ou `ctest --test-dir build` para o pacote tocado)
- [ ] Novas features têm ao menos um teste
- [ ] Mudanças de API pública estão documentadas no `CHANGELOG.md` do pacote
- [ ] Se você adicionou um header público, ele tem `#pragma once` e está sob o caminho `include/mgdf/...` correto
- [ ] Se a mudança afeta arquitetura, um novo ADR é proposto em `mgdf-docs/docs/decisions/` (e sua tradução `.pt.md`)
- [ ] `mkdocs build --strict` passa se você tocou em `mgdf-docs`

## Adicionando uma nova abreviação

Se você introduzir um acrônimo ou sigla usada nos docs, adicione-a a `includes/abbreviations.md` (na raiz de `mgdf-docs`). O arquivo é automaticamente anexado a toda página via `pymdownx.snippets`, então a definição aparece como tooltip ao passar o mouse onde ela ocorrer.

```markdown
*[SUA_SIGLA]: Significado completo
```

Case-sensitive. Não adicione entradas que aparecem só uma ou duas vezes nos docs.

## Estilo de escrita (docs)

- **Voz**: segunda ou terceira pessoa, presente; prefira a segunda pessoa
- **Títulos**: caixa de frase (`## Instalando SDL2`, não `## Instalando SDL 2`).
- **Blocos de código**: sempre declare a linguagem (`cpp`, `cmake`, `bash`, …).
- **Links**: URLs absolutas para links entre repositórios (`https://github.com/...`), caminhos relativos para links dentro dos docs (`../../architecture/overview/index.md`).
- **Imagens:** diagramas e outras ilustrações para fins didáticos podem usar caminhos relativos. Armazene imagens compartilhadas em `docs/assets/images/`; use um sufixo de idioma, como `.pt.svg`, para variantes específicas.
- **Traduções**: o PT não é tradução literal — adapte o idioma e o fluxo de fala, preservando a precisão técnica. Na dúvida, mantenha termos em inglês que são padrão de indústria (ex.: "backend", "ECS", "SDL2").

## Adicionando um ADR

ADRs vivem em `docs/decisions/`. Cada ADR é uma pasta com dois arquivos:

```
docs/decisions/
└── NNN-titulo-curto/
    ├── index.md        ← Inglês
    └── index.pt.md     ← Português brasileiro
```

`NNN` é um número sequencial de três dígitos com zero à esquerda (o próximo
número livre após o maior existente). `titulo-curto` é kebab-case, minúsculo,
sem acentos (ex.: `i18n-suffix`, `pure-domain`).

### Passos

1. **Escolha o próximo número**. Se o maior ADR existente é `005`, o novo é
   `006`.
2. **Crie a pasta**: `docs/decisions/NNN-titulo-curto/`.
3. **Escreva `index.md`** (inglês) com a estrutura: Contexto, Decisão,
   Consequências, Alternativas consideradas, Fiscalização, Relacionados.
4. **Escreva `index.pt.md`** (português) com a mesma estrutura. Adapte o
   idioma e o fluxo — não traduza literalmente.
5. **Registre no `mkdocs.yml`**:
   - Adicione uma entrada em `nav > Decisions`:
     ```yaml
     - ADR NNN — Title in Title Case: decisions/NNN-titulo-curto/index.md
     ```
   - Adicione uma tradução em `nav_translations.pt`:
     ```yaml
     "ADR NNN — Title in Title Case": "ADR NNN — Título em Português"
     ```
   - A chave em `nav_translations` precisa ser **exatamente igual** à chave em
     `nav` (mesma pontuação, mesma capitalização).
6. **Referencie ADRs relacionados** usando links relativos:
   ```markdown
   [ADR 001 — Domínio Puro](001-pure-domain/index.md)
   ```
7. **Rode `mkdocs build --strict`** antes de commitar. Ele falha em links
   quebrados e em entradas do `nav` sem arquivo correspondente.

### ADRs são imutáveis

Após o merge, um ADR não é editado. Se uma decisão for revertida, escreva um
**novo** ADR que a substitua (e marque o antigo com `Status: Substituído`).
Não reescreva o histórico.

## Reportando bugs

Abra uma issue no repositório relevante. Inclua:

- O pacote e a versão (`mgdf-core`, `mgdf-backend-sdl2`, etc.).
- SO, compilador e versão do CMake.
- Um exemplo mínimo reprodutível (um `.cpp` curto e um CMakeLists de uma linha).
- Comportamento esperado vs. obtido.

Para bugs sensíveis à segurança, envie email ao mantenedor diretamente em vez de abrir uma issue pública.

## Licença

Ao contribuir, você concorda que suas contribuições serão licenciadas sob a [Licença MIT](https://opensource.org/licenses/MIT), que é válida para todos os diretórios do MGDF.