# Roadmap — Climatact

Pipeline **local** de ingestão, transformação, análise e consumo por IA de dados climáticos. O desenho prioriza ferramentas populares no mercado e uma migração futura para AWS com o mínimo de reescrita.

> **Status:** planejamento concluído em 2026-12-03. T00 concluída em 2026-12-06; demais tasks pendentes.
> **Decisões:** alinhadas em conversa, mas **registradas em arquivo no dia em que a task correspondente for executada** (uma decisão = um arquivo em `docs/decisoes/AAAA-MM-DD_<tema>.md`).

---

## 1. Visão geral

```mermaid
flowchart LR
    A[WeatherAPI Free<br/>current + forecast 3d] --> C[Ingestão Python<br/>requests + tenacity + Pydantic]
    B[Open-Meteo<br/>ERA5 desde 1940] --> C
    C --> D[Raw / Bronze<br/>Parquet no S3 do Floci<br/>source_system + extracted_at]
    D --> E[Silver<br/>limpeza, tipagem, dedup]
    E --> F[Gold / Warehouse<br/>fatos e dimensões<br/>engine decidida na T05]
    F --> G[BI<br/>Metabase ou Superset]
    F --> H[IA<br/>text-to-SQL validado]
    I[Airflow] -.orquestra.-> C
    I -.orquestra.-> E
    J[Floci Secrets Manager] -.chave da API.-> C
```

**Princípios do projeto**

1. Tudo roda local em Docker Compose, sem conta ou fatura em nuvem.
2. O código usa SDKs reais (`boto3`, `requests`, `dbt`, Airflow), então a migração para AWS é trocar `endpoint_url`/credenciais — não reescrever a pipeline.
3. Camadas imutáveis com rastreabilidade: toda linha sabe **de onde veio** (`source_system`) e **quando foi ingerida** (`extracted_at`).
4. Cada decisão relevante vira um arquivo datado, com justificativa, benefícios e tradeoffs.
5. Cada task termina com exercícios práticos — o objetivo é aprender fazendo, não só lendo.

---

## 2. Decisões alinhadas (registradas quando a task é executada)

| Tema | Direção alinhada | Registrada na task | Arquivo |
|---|---|---|---|
| Ambiente | 100% local, reprodutível, preparado para AWS | T00 | [2026-12-06_ambiente-local-floci.md](decisoes/2026-12-06_ambiente-local-floci.md) |
| Emulador de nuvem | Floci AWS (`:4566`), MIT, sem token; versão fixa `2.6.0`, persistente | T00 | [2026-12-06_ambiente-local-floci.md](decisoes/2026-12-06_ambiente-local-floci.md) |
| Serviços Floci iniciais | S3 + Secrets Manager (por ora, só Floci no Compose) | T00 | [2026-12-06_segredos-secrets-manager.md](decisoes/2026-12-06_segredos-secrets-manager.md) |
| Gerenciador de dependências | `uv` (decidido na T00) | T00 | [2026-12-06_gerenciador-dependencias.md](decisoes/2026-12-06_gerenciador-dependencias.md) |
| Fonte "tempo real" | WeatherAPI Free (current + forecast 3 dias) | T01 | `<data>_fontes-e-granularidade.md` |
| Fonte de backfill | Open-Meteo (ERA5, sem chave, não-comercial) | T01/T02B | `<data>_fontes-e-granularidade.md`, `<data>_backfill-open-meteo.md` |
| Cidades e frequência | A decidir na T01 | T01 | `<data>_cidades-e-frequencia.md` |
| Orquestrador | Apache Airflow (confirmado) | T04 | `<data>_orquestracao-airflow.md` |
| Engine analítica | **Em aberto** — candidato: ClickHouse | T05 | `<data>_warehouse-analitico.md` |
| Modelagem | A decidir na T05 | T05 | `<data>_modelagem-dimensional.md` |
| Ferramenta de BI | A decidir na T07 | T07 | `<data>_ferramenta-bi.md` |
| Arquitetura da IA | Adiada para a T08 | T08 | `<data>_arquitetura-ia.md` |
| CI/CD e deploy | A decidir na T09 | T09 | `<data>_ci-e-containerizacao.md` |
| Observabilidade/evolução | A decidir na T10 | T10 | `<data>_observabilidade-e-evolucao.md` |

