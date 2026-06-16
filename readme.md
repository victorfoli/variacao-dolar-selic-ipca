# 📊 ETL de Indicadores Econômicos — Banco Central do Brasil

Pipeline de dados *end-to-end* que extrai séries temporais econômicas da API do **SGS (Sistema Gerenciador de Séries Temporais)** do Banco Central, trata e consolida os dados, e os disponibiliza em formato analítico com visualização da evolução temporal.

![Python](https://img.shields.io/badge/Python-3.12-blue)
![Pandas](https://img.shields.io/badge/Pandas-2.x-150458)
![PostgreSQL](https://img.shields.io/badge/PostgreSQL-16-336791)
![Parquet](https://img.shields.io/badge/Apache%20Parquet-✓-50ABF1)
![License](https://img.shields.io/badge/License-MIT-green)

---

## 🎯 Objetivo

Demonstrar o ciclo completo de Engenharia de Dados — **Extract → Transform → Load** — em um caso real e relevante: a consolidação de indicadores macroeconômicos brasileiros (câmbio, juros e inflação) em uma única base analítica, a partir de uma fonte pública e oficial.

O projeto responde à pergunta: *como evoluíram o dólar, a taxa Selic e o IPCA ao longo do tempo, em uma visão unificada e pronta para análise?*

O foco está em **boas práticas de pipeline** — código modular, separação de responsabilidades, persistência da camada bruta e reprodutibilidade — e não na complexidade tecnológica, refletindo a base sobre a qual pipelines maiores são construídos.

---

## 🏗️ Arquitetura

```
   API SGS / BCB                Camadas de Dados                Consumo
  ┌──────────────┐        ┌───────────────────────────┐     ┌──────────────┐
  │  Séries 1,   │        │  raw/   → JSON bruto       │     │              │
  │  432, 433    │ ─────► │  staging/ → DataFrame mensal│ ──► │  PostgreSQL +│
  │  (REST/JSON) │        │  consolidado por mês         │     │  Parquet +   │
  └──────────────┘        └───────────────────────────┘     │  gráfico .png│
       EXTRACT                    TRANSFORM                       LOAD
```

1. **Extract** — Requisições à API REST do SGS para cada série; o JSON bruto é persistido em disco antes de qualquer transformação (rastreabilidade e reprocessamento sem nova chamada à API).
2. **Transform** — Limpeza com Pandas: conversão de datas (`dd/MM/aaaa` → `datetime`), casting de tipos, agregação mensal (média) das séries diárias e *join* das séries em uma tabela única indexada por mês.
3. **Load** — Persistência da tabela consolidada em **PostgreSQL** (via `psycopg2`, com upsert idempotente) e **Parquet** (formato colunar, leitura otimizada), além de um gráfico da evolução temporal exportado como imagem.

---

## 🔌 Fonte de Dados

**API SGS — Banco Central do Brasil** · REST · JSON · sem autenticação

```
https://api.bcb.gov.br/dados/serie/bcdata.sgs.{codigo}/dados?formato=json&dataInicial={dd/MM/aaaa}
```

| Série | Código | Indicador                  | Frequência |
|-------|--------|----------------------------|------------|
| 1     | `1`    | Dólar (compra)             | Diária     |
| 432   | `432`  | Taxa Selic (meta)          | Diária     |
| 433   | `433`  | IPCA (variação mensal)     | Mensal     |

> O retorno é um *array* de objetos `{ "data": "01/01/2024", "valor": "5.0123" }`, ideal para ilustrar a ingestão e o parsing de dados semiestruturados.
>
> Como dólar e Selic são diários e o IPCA é mensal, o pipeline agrega as séries diárias por **média mensal** antes de consolidá-las — garantindo uma tabela final sem lacunas.

---

## 🛠️ Stack

- **Python 3.12**
- **requests** — consumo da API REST
- **pandas** — transformação e consolidação
- **PostgreSQL 16** + **psycopg2** — camada de consulta relacional (via Docker)
- **python-dotenv** — gestão de credenciais via `.env`
- **PyArrow** — escrita em Parquet
- **matplotlib** — visualização da série temporal

---

## 📁 Estrutura do Projeto

```
project01-engdados/
├── data/
│   ├── raw/                 # JSON bruto extraído da API (imutável)
│   ├── staging/             # séries limpas e agregadas mensalmente (.parquet)
│   └── output/              # base consolidada (.parquet) e gráfico
├── src/
│   ├── config.py             # séries, caminhos, conexão com o banco, logging
│   ├── extract.py            # consumo da API e persistência da camada raw
│   ├── transform.py          # limpeza, casting, agregação mensal e join
│   ├── load.py               # escrita em PostgreSQL e Parquet
│   └── visualize.py          # geração do gráfico de evolução
├── main.py                   # orquestração do pipeline (E → T → L)
├── docker-compose.yml        # PostgreSQL 16 para a camada de Load
├── .env.example               # template de credenciais do banco
├── requirements.txt
└── README.md
```

---

## ▶️ Como Executar

```bash
# 1. Clonar o repositório
git clone https://github.com/victorfoli/bcb-indicadores-etl.git
cd bcb-indicadores-etl

# 2. Configurar credenciais do banco
cp .env.example .env

# 3. Subir o PostgreSQL (requer Docker Desktop em execução)
docker compose up -d

# 4. Criar o ambiente virtual e instalar dependências
python -m venv .venv
source .venv/bin/activate        # Windows: .venv\Scripts\activate
pip install -r requirements.txt

# 5. Rodar o pipeline completo
python main.py
```

Ao final, a tabela `indicadores` estará disponível no PostgreSQL e os demais artefatos em `data/output/`.

---

## 📈 Resultado

O pipeline entrega:
- Uma **tabela analítica** unificada (`indicadores`, no PostgreSQL, e `indicadores.parquet`) com câmbio, juros e inflação indexados por mês.
- Um **gráfico** da evolução temporal dos indicadores, pronto para apresentação.

---

## 🚀 Evolução Planejada

Este projeto foi desenhado como base de um pipeline incremental. Próximos passos naturais:

- **Orquestração** — agendar a execução com **Apache Airflow** (DAG diária).
- **Modelagem** — estruturar em arquitetura *medallion* (bronze/silver/gold) com **dbt**, adicionando testes, documentação e *lineage*.
- **Dimensões** — enriquecer com dados de localidade do IBGE para modelagem dimensional.

---

## 📝 Licença

Distribuído sob a licença MIT.

---

> Desenvolvido por **Victor** · [Portfólio](https://victorfoli.github.io) · Engenharia de Dados
