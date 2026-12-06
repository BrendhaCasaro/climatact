# T03 — Camada Silver

- **Status:** ⬜ Não iniciado
- **Task anterior:** [T02B](T02B-backfill-open-meteo.md)
- **Próxima:** [T04](T04-airflow.md)

## Objetivo

Transformar os dados crus das duas fontes numa camada limpa, tipada, deduplicada e auditável: timestamps UTC, `dt`, unidades padronizadas, chave natural e regras de qualidade.

## Contexto

Raw é imutável; Silver é onde você aplica sentido. Aqui você decide como resolver o principal conflito do projeto: os mesmos `cidade`/`event_ts` vindos de WeatherAPI e Open-Meteo, com unidades e naturezas diferentes. A regra central: **não apague a origem** — `source_system` permanece como coluna para a IA saber de onde veio cada valor.

## Decisões envolvidas

### 1. Engine de transformação
- **Recomendação:** Polars (rápido, expressivo) ou SQL puro no engine escolhido na T05. Pandas é aceitável se você quiser o caminho mais conhecido.
- **Por quê:** você vai repetir essas transformações várias vezes; uma API clara e previsível importa mais que micro-otimização.
- **Benefícios:** Polars é rápido e tem schema explícito; Pandas tem mais material de aprendizado.
- **Tradeoffs:** Pandas consome mais memória e tem comportamentos de tipo mais ambíguos; Polars tem sintaxe própria.

### 2. Regra de dedup
- **Recomendação:** chave `(source_system, cidade, event_ts)`; manter a linha com maior `extracted_at`.
- **Benefícios:** determinístico e auditável.
- **Tradeoffs:** se a previsão for revisada, a versão antiga some da Silver — mas continua no Raw.

### 3. Validação
- **Recomendação:** testes de schema e faixa plausível (ex.: `-90 <= temp_c <= 60`, `0 <= umidade_pct <= 100`) com Pandera/Great Expectations ou pytest.
- **Benefícios:** falha rápida antes de poluir o Gold.
- **Tradeoffs:** mais uma ferramenta, ou mais código de teste, para manter.

### 4. Colunas de auditoria
- **Obrigatório:** `ingested_at`, `extracted_at`, `source_system`, `dt`, `schema_version`.
- **Por quê:** sem isso, você não responde "de onde veio esse número?" quando a IA duvidar de uma resposta.

## Entregáveis

- `pipelines/transform_silver.py`.
- `src/climatact/rules/normalize.py` (unidades, fuso, WMO weather code → descrição).
- `tests/test_transform_silver.py` com fixtures sintéticas.
- Parquet Silver em `s3://climatact-silver/...`.

## Exercícios

1. **Timestamp correto.** Converta `last_updated` (epoch) e os `time` do Open-Meteo para `event_ts` em UTC e deriva `dt = date(event_ts)`. Escreva um teste com um instante próximo da meia-noite em fuso diferente para pegar bug de timezone.
2. **Deduplicação.** Crie uma fixture com 3 linhas duplicadas (mesma chave, `extracted_at` diferentes) e implemente a regra "mantém a mais recente". Verifique o resultado e confirme que a versão descartada continua no Raw.
3. **Qualidade executável.** Implemente validações de schema e faixa plausível. Injete uma linha com `temp_c = 999` e confirme que a transformação falha com mensagem clara — não que o valor passa silenciosamente.
4. **Dicionário de dados.** Escreva `docs/dicionario-de-dados.md` com o significado de cada coluna, unidade e fonte. Inclua um aviso explícito de que WeatherAPI = previsão arquivada e Open-Meteo = reanalysis quando se trata de histórico.

**Bônus:** meça o tempo de processar 100 mil linhas com Pandas vs. Polars e registre os números no relatório da task.

## Critérios de conclusão

- [ ] Timestamps em UTC e `dt` derivado, com teste de fuso.
- [ ] Dedup determinístico testado.
- [ ] Validação falha em dado inválido.
- [ ] Dicionário de dados escrito.

## Decisões a registrar ao concluir

- `docs/decisoes/<data>_transformacao-silver.md`

Use o template em [`../decisoes/README.md`](../decisoes/README.md).
