# ADR 0004: Orchestrate WeatherFlow with Apache Airflow

- **Status:** Accepted
- **Date:** 2026-11-28
- **Author:** Pooja Lihal

## Context

WeatherFlow requires reliable hourly execution without
manual intervention. Failed tasks must be retried
automatically and failures must be recorded.

The existing Docker-based PostgreSQL warehouse and
Streamlit dashboard must remain operational.

## Decision

Use Apache Airflow 3.4.0 with CeleryExecutor, Redis,
and a separate PostgreSQL 16 metadata database.

Extend the official Airflow image with WeatherFlow
and connect application services to the existing
warehouse through a shared Docker network.

Schedule the pipeline hourly with catchup disabled,
one active DAG run, two retries and five-minute delays.

## Consequences

- Good: Automated hourly pipeline execution.
- Good: Visible execution history and task logs.
- Good: Automatic retries and failure notifications.
- Good: Separate orchestration and warehouse databases.
- Bad: Additional Docker services consume resources.
- Bad: The local scheduler requires Docker to remain running.
- Bad: Historical reruns use the pipeline's current clock
  rather than the original logical execution date.
- Follow-up: Add WeatherAPI integration in Task 3.1.
- Follow-up: Obtain agreement on the database alert fallback.

## Alternatives considered

| Alternative | Why not chosen |
| --- | --- |
| Manual execution | Requires continuous intervention. |
| Cron | Limited task monitoring and retry management. |
| Windows Task Scheduler | Less portable across environments. |

## Evidence

- Airflow 3.4.0 successfully installed.
- Shared warehouse connectivity verified.
- Non-root worker execution verified using UID 1000.
- Hourly runs at 03:00 and 04:00 GMT succeeded.
- Controlled failure completed three attempts.
- Initial attempt: 03:48:59 GMT.
- First retry: 03:53:59 GMT.
- Second retry: 03:59:00 GMT.
- Failure callback: 03:59:01 GMT.
- One failure alert and deduplication key stored.
- Weather warehouse retained 3840 records after the test.
- Controlled failure DAG paused after verification.

- Five scheduled executions completed successfully.
- The 05:00 scheduled execution was delayed.
- UI rerun completed successfully on attempt 2.
- PostgreSQL upsert: 0 new records and 50 updates.
- Warehouse count remained 3840.
- Duplicate key groups: 0.

Uninterrupted hourly execution has not been
demonstrated. WeatherAPI integration remains
a follow-up under Task 3.1.
