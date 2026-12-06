# T04 — Orquestração com Airflow

- **Status:** ⬜ Não iniciado
- **Task anterior:** [T03](T03-silver.md)
- **Próxima:** [T05](T05-warehouse.md)

## Objetivo

Agendar, retryar e fazer backfill da ingestão e da transformação com **Apache Airflow**, buscando a chave da API no Secrets Manager **dentro da task** — nunca no parse da DAG.

## Contexto

Você confirmou Airflow como orquestrador. É o mais usado no mercado e aparece em praticamente toda vaga de engenharia de dados. Aqui você aprende a parte operacional: `start_date`, `schedule`, `catchup`, retries, backfill e quality gate.

## Decisões envolvidas

### 1. Orquestrador (confirmado)
- **Decisão:** Apache Airflow.
- **Por quê:** dominante no mercado, DAGs em Python, ecossistema e UI maduros, backfill nativo.
- **Benefícios:** muitas integrações e documentação; fácil de simular falhas.
- **Tradeoffs:** pesado para projeto pequeno (vários containers), curva de aprendizado, configuração inicial chata.
- **Alternativas consideradas:** Dagster (DX melhor e type-safe) e Prefect (mais leve).

### 2. Frequência e backfill
- **Recomendação:** `schedule` alinhado à T01 (ex.: 15 min), `catchup=False` para o dia a dia, e backfill manual controlado para o passado.
- **Por quê:** `catchup=True` com `start_date` antigo pode disparar milhares de runs e estourar a cota.
- **Tradeoffs:** backfill manual exige discipline operacional, mas é seguro.

### 3. Segredo em runtime
- **Recomendação:** `get_secret()` chamado dentro da callable da task.
- **Por quê:** o parser da DAG roda em todos os workers; ler segredo no topo do arquivo expõe o valor e quebra quando o cofre está fora.
- **Benefícios:** alinhado com produção; facilita rotação sem redeploy da DAG.
- **Tradeoffs:** mais uma chamada por task (cache curto resolve).

### 4. Quality gate
- **Recomendação:** a task de publicar no Gold só roda se os testes da T03 passarem.

## Entregáveis

- `dags/ingest_weather.py` e `dags/transform_weather.py`.
- `docker-compose.yml` atualizado com Airflow (webserver, scheduler, worker, metadata DB).
- `src/climatact/secrets.py` com `get_weatherapi_key()`.
- `README.md` com comandos de trigger e backfill.

## Exercícios

1. **Primeira DAG.** Suba o Airflow e crie `ingest_weather` com `start_date`, `schedule`, `catchup=False`, `retries=2`, `retry_delay` e `owner`. Rode manualmente pela UI e pela CLI (`airflow dags trigger`).
2. **Parâmetros fora do código.** Coloque a lista de cidades numa Airflow Variable e o secret id numa Connection/Variable. Refaça a DAG para ler esses valores e confirme que nada está hardcoded.
3. **Falha e retry.** Simule a API fora (flag de mock ou host inválido) e observe retries e logs. Depois faça um backfill de 3 dias (`airflow dags backfill`) e confirme que as partições criadas não duplicaram dados.
4. **Segredo em runtime.** Escreva um teste que falha se `get_weatherapi_key()` for chamado no nível do módulo da DAG (parse time) — ele só pode ser chamado dentro da task.

**Bônus:** adicione uma task `quality_gate` que executa os testes da T03 e só libera a publicação se passarem; simule uma falha e veja a DAG parar antes do Gold.

## Critérios de conclusão

- [ ] DAG aparece na UI e roda manualmente e por schedule.
- [ ] Cidades e secret id vêm de configuração externa.
- [ ] Retry e backfill observados.
- [ ] Segredo lido em runtime, testado.

## Decisões a registrar ao concluir

- `docs/decisoes/<data>_orquestracao-airflow.md`
- `docs/decisoes/<data>_frequencia-e-backfill.md`

Use o template em [`../decisoes/README.md`](../decisoes/README.md).
