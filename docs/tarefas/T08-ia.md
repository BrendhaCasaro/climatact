# T08 — IA respondendo perguntas sobre os dados

- **Status:** ⬜ Não iniciado
- **Task anterior:** [T07](T07-bi.md)
- **Próxima:** [T09](T09-ci-cd.md)

## Objetivo

Permitir que uma IA responda perguntas em linguagem natural **usando os dados da pipeline**, com um executor de SQL somente-leitura, validação e avaliação — não com respostas inventadas.

## Contexto

Esta é a task que fecha o objetivo do projeto. A IA deve consultar o mesmo Gold que o dashboard usa, com o dicionário de dados do dbt e a coluna `source_system` como contexto. O grande risco aqui é alucinação: o LLM pode gerar SQL plausível e errado, por isso a camada de validação é obrigatória.

## Decisões envolvidas (a tomar aqui, como você pediu)

### 1. Arquitetura: text-to-SQL vs. RAG vs. híbrido
- **Recomendação:** começar com **text-to-SQL validado**; adicionar RAG depois se as perguntas exigirem regras de negócio fora do schema.
- **Benefícios do text-to-SQL:** direto, auditável (você vê o SQL), fácil de testar.
- **Tradeoffs:** frágil quando o schema é grande ou ambíguo; o LLM precisa de bom contexto.
- **RAG com `pgvector`:** útil para dicionário de dados, regras de negócio e histórico de perguntas; porém adiciona banco vetorial, embeddings e mais custo.
- **Híbrido:** melhor qualidade, mais trabalho.
- **Comparação opcional:** o próprio WeatherAPI oferece MCP server — útil para comparar "IA consultando a API" contra "IA consultando nosso warehouse".

### 2. Framework e modelo
- **A decidir:** OpenAI SDK direto (simples, menos magia) vs. LangChain/LlamaIndex (mais abstrações, mais rápido para prototipar).
- **Recomendação:** SDK direto primeiro, para enxergar o prompt e o SQL gerado; framework depois, se fizer sentido.
- **Tradeoffs:** SDK direto exige escrever mais código; frameworks escondem detalhes importantes para aprender.

### 3. Executor seguro
- **Obrigatório:** apenas `SELECT`, allowlist de tabelas/views, `LIMIT` injetado, sem acesso a tabelas do sistema, timeout e usuário somente-leitura.
- **Por quê:** é a linha de defesa contra SQL gerado pelo modelo.
- **Tradeoffs:** limita o que a IA pode responder (e isso é bom), exige manter a allowlist quando o dbt cria modelos novos.

### 4. Custo e privacidade
- **A decidir:** qual modelo usar, limite de tokens por pergunta, se os dados saem da máquina.
- **Recomendação:** começar com um dataset de 5–10 perguntas e medir custo e acerto antes de escalar.

## Entregáveis

- `src/climatact/ai/sql_executor.py` com `run_sql` seguro.
- `src/climatact/ai/agent.py` com prompt + schema + few-shot examples.
- `tests/ai/perguntas_avaliacao.json` com perguntas e respostas esperadas.
- `docs/decisoes/<data>_arquitetura-ia.md`.

## Exercícios

1. **Executor seguro.** Implemente `run_sql` que aceita apenas `SELECT` (use parser ou validação de AST, não só `startswith`), permite somente tabelas da allowlist e adiciona `LIMIT` se ausente. Escreva testes que rejeitam `DROP TABLE`, `DELETE`, `SELECT * FROM information_schema` e uma tabela fora da allowlist.
2. **Prompt com contexto.** Monte o prompt com: schema do Gold, descrições do `schema.yml` do dbt, unidades, aviso sobre `source_system` e 3 exemplos few-shot. Rode 5 perguntas e registre o SQL gerado e a resposta.
3. **Avaliação e fallback.** Crie um dataset com 5 perguntas e respostas esperadas. Meça a taxa de acerto. Implemente fallback: diante de SQL inválido ou erro de execução, a IA explica o que aconteceu e pede esclarecimento — nunca inventa um número.
4. **Compare com o dashboard.** Faça a IA responder as 3 perguntas da T07 e compare com as respostas em SQL. Documente divergências e corrija o prompt (ou o modelo) até bater.

**Bônus:** implemente um RAG mínimo com `pgvector` indexando o dicionário de dados e compare acerto/custo com o text-to-SQL puro; registre os prós/contras no arquivo de decisão.

## Critérios de conclusão

- [ ] Executor rejeita SQL perigoso em teste automatizado.
- [ ] Prompt usa schema real do dbt e aviso de fonte.
- [ ] Dataset de avaliação com taxa de acerto medida.
- [ ] Respostas batem com as do dashboard da T07.

## Decisões a registrar ao concluir

- `docs/decisoes/<data>_arquitetura-ia.md`

Use o template em [`../decisoes/README.md`](../decisoes/README.md).
