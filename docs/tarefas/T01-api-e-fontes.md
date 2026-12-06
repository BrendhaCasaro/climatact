# T01 — API, fontes e contrato de dados

- **Status:** ⬜ Não iniciado
- **Task anterior:** [T00](T00-setup.md)
- **Próxima:** [T02](T02-ingestao-raw.md)

## Objetivo

Entender os endpoints da WeatherAPI, mapear o payload e definir o **papel de cada fonte**: WeatherAPI para o "agora" e Open-Meteo para o backfill histórico. Sair com um contrato de dados escrito e com a cota calculada.

## Contexto

A WeatherAPI Free tem 100.000 chamadas/mês, 10 req/s, previsão de 3 dias e **apenas 1 dia de histórico** — insuficiente para análise histórica. Em vez de esperar acumular dados, vamos usar o Open-Meteo (ERA5 desde 1940, gratuito para uso não-comercial, sem chave) para o backfill. As duas fontes entram na mesma camada Raw, com `source_system` diferente, e são unificadas na Silver.

> Atenção semântica: o histórico da WeatherAPI é previsão arquivada; o Open-Meteo é reanalysis. São estimativas de modelos diferentes — nunca compare como se fossem medições idênticas sem declarar a fonte.

## Decisões envolvidas

### 1. Endpoints e granularidade
- **Recomendação:** WeatherAPI `/v1/current.json` + `/v1/forecast.json` (achatando `hour`); Open-Meteo `/v1/archive` com `hourly` e `daily`.
- **Por quê:** `current` tem `last_updated` (epoch) que serve de watermark; `forecast` entrega séries horárias; `archive` entrega o passado longo.
- **Benefícios:** séries temporais consistentes e uma chave natural `(cidade, event_ts, source_system)`.
- **Tradeoffs:** mais volumes e mais lógica de achatamento; previsão muda a cada 4–6 h, então re-buscar o mesmo dia pode gerar versões diferentes — daí `extracted_at` e dedup na Silver.

### 2. Plano da WeatherAPI
- **Recomendação:** manter o **Free** e tratar a cota como restrição de design.
- **Benefícios:** sem custo; 100k chamadas/mês é generoso para poucas cidades.
- **Tradeoffs:** 1 dia de histórico; se exceder a cota, a API para até o dia 1º do mês seguinte (UTC).

### 3. Cidades e frequência
- **A decidir:** quantas cidades e de quanto em quanto tempo (ex.: 5 cidades a cada 15 min ≈ 14.400 chamadas/mês).
- **Recomendação:** começar com 3–5 cidades e 15 min, deixando margem na cota. Atenção: o dado "current" só muda a cada 10–15 min, então consultar mais rápido que isso não agrega informação.
- **Tradeoffs:** mais cidades = mais cobertura analítica, mas mais chamadas e mais dados para gerenciar.

### 4. Modelo climático do Open-Meteo
- **A decidir na T02B:** ERA5 (0,25°, 1940+), ERA5-Land (0,1°, 1950+) ou IFS (9 km, 2017+).
- **Recomendação:** ERA5 para consistência de décadas; IFS para maior detalhe em anos recentes.
- **Tradeoffs:** resolução vs. período contínuo; ERA5 tem ~5 dias de atraso.

### 5. Atribuição e licença
- **Obrigatório:** registrar no README que os dados do Open-Meteo são CC BY 4.0 e citar Open-Meteo/ERA5.
- **Por quê:** é condição de uso para o plano gratuito.

## Entregáveis

- `docs/tarefas/T01-contrato.md` (ou apêndice nesta task) com tabela de campos, tipos, unidades e fonte.
- `data/raw/exemplo_current.json` e `data/raw/exemplo_forecast.json` salvos do mundo real.
- `src/climatact/schemas.py` com modelos Pydantic do payload.
- Cálculo da cota em `docs/tarefas/T01-cota.md`.

## Exercícios

1. **Chamada manual.** Com a chave vinda do Secrets Manager (T00), faça `curl` para `/v1/current.json?key=...&q=Sao Paulo`. Salve a resposta crua em `data/raw/` e liste todos os campos de `location` e `current`, destacando `last_updated` e os campos de vento/temperatura.
2. **Achatar a previsão.** Chame `/v1/forecast.json` com `days=3` e escreva uma função que transforma `forecast.forecastday[].hour` em uma lista de registros (`cidade`, `event_ts`, `temp_c`, `precip_mm`, `wind_kph`). Imprima quantas linhas e quantas chamadas você fez.
3. **Contrato executável.** Modele a resposta com Pydantic e escreva um teste que rejeita um payload sem `current` ou com `last_updated` ausente.
4. **Cota e limites.** Calcule o consumo mensal para a sua lista de cidades e frequência; compare com 100.000. Documente o comportamento em 429 e o significado dos headers `X-RateLimit-*`.
5. **Comparar fontes.** Documente 3 diferenças entre WeatherAPI e Open-Meteo (unidade de vento, natureza do dado, atraso) que a Silver vai precisar normalizar.

**Bônus:** leia a documentação do `/v1/archive` e confirme na prática que várias coordenadas cabem numa única chamada; meça o tamanho do payload.

## Critérios de conclusão

- [ ] Contrato de dados escrito com tipos e unidades.
- [ ] Testes Pydantic passando.
- [ ] Cota calculada com folga.
- [ ] Diferenças entre fontes documentadas.

## Decisões a registrar ao concluir

- `docs/decisoes/<data>_fontes-e-granularidade.md`
- `docs/decisoes/<data>_cidades-e-frequencia.md`

Use o template em [`../decisoes/README.md`](../decisoes/README.md).