---

## 3. Stack candidata — recomendações, benefícios e tradeoffs

Cada item abaixo é uma **recomendação**, não uma decisão final. A decisão acontece na task indicada e vira um arquivo próprio.

### 3.1 Python + `pyproject.toml` — T00
- **Por quê:** é a linguagem dominante em engenharia de dados e cobre ingestão, transformação, orquestração e IA com uma única base de código.
- **Benefícios:** ecossistema maduro (`requests`, `pydantic`, `boto3`, `pyarrow`, `dbt`, Airflow); fácil de testar.
- **Tradeoffs:** mais lento que Java/Scala em processamento puro — mitigado com Parquet, DuckDB/ClickHouse e Polars. Gerenciador de dependências: `uv`, decidido na T00 (ver decisão registrada).

### 3.2 Local-first com Floci AWS — T00
- **Por quê:** permite programar contra os SDKs da AWS sem conta, token ou fatura, e migrar depois trocando apenas o endpoint.
- **Benefícios:** MIT, sem autenticação, arranque rápido, S3 com versionamento e eventos, Secrets Manager, IAM, Glue e Athena disponíveis; ótimo para CI e para aprender conceitos de nuvem de verdade.
- **Tradeoffs:** projeto mais jovem que LocalStack/AWS (menos documentação e maturidade); emulação ≠ serviço real (há desvios documentados); o Athena local executa SQL via sidecar DuckDB, não pelo motor real do Athena; usar muitos serviços emulados ao mesmo tempo aumenta a complexidade para quem está aprendendo.
- **Escopo inicial:** apenas **S3 + Secrets Manager**. Glue/Athena ficam como evolução opcional.

### 3.3 Segredos no Secrets Manager (com `.env` só para config) — T00
- **Por quê:** a chave da WeatherAPI não pode viver no repositório nem no `.env`; o padrão de buscar segredo em runtime é o que se usa em produção.
- **Benefícios:** mesma API `boto3` da AWS real; fácil rotação; Airflow lê o segredo dentro da task, não no parse da DAG.
- **Tradeoffs:** mais setup (bootstrap do secret) e mais um serviço para operar; segredo local não tem a criptografia/rotação reais da AWS; exige cuidado para não logar o valor; testes precisam de mock ou do próprio Floci.

### 3.4 Cliente da API escrito à mão (`requests` + `tenacity` + `pydantic`) — T02
- **Por quê:** escrever o cliente ensina retry, backoff, rate limit, quota, watermark e contrato de dados — exatamente o conhecimento que você quer construir.
- **Benefícios:** controle total, transparente, fácil de testar com mock e de instrumentar.
- **Tradeoffs:** mais código e mais manutenção que usar `dlt`/Airbyte; essas ferramentas entregam rápido, mas escondem o que acontece. Sugestão: reimplementar com `dlt` na T09 como exercício de comparação.

### 3.5 Parquet + camadas Medallion (Raw → Silver → Gold) — T02/T03/T05
- **Por quê:** Parquet colunar é o formato padrão de analytics e é lido por ClickHouse, DuckDB, Spark, BigQuery e Snowflake.
- **Benefícios:** compressão, particionamento por `dt=YYYY-MM-DD`, imutabilidade, rastreabilidade e reprocessamento barato.
- **Tradeoffs:** não é ideal para updates frequentes (daí append-only + dedup); os dados ficam replicados entre camadas.

### 3.6 Apache Airflow — T04
- **Por quê:** é o orquestrador mais usado no mercado e aparece em praticamente toda vaga de engenharia de dados; DAGs são Python puro.
- **Benefícios:** ecossistema gigante, backfill nativo, UI madura, fácil de simular falhas e aplicar SLA/retries.
- **Tradeoffs:** é pesado para um projeto pequeno (vários containers), tem curva de aprendizado e exige uma configuração inicial chata. Alternativas consideradas: Dagster (melhor DX e tipagem) e Prefect (mais leve). **Confirmado por você na T04.**

### 3.7 Engine analítica / warehouse — T05 (decisão em aberto)

