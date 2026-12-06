# Ambiente local com Floci AWS

- **Data:** 2026-12-06
- **Task:** T00 — Fundamentos, Floci e segredos
- **Status:** aceita

## Contexto

O projeto precisa rodar 100% local, sem conta ou fatura em nuvem, mas com os mesmos SDKs
da AWS para que a migração futura seja barata. Também precisamos de um lugar para guardar
o bucket Raw e a chave da WeatherAPI já nas primeiras tasks. O ambiente foi escolhido em
2026-12-03 e registrado agora, na execução da T00.

## Decisão

Usar **Floci AWS** na porta `4566`, imagem pinada `floci/floci:2.6.0`, com persistência
em volume nomeado `floci-data` montado em `/app/data` (`FLOCI_STORAGE_MODE=persistent`,
`FLOCI_STORAGE_PERSISTENT_PATH=/app/data`, `FLOCI_HOSTNAME=floci`). Por enquanto o Compose
sobe **somente o Floci**: Postgres e Airflow entram na T04.

## Justificativa

O Floci expõe as mesmas APIs e portas da AWS (`boto3` com `endpoint_url`), é MIT, não pede
token nem conta e inicializa rápido. Fixar a versão evita que uma atualização mude o
comportamento do emulador entre máquinas. O volume persistente impede que bucket e secret
desapareçam após `docker compose down`, o que quebraria as tasks seguintes. Adiar Postgres
e Airflow mantém o setup enxuto enquanto ainda não há DAGs nem metadados para gerenciar.

## Benefícios

- Sem custo, sem credenciais reais e sem dependência de rede externa para emular AWS.
- Mesmo código do SDK serve local e em produção; a migração remove `endpoint_url`.
- Estado (S3 + Secrets Manager) sobrevive a restart/recriação do container.
- Escopo inicial pequeno: menos serviços para operar durante o aprendizado.

## Tradeoffs

- Floci é mais jovem que LocalStack; há desvios de emulação documentados.
- Versão pinada dá reprodutibilidade, mas exige atualização manual quando sair uma release.
- Postgres/Airflow ficam para a T04: quem reproduzir o README agora não tem metadados do
  Airflow ainda — aceitável porque a orquestração não existe nesta task.
- Modo persistente usa volume Docker; é preciso saber que `docker compose down -v` apaga tudo.

## Alternativas consideradas

| Alternativa | Por que não foi escolhida |
|---|---|
| MinIO puro | Cobre só S3; menos "shape" de AWS e não ensina Secrets Manager com a API da AWS. |
| Cloud real desde já | Custo, IAM e conta desde o primeiro dia — contrário ao objetivo local-first. |
| LocalStack | Mais maduro, mas licença mais restritiva; Floci é MIT e sem token. |
| Floci stateless (`latest`) | Mais simples, porém perde bucket/secret ao recriar o container e menos reproduzível. |
| Subir Airflow + Postgres já na T00 | Mais completo, porém pesado e antecipa decisões da T04. |

## Consequências

`docker-compose.yml` contém apenas o serviço `floci`. Todo cliente boto3 aponta para
`http://localhost:4566`, região `us-east-1`, com credenciais fictícias. Na T04, o Compose
ganha Postgres e Airflow; na migração para AWS, o Compose deixa de ser usado.

## Verificação

`docker compose up -d` sobe o container `climatact-floci`; `curl http://localhost:4566`
responde HTTP 200; criação e listagem do bucket `climatact-raw` via boto3 funcionam.
