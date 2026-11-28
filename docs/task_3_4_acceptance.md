# Task 3.4: Orchestrate WeatherFlow with Airflow

**Verification date:** 28 November 2026

**Branch:** feature/airflow

**Status:** Implementation operational; final acceptance
verification completed, with scheduling limitations documented below.

## Infrastructure

| Component | Configuration |
| --- | --- |
| Apache Airflow | 3.4.0 |
| Executor | CeleryExecutor |
| Metadata database | PostgreSQL 16 |
| Weather warehouse | PostgreSQL 18 |
| Message broker | Redis 7.2 |
| Worker UID | 1000 |
| UI | localhost:8080 |
| Shared network | weatherflow-pooja_default |

Airflow runs in a separate Docker Compose project.
The existing weather warehouse and dashboard remain
operational.

## DAG configuration

- DAG ID: weatherflow_hourly.
- Schedule: 0 * * * *.
- Timezone: UTC.
- Catchup: False.
- Maximum active runs: 1.
- Retries: 2.
- Retry delay: 5 minutes.
- Execution timeout: 15 minutes.
- Final task failure callback configured.

Current task dependencies:

    run_open_meteo
          |
          v
    check_risk_alerts

WeatherAPI integration is deferred until Task 3.1.

## Scheduled execution evidence

| Scheduled time UTC | Actual start UTC | Completion UTC | Result |
| --- | --- | --- | --- |
| 03:00 | 03:33:55 | 03:34:01 | Success |
| 04:00 | 04:00:00 | 04:00:06 | Success |
| 05:00 | 15:05:23 | 16:20:13 | Success (delayed) |
| 16:00 | 16:20:14 | 16:20:18 | Success |
| 17:00 | 17:00:00 | Approximately 17:00:06 | Success |

Both completed runs were verified in the Airflow metadata
database with run_type=scheduled and state=success.

## Controlled retry demonstration

DAG: weatherflow_failure_demo.

The demonstration intentionally supplied an invalid
historical backfill date range.

| Attempt | Execution time UTC | Exit code |
| --- | --- | ---: |
| Initial attempt | 03:48:59 | 1 |
| First automatic retry | 03:53:59 | 1 |
| Second automatic retry | 03:59:00 | 1 |

All three attempts produced the expected validation error:

    ValueError: Start date must not be after end date.

Total DAG execution duration: 10 minutes 3 seconds.

The automatic retry mechanism and five-minute retry
intervals were verified using genuine task logs.

## Failure notification

- Callback executed at 03:59:01 UTC.
- PostgreSQL alert ID: 2.
- Alert type: pipeline_failure.
- One controlled failure alert stored.
- One corresponding deduplication key stored.
- Callback message located in attempt=3.log.
- Warehouse retained 3840 weather records.
- Controlled failure DAG paused after verification.

The alert is explicitly labelled CONTROLLED TEST.

## Security

- Runtime credentials are excluded from Git.
- Generated Airflow logs and configuration are ignored.
- Airflow UI is restricted to localhost.
- Worker runs without root privileges.
- Warehouse connectivity verified.

## Acceptance checklist

- [x] Airflow infrastructure operational.
- [x] Separate metadata database.
- [x] Shared warehouse connectivity.
- [x] Hourly DAG configuration verified.
- [x] Two automatic retries verified.
- [x] Five-minute retry delay verified.
- [x] Failure callback persisted to PostgreSQL.
- [x] Failure callback log verified.
- [x] Three consecutive hourly scheduled run IDs succeeded (03:00, 04:00 and 05:00; actual execution was delayed).
- [x] UI rerun idempotency verified.
- [ ] Final staged-file secret protection check.
- [ ] Pull request merged with passing CI.
- [ ] WeatherAPI orchestration integrated.

## Known limitations

- WeatherAPI integration requires Task 3.1.
- Historical reruns use the current pipeline clock rather
  than the original logical execution date.
- Database-and-log alert delivery requires programme
  agreement.
- No external messaging delivery is configured.
- Local scheduling depends on Docker Desktop running.

## Architecture decision

See [ADR 0004](adr/0004-airflow-orchestration.md).


## Final scheduled execution and UI rerun evidence

Five scheduled DAG runs completed successfully on
28 November 2026.

The 05:00 run was delayed. Uninterrupted hourly
execution has not been demonstrated.

The 16:00 scheduled run was cleared and rerun
through the Airflow UI at 16:41 GMT.

Both tasks succeeded on attempt 2.

PostgreSQL verification:

- Weather records before rerun: 3840.
- Weather records after rerun: 3840.
- Newly inserted records: 0.
- Updated records: 50.
- Duplicate key groups: 0.

Evidence:

- [Scheduled runs](screenshots/airflow-scheduled-runs.png)
- [Successful UI rerun](screenshots/airflow-rerun-success.png)
- [PostgreSQL failure alert](screenshots/airflow-failure-alert.png)
- [Final task failure](screenshots/airflow-final-failure.png)
- [Automatic retry](screenshots/airflow-task-retry.png)

WeatherAPI orchestration remains a follow-up
for Task 3.1.

## Dual-source orchestration follow-up

28 November 2026:

- WeatherAPI task integrated.
- DAG version v2.
- All seven Airflow services healthy.
- No DAG import errors.
- Scheduled 19:00 UTC execution: SUCCESS.
- All three tasks completed successfully in 11 seconds.

Evidence:
- [Dual-source graph](screenshots/airflow-dual-source-graph.png)
- [Scheduled success](screenshots/airflow-dual-source-success.png)

## Final hourly scheduling evidence

28 November 2026:

- 19:00 UTC: SUCCESS, 11 seconds, DAG v2.
- 20:00 UTC: SUCCESS, 10.1 seconds, DAG v3.
- 21:00 UTC: SUCCESS, 8.42 seconds, DAG v3.
- All nine task executions succeeded.
- Three consecutive scheduled hourly runs verified.

See the [final Week 3 audit](week3_deliverables_audit.md).
