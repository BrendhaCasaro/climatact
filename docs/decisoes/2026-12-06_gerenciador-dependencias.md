# Gerenciador de dependências: uv

- **Data:** 2026-12-06
- **Task:** T00 — Fundamentos, Floci e segredos
- **Status:** aceita

## Contexto

O projeto precisa de dependências versionadas e reproduzíveis para Python, com ambientes
de desenvolvimento e testes idênticos entre máquinas. A T00 deixou a escolha em aberto
entre `pip` + `venv`, `uv`, `poetry` e `pip-tools`; a pessoa usuária escolheu `uv`.

## Decisão

Usar **uv** com `pyproject.toml`, `uv.lock` versionado e `.python-version` fixado em 3.13.
As dependências de produção ficam em `[project].dependencies`; `pytest`, `ruff` e
`pre-commit` ficam em `[dependency-groups].dev`. Comandos são executados via `uv run`.

## Justificativa

`uv` resolve e instala muito mais rápido que `pip`, gera um lockfile determinístico e
gerencia a própria versão do Python. Para um projeto que será rodado em várias máquinas e
depois containerizado, reprodutibilidade vale mais que a familiaridade do `pip`. O custo é
aprender uma ferramenta a mais, mas ela substitui diretamente `pip`, `venv` e boa parte do
`pip-tools`.

## Benefícios

- `uv sync` cria `.venv`, instala tudo e gera `uv.lock` em segundos.
- Lockfile versionado garante as mesmas versões em qualquer máquina.
- `uv run` elimina a etapa manual de ativar o ambiente virtual.
- Integração natural com `ruff` e `pre-commit` via hooks locais.

## Tradeoffs

- `uv` é mais uma ferramenta para aprender; quem nunca usou pode estranhar os comandos.
- Exige que o time aceite um lockfile gerado por uma ferramenta específica.
- `.python-version` fixado em 3.13 pode exigir download de outro interpretador em quem tiver versão diferente.

## Alternativas consideradas

| Alternativa | Por que não foi escolhida |
|---|---|
| `pip` + `venv` | Universal e didático, porém mais lento e sem lockfile rigoroso por padrão. |
| `poetry` | Maduro e com lock, porém mais pesado e lento que `uv`. |
| `pip-tools` | Dá lock com `requirements.txt`, porém exige mais comandos manuais e não gerencia Python. |

## Consequências

Todo comando de desenvolvimento passa a ser `uv run ...`. O `uv.lock` entra no Git; `.venv/`
fica no `.gitignore`. A T09 (CI/CD) vai usar `uv sync --frozen` para garantir o lock.

## Verificação

`uv sync` instalou 37 pacotes e gerou `uv.lock`; `uv run pytest` passou com 5 testes;
`uv run ruff check .` e `uv run ruff format --check .` passaram; smoke test
`uv run python -c "from climatact.settings import Settings; print(Settings())"` imprimiu a
configuração esperada.
