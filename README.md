# Climatact

Pipeline **local** de ingestão, transformação e análise de dados climáticos. Projeto de
aprendizado: tudo roda em Docker sem conta ou fatura em nuvem, mas com os mesmos SDKs
(`boto3`, `requests`, `pydantic`) usados em produção — a migração futura para AWS troca
poucas linhas de configuração.

- **T00 (este passo):** estrutura, dependências com `uv`, Floci AWS e segredos no Secrets Manager.
- **T04:** entram o Airflow e o Postgres de metadados. Por enquanto o Compose só sobe o Floci.

## Estrutura

```
climatact/
├── src/climatact/        # código de domínio (settings, clientes, schemas)
├── pipelines/            # scripts de entrada da pipeline
├── dags/                 # DAGs do Airflow (T04)
├── dbt/                  # modelos de transformação (T06)
├── tests/                # pytest com mocks, sem rede
├── scripts/              # bootstrap do secret e utilitários
├── data/
│   ├── raw/              # dados imutáveis (ignorados pelo Git)
│   ├── silver/           # dados limpos
│   └── gold/             # fatos e dimensões
├── docs/                 # roadmap, tasks e decisões
├── pyproject.toml        # dependências e configuração de ruff/pytest
├── uv.lock               # versões exatas resolvidas pelo uv
└── docker-compose.yml    # Floci na porta 4566
```

## Do zero

### 1. Pré-requisitos

- Docker 23+ com o plugin `docker compose` v2+.
- [uv](https://docs.astral.sh/uv/) instalado (`uv --version`).
- Python 3.11+ (o repositório fixa 3.13 em `.python-version`).

### 2. Dependências

```bash
cp .env.example .env       # configuracao sem segredos; .env e ignorado pelo Git
uv sync                    # cria .venv, instala deps e gera uv.lock
uv run python -c 'from climatact.settings import Settings; print(Settings())'
```

O último comando é o *smoke test*: deve imprimir a configuração com endpoint
`http://localhost:4566` e credenciais fictícias (`test`). Nenhuma chave real aparece.

### 3. Subir o emulador

```bash
docker compose up -d
docker compose ps
```

Prove que o boto3 está falando com o Floci (não com a AWS real):

```bash
uv run python - <<'PY'
import boto3

s3 = boto3.client(
    "s3",
    endpoint_url="http://localhost:4566",
    region_name="us-east-1",
    aws_access_key_id="test",
    aws_secret_access_key="test",
)
s3.create_bucket(Bucket="climatact-raw")
print([bucket["Name"] for bucket in s3.list_buckets()["Buckets"]])
PY
```

O bucket e o secret sobrevivem a `docker compose down` porque o Floci usa o volume nomeado
`floci-data` em modo persistente.

### 4. Guardar a chave da WeatherAPI no Secrets Manager

A chave **nunca** vai para o `.env`, para o código, para logs ou para o Git. Ela é lida
da variável de ambiente apenas durante o bootstrap e depois buscada em runtime:

```bash
read -sr WEATHERAPI_API_KEY     # -s evita ecoar; -r preserva caracteres especiais
export WEATHERAPI_API_KEY
uv run python scripts/bootstrap_secrets.py
unset WEATHERAPI_API_KEY
```

O script é idempotente: cria o secret `climatact/weatherapi-key` se ele não existir e o
atualiza se já existir. Ele imprime apenas o nome do secret, nunca o valor.

Na aplicação, a leitura é feita assim:

```python
from climatact.settings import Settings

chave = Settings().weatherapi_key()  # GetSecretValue em runtime
```

### 5. Qualidade

```bash
uv run pytest
uv run ruff check .
uv run ruff format --check .
uv run pre-commit install      # instala os hooks locais de ruff no .git/hooks
```

Os testes usam `unittest.mock` para simular o boto3: não dependem de rede, de Docker nem
de segredo real.

## Como migrar para AWS

Quando o projeto sair do local, estas são as linhas que mudam:

1. Em `src/climatact/settings.py`, remover `endpoint_url=self.aws_endpoint_url` da chamada
   `boto3.client(...)` — o SDK passa a usar o endpoint real da AWS.
2. Substituir `aws_access_key_id="test"` / `aws_secret_access_key="test"` por uma IAM role
   (ou `AWS_PROFILE` no desenvolvimento). Nada de credenciais no código.
3. Ajustar `WEATHERAPI_SECRET_ID`, `S3_BUCKET` e `AWS_DEFAULT_REGION` para os valores reais.
4. Dar as permissões IAM mínimas: `secretsmanager:GetSecretValue` e
   `s3:ListBucket` + `s3:PutObject`/`s3:GetObject`.
5. Rodar o mesmo `bootstrap_secrets.py` contra a AWS (ou criar o secret pelo console/Terraform).
6. `docker-compose.yml` deixa de ser usado em produção: S3 e Secrets Manager viram serviços
   gerenciados. O código da pipeline permanece o mesmo.
