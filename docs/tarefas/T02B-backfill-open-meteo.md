# T02B — Backfill histórico com Open-Meteo

- **Status:** ⬜ Não iniciado
- **Task anterior:** [T02](T02-ingestao-raw.md)
- **Próxima:** [T03](T03-silver.md)

## Objetivo

Buscar **vários anos de histórico horário em uma única etapa** com a API do Open-Meteo e gravar no mesmo bucket Raw, com `source_system=open_meteo`, para que a Silver possa unificar WeatherAPI e Open-Meteo num schema canônico.

## Contexto

O plano Free da WeatherAPI só oferece 1 dia de histórico, o que seria péssimo para análise e para a IA. O Open-Meteo resolve isso: gratuito para uso não-comercial, sem chave, ERA5 desde 1940, com suporte a várias coordenadas na mesma chamada. É reanalysis (modelo + observações), não medição direta — isso precisa ficar explícito no dicionário de dados.

## Decisões envolvidas

### 1. Modelo climático
- **Recomendação:** ERA5 para consistência de longo prazo; ERA5-Land se você quiser 0,1° e foco em terra; IFS para 9 km a partir de 2017.
- **Benefícios:** ERA5 cobre 1940→hoje de forma contínua; IFS tem mais detalhe, mas só anos recentes.
- **Tradeoffs:** resolução espacial vs. continuidade temporal; ERA5 tem ~5 dias de atraso.
- **Armadilha:** misturar "best match" (que combina modelos) com ERA5 puro muda a série ao longo do tempo. Escolha um e documente.

### 2. Período e granularidade
- **Recomendação:** 2–5 anos de dados horários para as mesmas cidades da T01, mais agregados diários derivados.
- **Benefícios:** volume suficiente para médias móveis, sazonalidade e perguntas interessantes à IA.
- **Tradeoffs:** mais linhas no warehouse; comece com 2 anos e 3 cidades se a máquina for modesta.

### 3. Atribuição
- **Obrigatório:** citar Open-Meteo e ERA5 no README (CC BY 4.0).

## Entregáveis

- `src/climatact/clients/openmeteo.py`.
- `pipelines/backfill_openmeteo.py`.
- Parquet em `s3://climatact-raw/open_meteo/dt=YYYY-MM-DD/cidade=<slug>.parquet`.
- `docs/tarefas/T02B-licenca.md` com a citação.

## Exercícios

1. **Uma chamada, várias cidades.** Monte uma requisição `/v1/archive` com as coordenadas das suas cidades separadas por vírgula, `start_date`/`end_date`, `hourly=temperature_2m,relative_humidity_2m,precipitation,wind_speed_10m,weather_code` e `timezone=UTC`. Meça o tamanho do payload e o tempo da chamada — compare com fazer uma chamada por cidade.
2. **Achatar e normalizar.** Transforme os arrays `hourly` em linhas com `cidade`, `location_id`, `event_ts` (UTC), `temp_c`, `umidade_pct`, `precip_mm`, `vento_kmh`, `weather_code`, `source_system=open_meteo`, `model=era5`, `extracted_at`. Escreva o Parquet no S3 do Floci.
3. **Unificar com a WeatherAPI.** Escreva uma função que lê os dois Parquets e produz um único DataFrame com colunas comuns. Crie um teste que **detecta** uma divergência proposital: vento em m/s vindos do Open-Meteo contra km/h da WeatherAPI (use `wind_speed_unit=kmh` ou converta explicitamente). O teste deve falhar até a conversão ser implementada.
4. **Auditoria de schema.** Gere um relatório simples com mínimo/máximo de temperatura, nulos por coluna e contagem de linhas por ano. Compare com o que você esperava e explique qualquer anomalia.

**Bônus:** registre a citação completa (Open-Meteo + Hersbach et al. 2023 para ERA5) no README e no arquivo de decisão.

## Critérios de conclusão

- [ ] Backfill de pelo menos 2 anos carregado no Raw.
- [ ] `source_system` e `model` presentes em toda linha.
- [ ] Teste de divergência de unidade/fuso passando.
- [ ] Licença e citação registradas.

## Decisões a registrar ao concluir

- `docs/decisoes/<data>_backfill-open-meteo.md`

Use o template em [`../decisoes/README.md`](../decisoes/README.md).
