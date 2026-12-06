# T00 — Fundamentos, Floci e segredos

- **Status:** ✅ Concluído em 2026-12-06
- **Task anterior:** — (primeira task)
- **Próxima:** [T01](T01-api-e-fontes.md)

## Objetivo

Deixar o repositório pronto para desenvolvimento: estrutura de pastas, dependências versionadas, ambiente local em Docker com **Floci AWS** e a chave da WeatherAPI guardada no **Secrets Manager** — nunca no código nem no `.env`.

## Contexto

Antes de escrever pipeline, precisamos de um chão sólido. Aqui você decide como o projeto é executado e como os segredos são tratados. Essas escolhas afetam todas as tasks seguintes, então vale fazer com calma e registrar bem.

## Decisões envolvidas

### 1. Ambiente local com Floci AWS
- **Recomendação:** Docker Compose com Floci na porta 4566, mais os serviços de suporte (Airflow e Postgres para metadados do Airflow na T04).
- **Por quê:** você quer tudo local e fácil de migrar para AWS. O Floci expõe os mesmos endpoints dos SDKs reais, então a migração é trocar `endpoint_url` e credenciais.
- **Benefícios:** MIT, sem token, sem conta, sem fatura; same-code locally and in AWS; S3 com versionamento/eventos disponível desde já.
- **Tradeoffs:** é um projeto mais jovem que LocalStack/AWS; emulação tem desvios documentados; se você usar Athena local, ele roda DuckDB por baixo, não o motor real.
- **Alternativas consideradas:** MinIO puro (mais simples, porém só storage e menos "shape" de AWS); cloud real desde já (mais realista, mas custo e IAM); LocalStack (mais maduro, porém licença restritiva desde 2026).

### 2. Segredos no Secrets Manager
- **Recomendação:** `boto3.client("secretsmanager", endpoint_url=...)` buscando a chave em runtime. `.env.example` fica apenas com configuração não sensível.
- **Por quê:** é o padrão de produção e evita vazamento da chave no Git.
- **Benefícios:** a migração para AWS não muda o código; facilita rotação; ensina a buscar segredo dentro da task do Airflow (não no parse da DAG).
- **Tradeoffs:** bootstrap inicial do secret; segredo local não tem criptografia/rotação reais; risco de logar o valor se você não tomar cuidado; testes precisam de mock.
- **Alternativas consideradas:** `.env` + `pydantic-settings` (mais simples, porém menos realista); cofre como Vault/HCP (mais poderoso, porém pesado para estudo).

### 3. Gerenciador de dependências
- **A decidir:** `pip` + `venv`, `uv`, `poetry` ou `pip-tools`.
- **Recomendação:** `uv` se você quiser velocidade e reprodutibilidade com `uv.lock`; `pip` + `venv` se quiser o caminho mais didático e universal.
- **Benefícios/tradeoffs:** `uv` é muito rápido e moderno, porém é mais uma ferramenta para aprender; `pip` é onipresente, porém mais lento e com resolução de dependências menos rigorosa.

### 4. Estrutura de pastas
- **Recomendação:** separar `src/climatact/` (código de domínio), `pipelines/` (scripts de entrada), `dags/`, `dbt/`, `tests/`, `data/`, `docs/`, `scripts/`.
- **Benefícios:** espelha a separação real entre código de aplicação, orquestração e transformação.
- **Tradeoffs:** mais pastas no início; vale a pena para não virar "um script só" depois.

## Entregáveis

- `pyproject.toml` com dependências mínimas (`boto3`, `pydantic`, `pydantic-settings`, `requests`, `tenacity`, `pyarrow`, `pytest`, `ruff`).
- `.env.example` com `AWS_ENDPOINT_URL=http://localhost:4566`, `AWS_DEFAULT_REGION=us-east-1`, `S3_BUCKET=climatact-raw`, `WEATHERAPI_SECRET_ID=climatact/weatherapi-key`.
- `.gitignore` cobrindo `.env`, `__pycache__/`, `.venv/`, `logs/`, `data/raw/`.
- `docker-compose.yml` com Floci (porta 4566) e Postgres (metadados do Airflow).
- `scripts/bootstrap_secrets.py` criando o secret no Floci a partir de uma variável de ambiente temporária.
- `src/climatact/settings.py`: config não sensível vem do `.env`; a chave da API vem do Secrets Manager.
- `README.md` com o passo a passo "do zero".

## Exercícios

1. **Estrutura e dependências.** Crie a estrutura de diretórios e o `pyproject.toml`. Instale as dependências no ambiente escolhido e rode um smoke test `python -c "from climatact.settings import Settings; print(Settings())"`.
2. **Subir o Floci.** Escreva o `docker-compose.yml`, suba os serviços e confirme que `curl http://localhost:4566` responde. Crie um bucket de teste com `boto3` e liste os buckets para provar que o SDK está apontando para o emulador.
3. **Segredo de verdade.** Implemente `scripts/bootstrap_secrets.py` (usando `CreateSecret` via boto3) e `settings.py` (usando `GetSecretValue`). Escreva um teste que **falha** quando o secret não existe e outro que passa com um mock do boto3.
4. **Qualidade desde o dia 1.** Configure `ruff` e `pre-commit`; rode num arquivo com erro de estilo e confirme a correção automática.

**Bônus:** escreva no README uma seção "Como migrar para AWS" listando exatamente quais linhas mudam (endpoint, credenciais, nome do secret).

## Critérios de conclusão

- [ ] `docker compose up -d` sobe sem erro e o bucket existe.
- [ ] A chave da WeatherAPI não aparece em nenhum arquivo versionado.
- [ ] `pytest` passa, incluindo o teste de secret ausente.
- [ ] README permite que outra pessoa reproduza o setup do zero.

## Decisões a registrar ao concluir

- `docs/decisoes/<data>_ambiente-local-floci.md`
- `docs/decisoes/<data>_segredos-secrets-manager.md`
- `docs/decisoes/<data>_gerenciador-dependencias.md`

Use o template em [`../decisoes/README.md`](../decisoes/README.md).
