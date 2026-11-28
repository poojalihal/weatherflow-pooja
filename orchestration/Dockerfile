FROM apache/airflow:3.4.0

USER root

RUN mkdir -p /app/data/raw \
    /app/data/processed \
    /app/data/quarantine \
    /app/logs \
    /app/docs/dq_reports && \
    chown -R airflow:0 /app && \
    chmod -R g+rwX /app

USER airflow

WORKDIR /app

ENV WEATHERFLOW_CONFIG=/app/config.yaml \
    PYTHONUNBUFFERED=1

COPY --chown=airflow:0 requirements.txt ./

RUN pip install --no-cache-dir \
    "apache-airflow==3.4.0" \
    -r requirements.txt

COPY --chown=airflow:0 pyproject.toml config.yaml ./
COPY --chown=airflow:0 src/ ./src/
COPY --chown=airflow:0 sql/ ./sql/

RUN pip install --no-cache-dir \
    "apache-airflow==3.4.0" .

WORKDIR /opt/airflow
