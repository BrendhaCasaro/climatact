# T05 — Warehouse e modelo dimensional

- **Status:** ⬜ Não iniciado
- **Task anterior:** [T04](T04-airflow.md)
- **Próxima:** [T06](T06-dbt-e-qualidade.md)

## Objetivo

**Decidir a engine analítica** (em aberto até aqui) e construir o modelo Gold: fatos, dimensões e consultas analíticas sobre os dados unificados.

## Contexto

Você pediu para decidir a engine aqui. O candidato recomendado é **ClickHouse local**, mas a decisão é sua. O ponto importante: manter os modelos portáteis e registrar os tradeoffs — essa escolha afeta o adaptador dbt da T06 e a forma como a IA vai consultar os dados na T08.

## Decisão em aberto: qual engine?

| Critério | ClickHouse local (motor real) | BigQuery emulado (Floci GCP / goccy) | DuckDB local | Postgres local |
|---|---|---|---|---|
| Fidelidade | Motor de verdade no Docker | Emulação com desvios documentados | Embedded, real, single-node | Real, porém OLTP |
| Dialeto SQL | Próprio (`ORDER BY` em MergeTree, `ReplacingMergeTree`, mutações async) | GoogleSQL próximo do real | SQL analítico, muito completo | SQL padrão |
| dbt | `dbt-clickhouse` mantido pela ClickHouse; cobertura menor da suíte (SCD/snapshots exigem adaptação) | `dbt-bigquery`, o mais maduro | `dbt-duckdb`, maduro | `dbt-postgres`, maduro |
| Custo/operação | Grátis; você opera memória/discos/usuários | Grátis | Grátis, zero servidor | Grátis |
| Escala | Bilhões de linhas numa máquina | Nuvem em produção | Limitado a um nó | Limitado para analytics |
| Migração futura | ClickHouse Cloud — mesmo motor | BigQuery real — mesmo adaptador | — | RDS |
| Demanda no mercado | Média-alta, crescendo | Alta | Baixa | Média |

**Recomendação:** ClickHouse local lendo Parquet do S3 do Floci via `s3()` — é o motor real, rápido, comprime bem e migra para ClickHouse Cloud quase sem mudança.
**Tradeoffs:** dialeto próprio e adaptador dbt menos maduro; você opera o servidor; menos demanda em vagas que BigQuery/Snowflake.
**Por que não Snowflake emulado:** não existe emulador local confiável.
**Por que não BigQuery emulado como principal:** ótimo para aprender SDK/DDL/IAM, ruim para aprender performance e comportamento real — mas vale um exercício de portabilidade na T10.

## Decisões envolvidas

### 1. Engine analítica
- A decidir no exercício 1, com arquivo `docs/decisoes/<data>_warehouse-analitico.md`.

### 2. Modelagem: star schema vs. tabela larga
- **Recomendação:** star schema com `fato_observacao` (granularidade: uma linha por cidade, timestamp e fonte), `dim_cidade`, `dim_condicao`, `dim_fonte`.
- **Por quê:** é o modelo mais ensinado e usado, e obriga você a declarar granularidade — essencial para a IA não errar agregações.
- **Benefícios:** consultas claras, dimensões reutilizáveis, fácil de estender.
- **Tradeoffs:** mais joins e mais tabelas; uma tabela larga é mais simples, porém repete atributos e dificulta evolução.

### 3. Carga incremental
- **Recomendação:** `event_ts > max(event_ts)` por `(cidade, fonte)`, com reexecução segura.
- **Tradeoffs:** em ClickHouse, "upsert" via `ReplacingMergeTree` tem dedup eventual — não é transação; documentar.

## Entregáveis

- Engine escolhida rodando em Docker Compose.
- Modelos `dim_cidade`, `dim_condicao`, `dim_fonte`, `fato_observacao`.
- `docs/dicionario-de-dados.md` atualizado com granularidade da fato.
- Arquivo de decisão da engine.

## Exercícios

1. **Decida e justifique.** Escreva uma página comparando ClickHouse, BigQuery emulado, DuckDB e Postgres usando a tabela acima. Escolha uma, escreva o arquivo de decisão com data de hoje e explique em voz alta os tradeoffs para uma pessoa imaginária do time.
2. **Modele.** Crie as dimensões e a fato com chaves e relações. Documente explicitamente: "uma linha da fato = uma observação de uma cidade, em um instante, segundo uma fonte".
3. **Consultas analíticas.** Escreva 3 queries: (a) média móvel de 7 dias da temperatura por cidade, (b) dia mais quente do mês em cada cidade, (c) comparativo da média de umidade entre duas cidades, separando por `source_system`.
4. **Carga incremental.** Implemente a carga com watermark por `(cidade, fonte)` e rode duas vezes seguidas. Prove que não duplicou linhas.

**Bônus:** se escolher ClickHouse, carregue direto do Parquet no S3 com a table function `s3()`; se escolher outra engine, carregue via `pyarrow` e compare os tempos.

## Critérios de conclusão

- [ ] Decisão da engine registrada com data.
- [ ] Fato e dimensões criadas e documentadas.
- [ ] 3 consultas retornando resultados corretos.
- [ ] Reexecução sem duplicatas.

## Decisões a registrar ao concluir

- `docs/decisoes/<data>_warehouse-analitico.md`
- `docs/decisoes/<data>_modelagem-dimensional.md`

Use o template em [`../decisoes/README.md`](../decisoes/README.md).
