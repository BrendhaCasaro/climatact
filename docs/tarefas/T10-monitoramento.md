# T10 — Monitoramento, custos e evolução

- **Status:** ⬜ Não iniciado
- **Task anterior:** [T09](T09-ci-cd.md)
- **Próxima:** — (fechamento do roadmap)

## Objetivo

Fazer a pipeline "operável": checagens de freshness e volume, alertas, runbook de incidentes e um plano de evolução com priorização. Fechar com exercícios opcionais de PySpark e de portabilidade para BigQuery emulado.

## Contexto

Uma pipeline de dados falha silenciosamente se ninguém olha. Aqui você cria as checagens que respondem "os dados estão atualizados?", "chegaram linhas suficientes?" e "o que faço quando a API para?". Depois, você decide o que vem depois do projeto.

## Decisões envolvidas

### 1. Observabilidade
- **Recomendação:** checagens de freshness (`dbt source freshness`, T06), volume mínimo por dia e log estruturado com `run_id`.
- **Benefícios:** detecta falha antes do usuário da IA ou do dashboard.
- **Tradeoffs:** mais checks para manter e ajustar quando a frequência mudar.

### 2. Alertas
- **A decidir:** log + falha na DAG (mínimo), webhook Slack/Telegram (opcional).
- **Recomendação:** começar com falha explícita na DAG e log estruturado; webhook depois.
- **Tradeoffs:** integração externa adiciona credenciais e configuração.

### 3. Evolução
- **A decidir:** migração real para AWS (S3 + Secrets Manager + engine gerenciada), inclusão de PySpark, ou aprofundar a IA.
- **Recomendação:** priorize migração AWS antes de PySpark, porque o Floci já preparou o código para isso.
- **Tradeoffs:** PySpark é muito demandado no mercado, porém pesado sem escala real.

## Entregáveis

- Checks de freshness/volume no dbt/Airflow.
- `docs/runbook.md` com incidentes e ações.
- `docs/tarefas/T10-evolucao.md` com 3 melhorias priorizadas.
- Arquivo de decisão de observabilidade.

## Exercícios

1. **Freshness e volume.** Configure uma checagem que falha se a última linha da fato tiver mais de 24 h ou se o volume diário cair abaixo de um limiar. Rode com dados normais e com `extracted_at` antigo para ver a falha.
2. **Runbook.** Escreva `docs/runbook.md` com pelo menos 4 cenários: API 429, cota do mês esgotada, mudança de schema da API, DAG parada. Para cada um: sintoma, diagnóstico e ação.
3. **Priorização.** Liste 3 melhorias com impacto e esforço estimados. Justifique a ordem — por exemplo: (1) migração AWS, (2) RAG para regras de negócio, (3) PySpark.
4. **Simulação de incidente.** Desligue o Floci, rode a DAG e confirme que o alerta/falha aparece. Restaure e documente o que você aprendeu sobre recuperação.

**Bônus 1 (PySpark):** escreva um job que lê o Parquet do S3 e calcula os mesmos agregados da T05; compare resultados e tempo com a engine escolhida.
**Bônus 2 (portabilidade):** rode o mesmo projeto dbt contra o emulador de BigQuery do Floci GCP e liste quantos modelos precisaram de adaptação. Isso mede o custo real da portabilidade que você preservou na T05/T06.

## Critérios de conclusão

- [ ] Check de freshness/volume falha em dados velhos.
- [ ] Runbook escrito com 4 cenários.
- [ ] Incident simulation documentado.
- [ ] Melhorias priorizadas.
- [ ] Todas as tasks marcadas como ✅ no roadmap.

## Decisões a registrar ao concluir

- `docs/decisoes/<data>_observabilidade-e-evolucao.md`

Use o template em [`../decisoes/README.md`](../decisoes/README.md).
