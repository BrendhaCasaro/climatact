# T06 — dbt e testes de qualidade

- **Status:** ⬜ Não iniciado
- **Task anterior:** [T05](T05-warehouse.md)
- **Próxima:** [T07](T07-bi.md)

## Objetivo

Mover as transformações para **dbt**, com modelos versionados em SQL, testes automáticos, documentação e linhagem. A camada Silver e o Gold passam a ser construídos pelo dbt — não por scripts soltos.

## Contexto

dbt é o padrão de facto para transformação analítica. Aqui você aprende `ref()`, `sources`, testes e docs — e, de quebra, produz o dicionário de dados que a IA da T08 vai consumir. O adaptador depende da decisão da T05.

## Decisões envolvidas

### 1. dbt vs. SQL/pandas soltos
- **Recomendação:** dbt.
- **Por quê:** SQL versionado, testes nativos, linhagem e documentação "de graça".
- **Benefícios:** mudanças revisáveis em Git, `dbt test` no CI (T09), `dbt docs` para a IA.
- **Tradeoffs:** exige SQL e mais uma ferramenta; se a engine for ClickHouse, o adaptador tem cobertura menor da suíte de testes e SCD/snapshots exigem adaptação.
- **Alternativa:** manter transformações em Polars — mais simples, porém sem governança nem linhagem.

### 2. Adaptador
- **Decisão derivada da T05:** `dbt-clickhouse`, `dbt-bigquery`, `dbt-duckdb` ou `dbt-postgres`.
- **Atenção:** funções proprietárias (ex.: `SAFE_CAST`, `QUALIFY`, `toYYYYMM`) quebram portabilidade. Prefira SQL ANSI sempre que possível.

### 3. Política de testes
- **Recomendação:** `not_null` e `unique` nas chaves, `relationships` nas FKs, `accepted_values` em `weather_code`/`source_system`, mais `dbt source freshness`.
- **Benefícios:** quebra cedo quando a API muda de schema.
- **Tradeoffs:** testes demoram mais a rodar e exigem manutenção quando o contrato muda.

## Entregáveis

- `dbt/dbt_project.yml`, `profiles.yml` (com segredo vindo do ambiente, nunca hardcoded).
- `models/sources.yml`, `models/staging/`, `models/marts/`.
- `tests/` com testes customizados se necessário.
- `docs/dicionario-de-dados.md` gerado/atualizado a partir do dbt.

## Exercícios

1. **Migre para dbt.** Converta as transformações da T03 e os modelos da T05 em `stg_weatherapi`, `stg_open_meteo`, `dim_cidade`, `dim_fonte`, `fato_observacao`, usando `ref()` e `source()`. Rode `dbt run` até passar.
2. **Testes nativos.** Adicione `not_null` e `unique` na chave da fato, `relationships` para as dimensões e `accepted_values` para `source_system`. Rode `dbt test`; injete um duplicado proposital e confirme que o teste falha.
3. **Freshness.** Configure `sources.yml` com `freshness` (warn_after/error_after) e execute `dbt source freshness`. Simule uma fonte parada e veja o alerta.
4. **Documentação e linhagem.** Descreva cada modelo e coluna no `schema.yml`, rode `dbt docs generate` e abra o `dbt docs serve`. Explique o grafo raw → staging → marts em um parágrafo.

**Bônus:** crie um teste customizado (singular test) que verifica se a soma de `precip_mm` diária bate com a média horária × 24 dentro de uma tolerância.

## Critérios de conclusão

- [ ] `dbt build` (run + test) passa do zero.
- [ ] Testes falham em dados propositalmente inválidos.
- [ ] Freshness configurado.
- [ ] Docs geradas e dicionário atualizado.

## Decisões a registrar ao concluir

- `docs/decisoes/<data>_dbt-e-testes.md`

Use o template em [`../decisoes/README.md`](../decisoes/README.md).
