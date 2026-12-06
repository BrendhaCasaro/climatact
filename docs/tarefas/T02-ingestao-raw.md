# T02 — Ingestão resiliente para a camada Raw

- **Status:** ⬜ Não iniciado
- **Task anterior:** [T01](T01-api-e-fontes.md)
- **Próxima:** [T02B](T02B-backfill-open-meteo.md)

## Objetivo

Implementar o cliente Python que busca dados da WeatherAPI e grava **Parquet particionado no S3 do Floci**, com retry, backoff, rate limiting, idempotência e colunas de auditoria (`source_system`, `extracted_at`, `ingested_at`).

## Contexto

Esta é a primeira parte "de verdade" da pipeline. Aqui você aprende a lidar com falhas de API, quota, rate limit e reexecução — os problemas que aparecem em ingestão real. O raw deve ser imutável e sempre reprocessável.

## Decisões envolvidas

### 1. Cliente: `requests` à mão vs. `dlt`/Airbyte
- **Recomendação:** escrever à mão com `requests` + `tenacity` + Pydantic.
- **Por quê:** você está aprendendo; escrever o cliente expõe retry, backoff, 429, watermark e contrato.
- **Benefícios:** controle total e testes determinísticos com mock.
- **Tradeoffs:** mais código para manter. A T09 inclui uma reimplementação com `dlt` para comparar.
- **Alternativas:** `dlt` (rápido, menos controle, mais caixa-preta); Airbyte (UI, porém pesado para estudo).

### 2. Formato e compressão
- **Recomendação:** Parquet com compressão ZSTD ou Snappy.
- **Por quê:** colunar, compressível, lido por clickhouse/DuckDB/Spark/BigQuery.
- **Benefícios:** muito menos espaço que JSON; leitura por coluna.
- **Tradeoffs:** não é legível por humano (guarde também o JSON bruto de exemplo na T01); escrita exige `pyarrow`.

### 3. Particionamento
- **Recomendação:** `s3://climatact-raw/weatherapi/dt=YYYY-MM-DD/cidade=<slug>.parquet`.
- **Por quê:** partições por data permitem backfill e reprocessamento seletivo.
- **Benefícios:** consultas e deletes lógicos baratos; padrão Hive compatível com Athena/Glue.
- **Tradeoffs:** excesso de partições pequenas prejudica performance — controlar a frequência (T01).

### 4. Idempotência
- **Recomendação:** chave natural `(source_system, cidade, event_ts)`; reexecutar o mesmo dia sobrescreve a partição ou faz dedup na leitura.
- **Por quê:** a DAG vai retryar e fazer backfill; sem idempotência você duplica dados.
- **Tradeoffs:** exige cuidado com a semântica de "versão" quando a previsão muda.

## Entregáveis

- `src/climatact/clients/weatherapi.py` com `WeatherAPIClient`.
- `pipelines/ingest_weatherapi.py` com a entrypoint.
- `tests/test_weatherapi_client.py` com mocks de 429/5xx.
- Parquet gravado no bucket `climatact-raw` do Floci.

## Exercícios

1. **Cliente com retry.** Implemente `WeatherAPIClient` com `tenacity`: retry em HTTP 429 e 5xx, backoff exponencial com jitter, limite de tentativas e respeito ao header `Retry-After`. Teste com mock que devolve 429 duas vezes e depois 200 — e verifique que a resposta final é usada.
2. **Escrita particionada.** Escreva o Parquet em `s3://climatact-raw/weatherapi/dt=.../cidade=....parquet` com as colunas de auditoria. Rode a ingestão **duas vezes no mesmo dia** e prove que não houve duplicação (conte as linhas antes e depois).
3. **Instrumentação.** Adicione logs estruturados com: cidades processadas, chamadas feitas, `X-RateLimit-Remaining`, duração e hash do payload. Escreva um teste que garante que a chave da API nunca aparece nos logs.
4. **Leitura de volta.** Com `boto3`, liste os objetos do bucket e leia um Parquet de volta com `pyarrow.parquet`, conferindo schema e número de linhas.

**Bônus:** simule quota esgotada (429 com código de erro de quota) e verifique que a pipeline falha de forma explícita, com mensagem útil — não em silêncio.

## Critérios de conclusão

- [ ] Retry com backoff testado.
- [ ] Reexecução no mesmo dia não duplica registros.
- [ ] Logs não vazam segredo.
- [ ] Parquet legível do S3 do Floci.

## Decisões a registrar ao concluir

- `docs/decisoes/<data>_cliente-e-formato-raw.md`

Use o template em [`../decisoes/README.md`](../decisoes/README.md).
