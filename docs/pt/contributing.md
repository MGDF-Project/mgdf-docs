# Contribuindo

Obrigado pelo interesse em melhorar o MGDF. Este guia explica como o projeto
está organizado entre repositórios, como construir e testar localmente, e
quais convenções seguir ao enviar mudanças.

## Estrutura de repositórios

O MGDF é dividido em quatro repositórios sob a organização
[**MGDF-Project**](https://github.com/MGDF-Project):

| Repositório | Propósito |
|-------------|-----------|
| [`mgdf-core`](https://github.com/MGDF-Project/mgdf-core) | `mgdf::domain` + `mgdf::engine` — o núcleo puro do framework |
| [`mgdf-backend-sdl2`](https://github.com/MGDF-Project/mgdf-backend-sdl2) | Implementações SDL2 das portas da engine |
| [`mgdf-data-json`](https://github.com/MGDF-Project/mgdf-data-json) | Implementação nlohmann/json de `DataParser` |
| [`mgdf-docs`](https://github.com/MGDF-Project/mgdf-docs) | Este site de documentação (você está aqui) |

Se estiver em dúvida sobre onde uma mudança pertence, veja
[Arquitetura — Visão Geral](architecture/overview.md). A regra geral:

> Se depende de SDL2 → `mgdf-backend-sdl2`.
> Se depende de nlohmann → `mgdf-data-json`.
> Se é porta ou C++ puro → `mgdf-core`.
> Se é guia, tutorial ou ADR → `mgdf-docs`.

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

Os mesmos comandos funcionam para `mgdf-backend-sdl2` e `mgdf-data-json`. Os
backends adicionalmente requerem SDL2 (no Windows, SDL2 é empacotada; no
Linux/macOS, instale pelo seu gerenciador de pacotes ou `vcpkg`).

## Construindo a documentação localmente

```bash
git clone https://github.com/MGDF-Project/mgdf-docs.git
cd mgdf-docs

# O site de docs precisa dos três pacotes clonados como irmãos
git clone https://github.com/MGDF-Project/mgdf-core.git        ../mgdf-core
git clone https://github.com/MGDF-Project/mgdf-backend-sdl2.git ../mgdf-backend-sdl2
git clone https://github.com/MGDF-Project/mgdf-data-json.git   ../mgdf-data-json

python -m venv .venv
source .venv/bin/activate       # Linux/macOS
# .venv\Scripts\activate        # Windows

pip install -r requirements.txt
mkdocs serve
```

Abra `http://localhost:8000` (inglês) e `http://localhost:8000/pt/`
(português). Mudanças em `docs/en/` ou `docs/pt/` recarregam automaticamente.

Antes de submeter um PR ao `mgdf-docs`, valide com:

```bash
mkdocs build --strict
```

Isso falha em links quebrados, entradas de nav ausentes e qualquer warning de
i18n.

## Estilo de código

- **C++20**, sem extensões (`-std=c++20`, não `gnu++20`).
- **Formatação**: clang-format (o repositório inclui um `.clang-format`).
  Rode `clang-format -i <arquivo>` antes de commitar.
- **Nomenclatura**: `PascalCase` para tipos, `camelCase` para métodos e
  variáveis, `kConstantName` para constantes, `m_member` para membros privados.
- **Headers**: `#pragma once` (não include guards).
- **Includes**: ordenados, agrupados por (próprio header, projeto, terceiros,
  std).
- **Namespaces**: tudo sob `mgdf::` ou `mgdf::backend::<nome>` /
  `mgdf::data::<formato>`. Sem `using namespace` em headers.

`.clang-format` de exemplo (já no repositório):

```yaml
BasedOnStyle: Google
IndentWidth: 4
ColumnLimit: 100
AccessModifierOffset: -4
```

## Mensagens de commit

O MGDF usa [Conventional Commits](https://www.conventionalcommits.org/):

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

Escopo é opcional mas encorajado. Exemplos:

```
feat(engine): add Scene::onResume hook
fix(domain): correct View iteration when storage is empty
docs(architecture): clarify ports-and-adapters diagram
test(backend-sdl2): cover window resize path
```

Commits são validados por um check de CI. Commits não convencionais falham no
PR.

## Checklist de pull request

Antes de abrir um PR:

- [ ] O código compila localmente em Debug e Release
- [ ] `ctest` passa (ou `ctest --test-dir build` para o pacote tocado)
- [ ] Novas features têm ao menos um teste
- [ ] Mudanças de API pública estão documentadas no `CHANGELOG.md` do pacote
- [ ] Se você adicionou um header público, ele tem `#pragma once` e está sob
      o caminho `include/mgdf/...` correto
- [ ] Se a mudança afeta arquitetura, um novo ADR é proposto em
      `mgdf-docs/docs/pt/decisions/` (e sua tradução `.en`)
- [ ] `mkdocs build --strict` passa se você tocou em `mgdf-docs`

PRs são revisados em alguns dias. PRs pequenos e focados são mesclados mais
rápido que os grandes.

## Adicionando um ADR

ADRs vivem em `mgdf-docs/docs/{en,pt}/decisions/`. Para propor uma nova
decisão:

1. Copie o ADR mais recente como template (ex.: `004-engine-value-objects.md`).
2. Renomeie para `NNN-titulo-curto.md` onde `NNN` é o próximo número livre.
3. Preencha Contexto, Decisão, Consequências, Alternativas consideradas.
4. Adicione a entrada em `mkdocs.yml` em `nav > Decisions`.
5. Envie as versões em inglês e português.

ADRs são **imutáveis** após merge. Se uma decisão for revertida depois, escreva
um novo ADR que a substitui (e marque o antigo com `Status: Substituído`). Não
edite ADRs históricos.

## Adicionando uma nova abreviação

Se você introduzir um acrônimo ou sigla usada nos docs, adicione-a a
`includes/abbreviations.md` (na raiz de `mgdf-docs`). O arquivo é
automaticamente anexado a toda página via `pymdownx.snippets`, então a
definição aparece como tooltip ao passar o mouse onde ela ocorrer.

```markdown
*[SUA_SIGLA]: Significado completo
```

Case-sensitive. Não adicione entradas que aparecem só uma ou duas vezes nos
docs.

## Estilo de escrita (docs)

- **Voz**: segunda pessoa, presente ("você roda", não "o usuário roda").
- **Títulos**: caixa de frase (`## Instalando SDL2`, não
  `## Instalando SDL 2`).
- **Blocos de código**: sempre declare a linguagem (`cpp`, `cmake`, `bash`, …).
- **Links**: URLs absolutas para links entre repositórios
  (`https://github.com/...`), caminhos relativos para links dentro dos docs
  (`../architecture/overview.md`).
- **Sem imagens** a menos que estritamente necessário. Diagramas em ASCII são
  preferidos.
- **Traduções**: o PT não é tradução literal — adapte o idioma e o fluxo de
  fala, preservando a precisão técnica. Na dúvida, mantenha termos em inglês
  que são padrão de indústria (ex.: "backend", "ECS", "SDL2").

## Reportando bugs

Abra uma issue no repositório relevante. Inclua:

- O pacote e a versão (`mgdf-core`, `mgdf-backend-sdl2`, etc.).
- SO, compilador e versão do CMake.
- Um exemplo mínimo reprodutível (um `.cpp` curto e um CMakeLists de uma
  linha).
- Comportamento esperado vs. obtido.

Para bugs sensíveis à segurança, envie email ao mantenedor diretamente em vez
de abrir uma issue pública.

## Licença

Ao contribuir, você concorda que suas contribuições serão licenciadas sob a
[Licença MIT](https://opensource.org/licenses/MIT), igual ao restante do MGDF.