| Critério | ClickHouse local (motor real) | BigQuery emulado (Floci GCP / goccy) | Snowflake emulado |
|---|---|---|---|
| Fidelidade | Motor de verdade no seu Docker | Emulação de API/SQL, com desvios documentados | Não existe emulador local confiável |
| Dialeto SQL | Próprio: `ORDER BY` obrigatório em MergeTree, `ReplacingMergeTree` para dedup, `UPDATE`/`DELETE` assíncronos | GoogleSQL bem próximo do real | — |
| dbt | `dbt-clickhouse` mantido pela ClickHouse, cobertura menor da suíte de testes (SCD/snapshots exigem adaptação) | `dbt-bigquery` é o mais maduro | `dbt-snowflake` é maduro |
| Custo/operação | Grátis, mas você opera memória, discos e usuários | Grátis | — |
| Migração futura | ClickHouse Cloud — mesmo motor | BigQuery real — mesmo adaptador | — |
| Demanda no mercado | Média-alta e crescendo (analytics/observabilidade) | Alta | Alta |

- **Recomendação:** ClickHouse local com `dbt-clickhouse`, lendo Parquet direto do S3 do Floci via `s3()`. É o motor real, muito rápido, comprime bem e migra para ClickHouse Cloud quase sem mudança.
- **Tradeoffs:** dialeto próprio e maturidade menor do adaptador dbt; menos demanda em vagas que BigQuery/Snowflake; você opera o servidor.
- **Contra BigQuery emulado:** bom para aprender SDK/DDL/IAM, ruim para aprender comportamento real de performance.
- **Contra Snowflake emulado:** não há emulador confiável — descartado.
- **Decisão final:** na T05, com exercício comparativo e arquivo próprio.

### 3.8 dbt para transformação e qualidade — T06
- **Por quê:** é o padrão de facto para transformação analítica: SQL versionado, testes, documentação e linhagem.
- **Benefícios:** modelos `stg_/dim_/fct_`, `ref()`, testes `not_null`/`unique`/`relationships`, `dbt docs`.
- **Tradeoffs:** exige SQL e mais uma ferramenta; o adaptador depende da decisão da T05. Alternativa: pandas/Polars puro — mais simples para aprender, porém sem governança nem linhagem.

### 3.9 BI — T07
- **Metabase (recomendado):** sobe rápido em Docker e resolve dashboards simples. Tradeoff: menos poderoso.
- **Superset:** mais comum em empresas grandes e mais poderoso. Tradeoff: setup e operação bem mais complexos.

### 3.10 IA: text-to-SQL validado — T08
- **Por quê:** é o objetivo final — a IA responder perguntas usando os dados da pipeline.
- **Benefícios:** o LLM gera SQL, mas a execução passa por um executor somente-leitura com allowlist de tabelas e `LIMIT` obrigatório; o dicionário de dados do dbt e a dimensão `source_system` são contexto do prompt.
- **Tradeoffs:** LLM alucina SQL, custo por token, risco de vazar dados e de responder com confiança errada. Por isso são obrigatórios validação, fallback e um dataset de avaliação.
- **Alternativas:** RAG com `pgvector` sobre documentação e regras de negócio, ou abordagem híbrida. O MCP da WeatherAPI pode ser usado como contraponto ("IA consultando a API" vs. "IA consultando nosso warehouse").

### 3.11 Testes, CI/CD e containerização — T09
- **Por quê:** separa "código que funciona na minha máquina" de "código de engenheiro".
- **Benefícios:** `pytest` com fixtures sintéticas evita gastar cota da API; `ruff` padroniza; GitHub Actions pega regressões.
- **Tradeoffs:** configuração inicial e tempo de CI.

### 3.12 Observabilidade e evolução — T10
- **Por quê:** uma pipeline sem checagem de freshness/volume falha silenciosamente.
- **Benefícios:** runbook, alertas e métricas transformam o projeto em algo próximo de produção.
- **Tradeoffs:** mais serviços e mais configuração; inclui exercícios opcionais de PySpark e de comparação com BigQuery emulado para testar portabilidade.

---

## 4. Tasks

