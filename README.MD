# Investigação da Evasão Escolar na Rede Federal

Este repositório contém o código fonte, rotinas de tratamento de dados e modelo analítico desenvolvidos para o Trabalho de Conclusão de Curso de Bacharelado em Sistemas de Informação (CEFET/RJ).

O projeto propõe uma ferramenta interativa para a análise da evasão escolar no Brasil, integrando técnicas de Business Intelligence e testes estatísticos automatizados aplicados aos microdados da Plataforma Nilo Peçanha.

## Autores
* João Vitor Alves da Silva
* Matheus Neves de Souza

## Sobre o Projeto
A evasão escolar é um problema de gestão complexo. Atualmente, os ambientes virtuais oficiais focam exclusivamente em estatística descritiva. O diferencial desta proposta é a superação de relatórios puramente descritivos por meio de uma plataforma analítica que proporciona diagnósticos baseados em testes de hipóteses. 

Como estudo de caso prático, o modelo investiga a existência de associação estatisticamente significativa entre o gênero do estudante e a probabilidade de interrupção do curso. Para isso, o sistema aplica o teste Qui quadrado de independência.

## Tecnologias e Ferramentas
* Python (Framework Reflex para a construção da interface web e a parte de ETL)
* Cálculos Estatísticos Automatizados

## Fonte de Dados
Os dados processados na aplicação compreendem o período letivo de 2017 a 2024, oriundos dos Microdados de Eficiência Acadêmica da plataforma [Plataforma Nilo Peçanha](https://app.powerbi.com/view?r=eyJrIjoiZDhkNGNiYzgtMjQ0My00OGVlLWJjNzYtZWQwYjI2OThhYWM1IiwidCI6IjllNjgyMzU5LWQxMjgtNGVkYi1iYjU4LTgyYjJhMTUzNDBmZiJ9).

## Estrutura do Repositório
* /etl: Scripts e rotinas de transformação estruturadas.
* /database: Conexão com o banco de dados Postgres
* /tests: Testes unitários dos testes estatísticos

## Como Executar
1. Clone este repositório para a sua máquina local.
2. Instale as dependências listadas no arquivo de requisitos da aplicação web.
3. Inicie o servidor local do framework Reflex executando o script principal.
## Trabalhos futuros
- Adição de mais filtros ao sistema
- Colocar botão das tabelas de contingência para cada análise para objetivos acadêmicos
- Adição de mais telas com mais categorias de análises, mais gráficos usuais
