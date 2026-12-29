FROM apache/airflow:3.4.1-python3.14

COPY --from=ghcr.io/astral-sh/uv:0.14.0 \
    /uv /uvx /usr/local/bin/

USER airflow

COPY --chown=airflow:root \
    pyproject.toml uv.lock /opt/northwind-build/

RUN UV_PROJECT_ENVIRONMENT=/home/airflow/northwind-venv \
    UV_LINK_MODE=copy \
    uv sync \
    --project /opt/northwind-build \
    --locked \
    --no-dev \
    --no-install-project \
    --python 3.14