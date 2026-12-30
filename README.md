# Northwind Data Pipeline

An end-to-end batch ELT data engineering pipeline with an AI-powered
SQL agent for natural language analytics on Google BigQuery.

## Tech Stack

`Python` · `SQL` · `Google BigQuery` · `Apache Airflow` · `Docker` · `Redis` · `UV` · `Ollama` · `LangGraph`

## Key Features

- **Data Ingestion** — Automated extraction of multiple relational datasets
  from the Northwind OData API into BigQuery.
- **Medallion Architecture** — Bronze, Silver, and Gold data layers.
- **Dimensional Modelling** — Star Schema with fact tables, dimension
  tables, and surrogate keys.
- **Data Quality** — Uniqueness, completeness, referential integrity,
  freshness, and reconciliation checks.
- **Change Data Capture (CDC)** — Hash-based change detection for
  customer records using simulated source changes.
- **SCD Type 2** — Historical tracking of customer changes.
- **Pipeline Reliability** — Structured logging, pagination, retries,
  timeouts, and error handling.
- **Orchestration** — Automated scheduling, task dependencies, and
  execution monitoring using Apache Airflow.
- **Containerization** — Docker-based Airflow environment with isolated
  Python dependencies and Redis as a Celery message broker.
- **AI-Powered Analytics** — Natural language to SQL generation using
  a locally hosted LLM.
- **Agentic Workflow** — SQL generation, validation, execution, result
  verification, and automatic retries using LangGraph.

## Data Sources

Customers, Products, Orders, Order Details, Employees, Suppliers,
Categories, Shippers, Regions, and Territories.

## Architecture

```mermaid
flowchart TD
    A[Northwind API] --> B[Python Ingestion]
    B --> C[Bronze - Raw Data]
    C --> D[Silver - Cleaned Data]
    D --> E[Silver Data Quality Checks]
    E --> F[Gold - Fact and Dimension Tables]
    F --> G[Gold Data Quality Checks]

    H[Apache Airflow] -. Orchestrates .-> B
    H -. Orchestrates .-> D

    D --> I[Customer Change Detection]
    I --> J[SCD Type 2 History]

    K[User Question] --> L[AI SQL Agent]
    L <--> M[Ollama - Local LLM]
    L --> N[SQL Validation and Execution]
    N --> F
    N --> O[Result Verification]
    O --> P[Business Answer]
```

## Data Layers

| Layer | BigQuery Dataset | Purpose |
|-------|------------------|---------|
| Bronze | `northwind_raw` | Raw source data |
| Silver | `northwind_staging` | Cleaned and standardized data |
| Gold | `northwind_analytics` | Business-ready analytical models |
| History | `northwind_history` | Customer change history |

## AI SQL Agent

The AI agent allows users to query business data using natural language
without requiring SQL knowledge.

### Agent Workflow

```mermaid
flowchart TD
    A[User Question] --> B[Generate SQL]
    B --> C[Validate SQL]
    C --> D[Execute in BigQuery]
    D --> E[Verify Results]
    E --> F[Return Answer]
    C -- Validation Failure --> B
    E -- Verification Failure --> B
```

### Example Questions

- How many customers do we have?
- What is our total revenue?
- Which are the top 5 products by revenue?
- Which countries generate the most sales?
- Who are our top-performing employees?

## Getting Started

### 1. Install Dependencies

```bash
uv sync
```

Configure environment variables using `.env.example`.

### 2. Authenticate with Google Cloud

```bash
gcloud auth application-default login
```

### 3. Run the Pipeline Manually

```bash
uv run python -m pipelines.main
uv run python -m pipelines.transform
```

### 4. Run Airflow with Docker

Configure the Docker and Airflow environment variables, then execute:

```bash
docker compose build airflow-worker
docker compose up airflow-init
docker compose up -d
```

Access the Airflow UI at [localhost:8080](http://localhost:8080).

### 5. Run the AI SQL Agent

Install and start Ollama locally, then download the model:

```bash
ollama pull qwen3:4b-instruct-2507-q4_K_M
```

Configure `OLLAMA_MODEL` in the `.env` file.

```bash
uv run python -m agents.graph_agent
```

To display the generated SQL:

```bash
uv run python -m agents.graph_agent --show-sql
```

## Project Structure

```text
northwind-de/
├── agents/          # AI SQL agent, metrics and LangGraph workflow
├── config/          # API and pipeline configuration
├── ingestion/       # Extraction and loading
├── pipelines/       # Pipeline execution
├── utils/           # Logging and HTTP utilities
├── sql/
│   ├── silver/      # Data cleaning and transformation
│   ├── gold/        # Dimensional modelling
│   ├── quality/     # Data quality checks
│   └── history/     # Change detection and SCD Type 2
├── dags/            # Airflow orchestration
├── Dockerfile
├── compose.yaml
├── compose.override.yaml
├── .env.example
├── pyproject.toml
└── uv.lock
```

## Limitations

- Independent AI result verification is limited to four registered
  business metrics.
- Other AI-generated analytical queries may be syntactically valid
  but semantically incorrect.
- Local LLM performance depends on available hardware.
- BigQuery Sandbox storage, query, and table expiration limits apply.

## Notes

This project was built for hands-on learning of modern data engineering
and agentic AI concepts using BigQuery Sandbox, open-source tools,
and local LLM inference.