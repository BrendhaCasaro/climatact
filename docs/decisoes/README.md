# Registro de decisões

Aqui ficam as decisões de arquitetura do Climatact. **Cada decisão tem um arquivo próprio**, nomeado com a data em que foi realmente tomada.

## Regras

1. Nome do arquivo: `AAAA-MM-DD_<slug>.md` — por exemplo `2026-12-05_ambiente-local-floci.md`.
2. Use a data da **execução da task**, não a data do planejamento.
3. Várias decisões na mesma task → vários arquivos.
4. Uma decisão mudou? **Não apague o arquivo antigo.** Marque-o como `superada` e crie um novo arquivo apontando para ele.
5. Toda decisão deve conter: contexto, decisão, justificativa, benefícios, tradeoffs, alternativas consideradas e consequências. Se você não consegue escrever os tradeoffs, a decisão ainda não está madura.

## Template

Copie o bloco abaixo para `AAAA-MM-DD_<slug>.md`:

```md
# <Título da decisão>

- **Data:** AAAA-MM-DD
- **Task:** Txx — <nome da task>
- **Status:** aceita | superada por [link para a decisão nova]

## Contexto

<Qual problema estamos resolvendo? Quais restrições existiam?>

## Decisão

<O que foi escolhido, de forma objetiva.>

## Justificativa

<Por que essa opção faz sentido para este projeto, considerando que é um projeto de aprendizado com objetivo de se parecer com engenharia de dados real.>

## Benefícios

- <benefício 1>
- <benefício 2>

## Tradeoffs

- <o que ganhamos / o que perdemos>
- <risco assumido e como mitigamos>

## Alternativas consideradas

| Alternativa | Por que não foi escolhida |
|---|---|
| ... | ... |

## Consequências

<O que muda no código, no Compose, no CI ou nas próximas tasks.>

## Verificação

<Como provamos que a decisão foi implementada — teste, comando ou arquivo.>
```

## Decisões registradas

| Decisão | Task | Arquivo |
|---|---|---|
| Ambiente local com Floci AWS | T00 | [2026-12-06_ambiente-local-floci.md](2026-12-06_ambiente-local-floci.md) |
| Segredos no Secrets Manager | T00 | [2026-12-06_segredos-secrets-manager.md](2026-12-06_segredos-secrets-manager.md) |
| Gerenciador de dependências (uv) | T00 | [2026-12-06_gerenciador-dependencias.md](2026-12-06_gerenciador-dependencias.md) |

## Decisões pendentes (índice)

Estas decisões foram alinhadas em conversa em 2026-12-03, mas **ainda não têm arquivo** — serão registradas quando a task correspondente for executada.

| Decisão | Task | Arquivo previsto |
|---|---|---|
| Endpoints, cidades e frequência | T01 | `<data>_fontes-e-granularidade.md`, `<data>_cidades-e-frequencia.md` |
| Cliente e formato do Raw | T02 | `<data>_cliente-e-formato-raw.md` |
| Modelo/período do backfill | T02B | `<data>_backfill-open-meteo.md` |
| Engine de transformação Silver | T03 | `<data>_transformacao-silver.md` |
| Agendamento e backfill no Airflow | T04 | `<data>_frequencia-e-backfill.md` |
| Engine analítica | T05 | `<data>_warehouse-analitico.md` |
| Modelagem dimensional | T05 | `<data>_modelagem-dimensional.md` |
| Adaptador e testes dbt | T06 | `<data>_dbt-e-testes.md` |
| Ferramenta de BI | T07 | `<data>_ferramenta-bi.md` |
| Arquitetura da IA | T08 | `<data>_arquitetura-ia.md` |
| CI/CD e containerização | T09 | `<data>_ci-e-containerizacao.md` |
| Observabilidade e evolução | T10 | `<data>_observabilidade-e-evolucao.md` |

> Nota: o arquivo de orquestração `<data>_orquestracao-airflow.md` também deve ser criado na T04, mesmo com a escolha já confirmada — registrar o "por quê" é parte do valor do registro.
