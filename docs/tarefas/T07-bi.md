# T07 — Consumo analítico / BI

- **Status:** ⬜ Não iniciado
- **Task anterior:** [T06](T06-dbt-e-qualidade.md)
- **Próxima:** [T08](T08-ia.md)

## Objetivo

Criar uma camada de consulta legível para humanos e publicar um dashboard validado, respondendo perguntas concretas sobre o clima.

## Contexto

Até aqui os dados existem, mas só você os entende. BI é o primeiro "consumidor" da pipeline — e um bom teste de que a modelagem da T05 faz sentido. O dashboard também serve para conferir se a IA da T08 está respondendo a mesma coisa que os humanos veem.

## Decisões envolvidas

### 1. Ferramenta de BI
- **Recomendação:** Metabase primeiro.
- **Por quê:** sobe com um container, conecta na engine e já publica gráficos.
- **Benefícios:** rápido, didático, ótimo para validar dados.
- **Tradeoffs:** menos poderoso que Superset; Superset é mais comum em empresas grandes, porém bem mais complexo de operar.
- **Alternativa considerada:** ficar só em SQL/CLI — mais barato, porém não exercita consumo analítico real.

### 2. Métricas oficiais
- **Recomendação:** definir no dbt (T06) e replicar no BI: temperatura média diária, precipitação acumulada, dias acima de 30 °C, umidade média.
- **Por quê:** evita que o dashboard e a IA calculem a mesma métrica de formas diferentes.

### 3. View de serviço
- **Recomendação:** criar `vw_resumo_diario` no Gold e apontar o dashboard para ela, não para a fato crua.
- **Benefícios:** consultas simples e uma única definição de métrica.
- **Tradeoffs:** mais uma camada para manter quando o contrato mudar.

## Entregáveis

- Metabase (ou Superset) no Docker Compose.
- `models/marts/vw_resumo_diario.sql` ( ou equivalente na engine escolhida).
- Dashboard com 2 gráficos.
- `docs/tarefas/T07-perguntas.md` com 3 perguntas e suas respostas em SQL.

## Exercícios

1. **Perguntas antes de gráficos.** Formule 3 perguntas de negócio, por exemplo: (a) qual cidade teve mais dias acima de 30 °C no último ano?, (b) qual mês teve mais precipitação em cada cidade?, (c) como a umidade média difere entre duas cidades? Responda cada uma só com SQL e salve o resultado.
2. **Suba o BI.** Adicione o serviço ao Compose, conecte à engine escolhida na T05 e crie um dashboard com 2 gráficos (ex.: série temporal de temperatura e barras de precipitação por mês).
3. **View de serviço.** Crie `vw_resumo_diario` com as métricas oficiais e troque os gráficos para usar a view. Confirme que os números continuam iguais aos do exercício 1.
4. **Valide divergências.** Compare um número do dashboard com a consulta SQL direta. Se divergirem, investigue fuso horário, arredondamento ou filtro de `source_system` — documente a causa.

**Bônus:** publique o dashboard com filtro de cidade e `source_system`, para deixar explícito que você não está misturando previsão arquivada com reanalysis sem dizer.

## Critérios de conclusão

- [ ] 3 perguntas respondidas em SQL.
- [ ] Dashboard publicado com 2 gráficos.
- [ ] View de serviço usada pelo BI.
- [ ] Divergências explicadas.

## Decisões a registrar ao concluir

- `docs/decisoes/<data>_ferramenta-bi.md`

Use o template em [`../decisoes/README.md`](../decisoes/README.md).
