# Contexto do projeto — ClimaTact

## 1. Visão geral

O **ClimaTact** é um projeto pessoal de aprendizado prático em Engenharia de Dados.

O objetivo é construir uma plataforma de dados meteorológicos que consuma informações históricas de uma API, armazene os dados em um Data Lake, aplique processos de validação e transformação e disponibilize informações estruturadas em um Data Warehouse para consultas analíticas.

O projeto não tem como objetivo construir um produto comercial ou uma plataforma de grande escala. Quero desenvolver uma pipeline relativamente pequena, mas com arquitetura e práticas próximas das utilizadas profissionalmente.

O foco principal é aprender ferramentas, conceitos e responsabilidades envolvidos em um fluxo real de Engenharia de Dados.

Repositório: https://github.com/BrendhaCasaro/climatact

## 2. Objetivos de aprendizado

Quero adquirir experiência prática principalmente com:

- Ingestão de dados através de APIs.
- Python aplicado à Engenharia de Dados.
- Data Lakes e armazenamento de objetos.
- Arquitetura Medallion (Bronze, Silver e Gold).
- Validação e qualidade de dados.
- Formatos de armazenamento como JSON e Parquet.
- Modelagem de dados.
- Data Warehouses.
- SQL e transformações com dbt.
- Orquestração de pipelines com Apache Airflow.
- Docker e Docker Compose.
- Conceitos de cloud e serviços AWS, especialmente S3.

O objetivo não é apenas fazer as ferramentas funcionarem. Quero compreender por que cada ferramenta existe, qual problema resolve e quais são suas responsabilidades dentro da arquitetura.

## 3. Escopo funcional

A plataforma trabalhará com dados meteorológicos históricos em granularidade horária.

O escopo inicial está limitado a:
- Uma API meteorológica.
- Uma cidade.
- Um intervalo histórico definido.
- Um conjunto limitado de variáveis meteorológicas, como temperatura, umidade, precipitação, vento e pressão, conforme disponibilidade da fonte.

A API, a cidade, o intervalo e as variáveis definitivas ainda precisam ser selecionados.

Não faz parte do escopo atual desenvolver modelos de Machine Learning, IA ou realizar previsões meteorológicas. Embora os dados possam futuramente servir como base para esses projetos, isso não deve influenciar desnecessariamente a arquitetura atual.

## 4. Arquitetura planejada

A arquitetura desejada segue o conceito de Medallion Architecture.

### Ingestão

Python será responsável por consumir a API meteorológica.

A implementação deverá tratar comunicação HTTP, autenticação, falhas, timeouts, limites de requisição e eventuais mecanismos de paginação.

### Bronze — Dados brutos

As respostas originais da API serão armazenadas em formato JSON.

O armazenamento será feito em object storage utilizando Floci para simular localmente o Amazon S3.

Os dados brutos devem ser preservados sem transformações, permitindo auditoria e reprocessamento.

Também devem existir metadados que permitam rastrear a origem e o contexto de cada execução.

### Silver — Dados estruturados e validados

Python e Pydantic serão utilizados para validação dos registros.

Essa camada deverá contemplar:
- Validação estrutural e de tipos.
- Normalização dos campos.
- Padronização de datas, horários e unidades.
- Tratamento de duplicidades.
- Tratamento de valores ausentes.
- Conversão dos dados para Parquet.

Dados inválidos não deverão ser descartados silenciosamente. Deverão ser armazenados em uma área de quarantine, acompanhados dos respectivos motivos de rejeição.

Também será produzido um relatório de qualidade dos dados.

### Data Warehouse — ClickHouse

O ClickHouse será utilizado como Data Warehouse.

Os registros aprovados e armazenados na Silver serão carregados para tabelas de entrada no ClickHouse.

A modelagem deverá considerar tipos de dados, organização temporal, consultas analíticas e comportamento de reexecução.

### Gold — Modelos analíticos

O dbt será utilizado para executar transformações SQL dentro do ClickHouse.

A ideia é construir modelos que disponibilizem dados preparados para consultas analíticas.

Como primeiro modelo analítico, teremos agregações diárias, incluindo métricas como temperatura mínima, máxima e média, precipitação acumulada e umidade média, conforme disponibilidade dos dados.

Os modelos também deverão possuir testes e documentação.

### Orquestração — Apache Airflow

O Apache Airflow será responsável por coordenar as etapas da pipeline.

Ele deverá representar as dependências entre ingestão, persistência, validação, carregamento e transformações.

A execução será manual, sem necessidade de agendamento recorrente.

O objetivo é aprender orquestração mesmo que o projeto seja executado apenas uma vez.

## 5. Infraestrutura e tecnologias

Stack inicialmente definida:

