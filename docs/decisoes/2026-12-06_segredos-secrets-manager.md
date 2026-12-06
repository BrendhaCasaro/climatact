# Segredos no Secrets Manager

- **Data:** 2026-12-06
- **Task:** T00 — Fundamentos, Floci e segredos
- **Status:** aceita

## Contexto

A chave da WeatherAPI não pode viver no repositório, no `.env`, em logs ou em mensagens.
Ao mesmo tempo, o código precisa obtê-la em runtime — inclusive dentro de tasks do
Airflow no futuro — e a migração para AWS não deve reescrever essa leitura.

## Decisão

Guardar a chave no **Secrets Manager do Floci**, sob `climatact/weatherapi-key`, e buscá-la
em runtime com `boto3.client("secretsmanager", endpoint_url=...)` em
`Settings.weatherapi_key()`. O bootstrap (`scripts/bootstrap_secrets.py`) lê o valor apenas
da variável de ambiente `WEATHERAPI_API_KEY`, é idempotente (cria ou atualiza) e nunca
imprime o valor. O `.env.example` fica só com configuração não sensível. A pessoa usuária
executa o bootstrap localmente, usando `read -sr` para não deixar a chave no histórico do shell.

## Justificativa

É o padrão de produção: segredo fora do código, buscado no momento do uso, com rotação
simples. Usar a API da AWS desde o início ensina o caminho real e evita um "modo local"
paralelo na migração. O bootstrap separa a operação manual (uma vez) do código da pipeline
(todas as execuções).

## Benefícios

- Nenhum valor sensível é versionado; `.env` contém apenas endpoint, região, bucket e ID do secret.
- A migração para AWS não altera `weatherapi_key()` — muda só `endpoint_url`/credenciais.
- Testes usam `unittest.mock`: não dependem de rede, Floci nem segredo real.
- Rotação = atualizar o secret; as próximas execuções já leem o novo valor.

## Tradeoffs

- Bootstrap inicial é um passo manual adicional, feito pela pessoa usuária.
- O Segredo local não tem a criptografia, o IAM e a rotação automática da AWS real.
- Existe risco de logar o valor se alguém imprimir `Settings()` com um secret embutido;
  por isso a leitura nunca é logada e os testes usam valores fictícios.
- `get_secret_value` é uma chamada a mais por execução (sem custo no Floci).

## Alternativas consideradas

| Alternativa | Por que não foi escolhida |
|---|---|
| `.env` + `pydantic-settings` para a chave | Mais simples, porém menos realista e incentivaria versionar/vazar o valor. |
| Vault / HCP | Mais poderoso, porém pesado demais para um projeto de estudo local. |
| Chave fixa em código ou fixture versionada | Inaceitável: vazamento garantido. |

## Consequências

`settings.py` concentra a configuração e os clientes boto3; `bootstrap_secrets.py` é o único
lugar que escreve o secret. As tasks T01/T02 leem a chave via `Settings().weatherapi_key()`.
Na T04, a task do Airflow deve chamar esse método dentro da task, não no parse da DAG.

## Verificação

`uv run pytest` passa com 5 testes (ausente, presente, JSON, env e endpoint). Validação
manual: secret temporário criado no Floci, lido por `weatherapi_key()` e removido — sem
valor real envolvido. A chave da WeatherAPI não aparece em nenhum arquivo versionado.
