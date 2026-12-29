# Northwind Data Pipeline

An end-to-end batch ELT data engineering pipeline that ingests, transforms,
validates, and orchestrates relational business data from the Northwind
API using Google BigQuery.

## Tech Stack

`Python` · `SQL` · `Google BigQuery` · `Apache Airflow` · `Docker` · `UV`

## Key Features

- **Data Ingestion** — Automated extraction of multiple relational datasets
  from the Northwind REST API into BigQuery.
- **Medallion Architecture** — Bronze, Silver, and Gold data layers.
- **Dimensional Modelling** — Star Schema with fact tables, dimension tables,
  and surrogate keys.
- **Data Quality** — Uniqueness, completeness, referential integrity,
  freshness, and reconciliation checks.
- **Incremental Loading** — Hash-based change detection for customer records.
- **SCD Type 2** — Historical tracking of simulated customer changes.
- **Pipeline Reliability** — Structured logging, pagination, retries,
  timeouts, and error handling.
- **Orchestration** — Automated scheduling, task dependencies, and execution
  monitoring using Apache Airflow.
- **Containerization** — Docker-based Airflow environment with isolated
  Python dependencies.

## Data Sources

Customers, Products, Orders, Order Details, Employees, Suppliers,
Categories, Shippers, Regions, and Territories.

## Data Layers

| Layer | BigQuery Dataset | Purpose |
|-------|------------------|---------|
| Bronze | `northwind_raw` | Raw source data |
| Silver | `northwind_staging` | Cleaned and standardized data |
| Gold | `northwind_analytics` | Business-ready analytical models |
| History | `northwind_history` | Customer change history |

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

## Project Structure

```text
northwind-de/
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
├── pyproject.toml
└── uv.lock
```

## Notes

This project uses BigQuery Sandbox and open-source tools for hands-on
data engineering practice.