| Responsabilidade | Tecnologia |
|---|---|
| Ingestão | Python + HTTPX |
| Validação | Pydantic |
| Data Lake | Floci / S3 simulado |
| Formatos de dados | JSON e Parquet |
| Data Warehouse | ClickHouse |
| Transformações | dbt |
| Orquestração | Apache Airflow |
| Infraestrutura local | Docker Compose |

### Aprendizado de cloud

Também quero aprender conceitos de cloud, principalmente o ecossistema AWS.

A intenção é utilizar o Floci para simular serviços AWS localmente, começando pelo S3.

Quero aprender conceitos como:
- Object storage.
- Buckets e objetos.
- Organização de arquivos.
- Integração com boto3.
- AWS CLI.
- Configuração e autenticação de serviços.

O aprendizado de cloud é complementar. Não quero transformar o projeto em um exercício de infraestrutura complexa nem adicionar diversos serviços AWS sem necessidade.

## 6. Decisões arquiteturais importantes

Algumas premissas devem ser preservadas durante o desenvolvimento:

**Reprodutibilidade:** embora o pipeline seja executado uma única vez no contexto do projeto, sua execução precisa ser reproduzível.

**Idempotência:** reexecutar uma etapa não deverá gerar duplicidades descontroladas ou sobrescrever dados brutos inadvertidamente.

**Rastreabilidade:** deve ser possível identificar a origem dos dados e acompanhar seu percurso pelas camadas.

**Separação de responsabilidades:** ingestão, armazenamento, validação, transformação e orquestração devem ter responsabilidades bem definidas.

**Qualidade de dados:** registros inválidos precisam ser identificados e preservados para investigação.

**Simplicidade:** não adicionar ferramentas ou abstrações sem justificativa técnica ou valor de aprendizado.

Não há necessidade inicial de ferramentas como Kafka, Spark, Flink ou soluções distribuídas de processamento.

## 7. Organização do trabalho

O projeto está organizado em 18 issues no GitHub.

Elas representam demandas de trabalho, cada uma contendo contexto, objetivo, escopo, entregáveis, critérios de aceite e dependências.

As etapas são:

1. Definição e preparação.
2. Ingestão e Bronze.
3. Qualidade e Silver.
4. Data Warehouse.
5. dbt e Gold.
6. Orquestração com Airflow.
7. Finalização e documentação.

As tarefas estão disponíveis em:

https://github.com/BrendhaCasaro/climatact/issues

O desenvolvimento deve respeitar as dependências entre as tarefas. Não devemos avançar simplesmente para instalar ou configurar todas as ferramentas antes de entender os requisitos e construir as etapas anteriores.

A primeira tarefa é selecionar e avaliar a API meteorológica.

## 8. Como a IA deve trabalhar comigo

Esta parte é especialmente importante.

Quero utilizar a IA como um colega de equipe mais experiente, com quem posso discutir decisões de arquitetura, implementação e problemas técnicos.

Meu conhecimento atual em Engenharia de Dados é limitado. Conheço alguns conceitos e ferramentas, mas ainda não tenho experiência suficiente para tomar todas as decisões arquiteturais sozinho.

Portanto, espero que a IA:

- Seja direta e sucinta. Evite respostas longas, repetitivas e cheias de informações desnecessárias.
- Não concorde comigo automaticamente. Questione decisões ruins, identifique problemas e apresente alternativas.
- Explique conceitos técnicos quando forem relevantes para a discussão, sem presumir que já conheço todas as ferramentas.
- Não entregue a implementação completa quando eu estiver tentando aprender a construir alguma coisa.
- Não antecipe soluções ou forneça comandos sem que sejam necessários.
- Ajude a investigar erros, entender documentação e comparar abordagens.
- Discuta trade-offs e consequências das escolhas técnicas.
- Considere sempre o escopo pequeno do projeto e evite complexidade desnecessária.

Quero aprender fazendo.

A IA pode ajudar bastante na pesquisa, revisão de código, diagnóstico de erros e compreensão de documentação, mas não quero terceirizar todo o raciocínio e a implementação.

Quando estiver trabalhando em uma issue, considere seu conteúdo como a demanda oficial. Ajude-me a entender e executar a tarefa, mas não transforme isso em um tutorial que resolva tudo antecipadamente.

Também quero que decisões arquiteturais relevantes sejam discutidas antes de serem incorporadas ao projeto.

## 9. Critério de sucesso

Ao final, quero ter construído e compreendido uma pipeline de Engenharia de Dados que percorra todo o caminho:

**API → Python → Data Lake (Bronze) → Validação e processamento (Silver) → ClickHouse → dbt (Gold)**

Com o Airflow coordenando a execução e o ambiente local reproduzindo parte da infraestrutura de cloud.

Mais importante do que a quantidade de dados ou funcionalidades é conseguir explicar cada componente, justificar as decisões tomadas e demonstrar que o pipeline funciona de ponta a ponta.

O ClimaTact é, acima de tudo, um projeto de aprendizado técnico prático, com padrões profissionais e escopo controlado.
