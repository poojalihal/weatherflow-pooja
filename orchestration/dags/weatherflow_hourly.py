"""Hourly WeatherFlow orchestration and failure notification."""

import logging
from datetime import timedelta
from pathlib import Path

import pendulum

from airflow.sdk import dag
from airflow.providers.standard.operators.bash import BashOperator


logger = logging.getLogger(__name__)


def notify_failure(context):
    """Persist a final task failure without exposing credentials."""

    from weatherflow.config import load_config
    from weatherflow.postgres import connect_postgres
    from weatherflow.alerts import initialise_alerts

    ti = context["task_instance"]

    dag_id = ti.dag_id
    task_id = ti.task_id
    run_id = ti.run_id

    key = f"pipeline_failure:{dag_id}:{task_id}:{run_id}"

    prefix = (
        "[CONTROLLED TEST] "
        if dag_id == "weatherflow_failure_demo"
        else ""
    )

    message = (
        f"{prefix}Airflow task {dag_id}.{task_id} "
        f"failed after exhausting retries. "
        f"Run: {run_id}. Review Airflow task logs."
    )

    config = load_config()

    schema_file = Path(
        config["paths"]["schema_sql"]
    ).with_name("schema_alerts.sql")

    try:

        with connect_postgres() as conn:

            with conn.transaction():

                initialise_alerts(
                    conn, schema_file
                )

                existing = conn.execute(
                    """
                    SELECT alert_id
                    FROM alerts_sent
                    WHERE alert_key = %s
                    """,
                    (key,),
                ).fetchone()

                if existing:
                    logger.info(
                        "Duplicate failure alert suppressed"
                    )
                    return

                alert_id = conn.execute(
                    """
                    INSERT INTO alerts (
                        alert_type,
                        message
                    )
                    VALUES ('pipeline_failure', %s)
                    RETURNING alert_id
                    """,
                    (message,),
                ).fetchone()[0]

                conn.execute(
                    """
                    INSERT INTO alerts_sent (
                        alert_key,
                        alert_id
                    )
                    VALUES (%s, %s)
                    """,
                    (key, alert_id),
                )

    except Exception:
        logger.error(
            "Unable to persist pipeline failure alert"
        )
        raise RuntimeError(
            "Failure alert persistence failed"
        ) from None

    logger.error(
        "PIPELINE FAILURE ALERT | %s",
        message,
    )


DEFAULT_ARGS = {
    "owner": "weatherflow",
    "retries": 2,
    "retry_delay": timedelta(minutes=5),
    "retry_exponential_backoff": False,
    "execution_timeout": timedelta(minutes=15),
    "on_failure_callback": notify_failure,
}


@dag(
    dag_id="weatherflow_hourly",
    description="Hourly weather ingestion and risk alerts",
    schedule="0 * * * *",
    start_date=pendulum.datetime(
        2026, 11, 19, tz="UTC"
    ),
    catchup=False,
    max_active_runs=1,
    default_args=DEFAULT_ARGS,
    tags=["weatherflow", "hourly"],
)
def weatherflow_hourly():

    open_meteo = BashOperator(
        task_id="run_open_meteo",
        bash_command="python -m weatherflow run --source open_meteo",
        skip_on_exit_code=None,
        do_xcom_push=False,
    )

    weatherapi = BashOperator(
        task_id="run_weatherapi",
        bash_command="python -m weatherflow run --source weatherapi",
        skip_on_exit_code=None,
        do_xcom_push=False,
    )

    alerts = BashOperator(
        task_id="check_risk_alerts",
        bash_command="python -m weatherflow alerts",
        skip_on_exit_code=None,
        do_xcom_push=False,
    )

    open_meteo >> weatherapi >> alerts


@dag(
    dag_id="weatherflow_failure_demo",
    description="Manual controlled retry and callback test",
    schedule=None,
    start_date=pendulum.datetime(
        2026, 11, 19, tz="UTC"
    ),
    catchup=False,
    max_active_runs=1,
    default_args=DEFAULT_ARGS,
    tags=["weatherflow", "controlled-test"],
)
def weatherflow_failure_demo():

    BashOperator(
        task_id="intentional_failure",
        bash_command=(
            "python -m weatherflow backfill "
            "--start-date 2026-11-21 "
            "--end-date 2026-10-23"
        ),
        skip_on_exit_code=None,
        do_xcom_push=False,
    )


weatherflow_hourly()
weatherflow_failure_demo()