| Task | Título | Decisões principais | Status |
|---|---|---|---|
| [T00](tarefas/T00-setup.md) | Fundamentos, Floci e segredos | Ambiente, gerenciador de dependências, segredos | ✅ |
| [T01](tarefas/T01-api-e-fontes.md) | API, fontes e contrato de dados | Endpoints, cidades, frequência, papéis das fontes | ⬜ |
| [T02](tarefas/T02-ingestao-raw.md) | Ingestão resiliente para a camada Raw | Cliente, formato, particionamento, idempotência | ⬜ |
| [T02B](tarefas/T02B-backfill-open-meteo.md) | Backfill histórico com Open-Meteo | Modelo climático, período, granularidade | ⬜ |
| [T03](tarefas/T03-silver.md) | Camada Silver | Engine de transformação, dedup, validação | ⬜ |
| [T04](tarefas/T04-airflow.md) | Orquestração com Airflow | Agendamento, retries, backfill, segredo em runtime | ⬜ |
| [T05](tarefas/T05-warehouse.md) | Warehouse e modelo dimensional | Engine analítica, star schema vs. tabela larga | ⬜ |
| [T06](tarefas/T06-dbt-e-qualidade.md) | dbt e testes de qualidade | Adaptador dbt, política de testes | ⬜ |
| [T07](tarefas/T07-bi.md) | Consumo analítico / BI | Metabase vs. Superset | ⬜ |
| [T08](tarefas/T08-ia.md) | IA respondendo perguntas | Text-to-SQL vs. RAG vs. híbrido, validação | ⬜ |
| [T09](tarefas/T09-ci-cd.md) | Testes, CI/CD e containers | GitHub Actions, lint, build | ⬜ |
| [T10](tarefas/T10-monitoramento.md) | Monitoramento e evolução | Alertas, migração cloud, Spark | ⬜ |

Cada task contém no mínimo **3 exercícios práticos** (a maioria tem 4 + bônus).

---

## 5. Convenção para arquivos de decisão

Regras:

1. Um arquivo por decisão.
2. Nome: `docs/decisoes/AAAA-MM-DD_<slug>.md`, usando a **data em que a decisão foi realmente tomada**.
3. Se várias decisões nasceram na mesma task, crie vários arquivos — um por decisão.
4. Nunca apague uma decisão antiga: se ela mudar, crie um novo arquivo e marque o antigo como **superado** com link para o novo.

Template completo em [`decisoes/README.md`](decisoes/README.md).

Formato resumido:

```md
# <Título da decisão>

- **Data:** AAAA-MM-DD
- **Task:** Txx
- **Status:** aceita | superada por [link]

## Contexto
## Decisão
## Justificativa
## Benefícios
## Tradeoffs
## Alternativas consideradas
## Consequências
```

---

## 6. Referências e limites das fontes

### WeatherAPI (Free)
- 100.000 chamadas/mês, 10 requisições/s, previsão de 3 dias, **1 dia de histórico**.
- Dados "current" atualizados a cada 10–15 min; previsão a cada 4–6 h.
- O histórico da API é **previsão arquivada**, não medição real — documentar no dicionário de dados.
- Excedeu a cota: a API para de responder até o dia 1º do mês seguinte (UTC).
- Headers de rate limit: `X-RateLimit-Limit` e `X-RateLimit-Remaining`; 429 traz `Retry-After`.

### Open-Meteo Historical/Archive
- Gratuito para **uso não-comercial**, sem chave; licença **CC BY 4.0** (exigir atribuição).
- ERA5: desde 1940, 0,25°; ERA5-Land: desde 1950, 0,1°; ECMWF IFS: desde 2017, 9 km.
- Dados horários e diários; ERA5 tem ~5 dias de atraso.
- Aceita **várias coordenadas na mesma chamada** (listas separadas por vírgula), com `location_id` no CSV.
- É **reanalysis** (modelo + observações de estações, aeronaves, boias, radar e satélite), não medição direta.

### Floci (AWS)
- Endpoint único `http://localhost:4566`; credenciais fictícias aceitas.
- `boto3.client("s3", endpoint_url="http://localhost:4566", region_name="us-east-1")`.
- `boto3.client("secretsmanager", endpoint_url=...)`.
- Na migração para AWS real: remover `endpoint_url` e usar credenciais reais/IAM.

---

## 7. Como usar este roadmap

1. Abra a task atual, execute os exercícios na ordem.
2. Ao final, escreva o(s) arquivo(s) de decisão com a data de hoje.
3. Marque a task como ✅ no arquivo dela e na tabela deste documento.
4. Só avance para a próxima task depois que os critérios de conclusão forem atendidos.
