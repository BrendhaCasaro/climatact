# T09 — Testes, CI/CD e containerização

- **Status:** ⬜ Não iniciado
- **Task anterior:** [T08](T08-ia.md)
- **Próxima:** [T10](T10-monitoramento.md)

## Objetivo

Automatizar qualidade e reproducibilidade: pipeline de CI no GitHub Actions, lint, testes, `dbt build` e uma imagem Docker para a ingestão.

## Contexto

Até agora você roda tudo na sua máquina. CI/CD e containers transformam o projeto em algo que outra pessoa (ou você daqui a seis meses) consegue reproduzir — e é o que separa "script que funciona" de "projeto de engenharia".

## Decisões envolvidas

### 1. GitHub Actions
- **Recomendação:** workflow que roda `ruff check`, `pytest`, `dbt build` (com Floci em serviço de CI) a cada push/PR.
- **Por quê:** é o que o mercado usa e Detecta regressão antes de merge.
- **Benefícios:** histórico de execuções, badge no README, revisão mais segura.
- **Tradeoffs:** minutos de CI e um pouco de YAML para manter.

### 2. Container da ingestão
- **Recomendação:** `Dockerfile` enxuto, com `.env`/segredos injetados em runtime — nunca no build.
- **Benefícios:** mesma imagem em dev e CI; fácil de migrar para ECS/Lambda depois.
- **Tradeoffs:** build e tag para versionar; segredos precisam de estratégia (cofre em runtime).

### 3. Comparação com `dlt` (bônus)
- **Por quê:** você escreveu o cliente na mão na T02; reimplementar com `dlt` mostra o que você ganha e o que perde em controle.

## Entregáveis

- `.github/workflows/ci.yml`.
- `Dockerfile` da ingestão e documentação de `docker run`.
- Cobertura de testes dos módulos principais.
- README com badge de CI.

## Exercícios

1. **Testes sem API real.** Complete os testes unitários do cliente (T02), das normalizações (T03) e do executor SQL (T08) usando fixtures sintéticas e mocks. Confirme que `pytest` roda **sem** chave da WeatherAPI e sem rede.
2. **CI de verdade.** Escreva o workflow com `ruff check`, `pytest` e `dbt build`, subindo o Floci como service container. Abra um PR com erro de lint e confirme que o CI falha; corrija e veja passar.
3. **Containerize.** Escreva o `Dockerfile` e rode `docker run` com o endpoint do Floci e o secret id por variáveis de ambiente. Prove que a ingestão funciona fora da sua máquina de desenvolvimento.
4. **Comparação de cliente.** Reimplemente a ingestão da T02 com `dlt` num branch separado e compare: linhas de código, tempo de implementação, controle sobre retry/quota e facilidade de teste. Escreva um parágrafo de conclusão.

**Bônus:** adicione um job de `dbt docs generate` no CI e publique o site como artifact.

## Critérios de conclusão

- [ ] CI passa em um push limpo e falha em código quebrado.
- [ ] `pytest` sem rede e sem segredo.
- [ ] `docker run` funciona.
- [ ] Comparação `dlt` documentada.

## Decisões a registrar ao concluir

- `docs/decisoes/<data>_ci-e-containerizacao.md`

Use o template em [`../decisoes/README.md`](../decisoes/README.md).
