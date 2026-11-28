# Week 3 Deliverables and Acceptance Audit

**Verification date:** 28 November 2026

**Original submission deadline:** 25 November 2026, 18:00 UK

**Repository:** weatherflow-pooja

**Verified implementation merge commit:** 618b0ce

## Executive summary

All six Week 3 technical implementations have been
merged into main.

The final implementation integrates two weather
providers, PostgreSQL, Docker, Airflow, GitHub Actions,
Streamlit, automated validation and risk alerting.

The Week 3 reflection and skills tracker have also
been created or updated.

The final clean-clone acceptance test successfully
demonstrated reproducible historical and dual-source
forecast ingestion.

Remaining acceptance limitations are documented below.

## D3.1 — WeatherAPI and Secrets Management

Implementation status: COMPLETE

Pull Request: #16

Implementation commit: ba081fb

Merge commit: 618b0ce

- [x] WeatherAPI integrated as a second weather provider.
- [x] API key configured through environment variables.
- [x] Private environment files ignored by Git.
- [x] .env.example committed.
- [x] Missing API key returns exit code 1.
- [x] Missing key prevents network requests.
- [x] Provider-specific pure normalisers implemented.
- [x] WeatherAPI condition code mapping implemented.
- [x] Genuine six-hour API fixture verified.
- [x] Shared canonical schema and processing.
- [x] Configurable cross-source DQ check.
- [x] Both providers loaded into PostgreSQL.
- [x] Repeated ingestion verified.
- [x] Targeted credential security scans passed.
- [x] Final staged credential verification passed.
- [x] GitHub Actions passed.
- [x] Pull request merged.

Evidence:
- [Task 3.1 acceptance](task_3_1_acceptance.md)
- [ADR 0005](adr/0005-weatherapi-and-source-comparison.md)
- [Source counts](screenshots/weatherapi-source-counts.png)
- [Cross-source validation](screenshots/weatherapi-cross-source-dq.png)
- [Security audit](screenshots/weatherapi-security-audit.png)

## D3.2 — PostgreSQL Warehouse in Docker

Implementation status: COMPLETE

Pull Request: #11

- [x] PostgreSQL 18 warehouse configured.
- [x] Database credentials supplied through environment.
- [x] Named database volume implemented.
- [x] PostgreSQL health check passed.
- [x] Star schema implemented using PostgreSQL types.
- [x] Transactional loading implemented with Psycopg 3.
- [x] Idempotent composite-key upserts verified.
- [x] New and updated record counts logged.
- [x] Historical data rebuilt from raw weather responses.
- [x] Database rollback behaviour tested.
- [x] Database volume persistence verified.
- [x] All five analytical SQL queries executed.
- [x] Pull request merged.

Evidence:
- [Task 3.2 acceptance](task_3_2_acceptance.md)
- [ADR 0001](adr/0001-postgresql-warehouse.md)

## D3.3 — Docker Containerisation

Implementation status: COMPLETE

Pull Request: #12

- [x] Dockerfile created.
- [x] .dockerignore configured.
- [x] Docker Compose pipeline and warehouse services.
- [x] Environment-based database connectivity.
- [x] Non-root pipeline container.
- [x] Persistent data and log storage.
- [x] Successful containerised pipeline execution.
- [x] Repeated execution verified.
- [x] Missing WeatherAPI key failure verified.
- [x] Fresh-clone pipeline reproducibility verified.
- [x] Pull request merged.

Evidence:
- [Task 3.3 acceptance](task_3_3_acceptance.md)
- [ADR 0002](adr/0002-containerise-pipeline.md)

## D3.4 — Airflow Orchestration

Implementation status: COMPLETE

Pull Request: #15

Dual-source follow-up: Pull Request #16

- [x] Airflow 3.4.0 configured using Docker Compose.
- [x] Separate Airflow metadata database.
- [x] Shared network connection to the weather warehouse.
- [x] Hourly weatherflow_hourly DAG implemented.
- [x] Catchup disabled.
- [x] Maximum active runs set to one.
- [x] Two retries configured.
- [x] Five-minute retry delay configured.
- [x] Pipeline failure callback implemented.
- [x] Controlled task failure demonstrated.
- [x] Failure alert recorded in PostgreSQL.
- [x] Scheduled executions verified.
- [x] UI rerun idempotency verified.
- [x] Separate Open-Meteo and WeatherAPI tasks.
- [x] Risk alert task follows both ingestion tasks.
- [x] No DAG import errors.
- [x] Targeted Airflow log credential scan passed.
- [x] Pull requests merged.
- [x] Three consecutive successful hourly executions
      of the dual-source DAG verified.

Successful scheduled runs have been demonstrated.
Earlier execution delays mean uninterrupted operation
should be documented separately.

The final dual-source execution at 19:00 UTC on
28 November 2026 completed all three tasks in 11 seconds.

Evidence:
- [Task 3.4 acceptance](task_3_4_acceptance.md)
- [ADR 0004](adr/0004-airflow-orchestration.md)
- [Dual-source DAG](screenshots/airflow-dual-source-graph.png)
- [Scheduled success](screenshots/airflow-dual-source-success.png)

## D3.5 — GitHub Actions Continuous Integration

Implementation status: COMPLETE

Pull Request: #14

- [x] GitHub Actions CI workflow created.
- [x] Automated checks on pushes.
- [x] Automated checks on pull requests.
- [x] PostgreSQL integration test service.
- [x] Minimum coverage threshold of 70%.
- [x] CI badge added to README.
- [x] Intentional failing test demonstrated.
- [x] Successful recovery after removing failing test.
- [x] Final local test suite passed.
- [x] Final WeatherAPI pull request CI passed.
- [x] Final merged main branch CI passed.

Final local automated test results:

| Metric | Result |
|---|---:|
| Passing tests | 88 |
| Failed tests | 0 |
| Statement coverage | 85.61% |
| Minimum coverage | 70% |
| Local test duration | 8.15 seconds |

Final GitHub Actions results:

| CI Run | Trigger | Duration | Result |
|---|---|---|---|
| 11 | WeatherAPI implementation commit | 1m 0s | SUCCESS |
| 12 | WeatherAPI pull request 16 | 1m 4s | SUCCESS |
| 13 | Merge commit 618b0ce on main | 1m 3s | SUCCESS |

Evidence:
- [Task 3.5 acceptance](task_3_5_acceptance.md)
- [Final successful CI](screenshots/ci-weatherapi-main-success.png)

## D3.6 — Streamlit Dashboard, Alerts and ADRs

Implementation status: COMPLETE

Pull Request: #13

Follow-up integration: Pull Requests #15 and #16

- [x] Streamlit dashboard implemented.
- [x] PostgreSQL connectivity verified.
- [x] Five UK cities displayed.
- [x] Outdoor work risk visualisation.
- [x] Seven-day temperature and wind trend charts.
- [x] Cross-source forecast comparison.
- [x] Forecast freshness displayed.
- [x] Latest DQ result displayed.
- [x] High-risk weather alerts implemented.
- [x] Alert deduplication verified.
- [x] Synthetic high-risk alert demonstrated.
- [x] Pipeline failure alert demonstrated.
- [x] At least three ADRs created.
- [x] Fresh-clone dashboard verified.
- [ ] Programme agreement on database-based
      alert delivery fallback.

Five architecture decision records have been created.

| ADR | Decision |
|---|---|
| 0001 | PostgreSQL warehouse |
| 0002 | Pipeline containerisation |
| 0003 | Alert delivery and deduplication |
| 0004 | Airflow orchestration |
| 0005 | WeatherAPI and source comparison |

The dashboard explicitly communicates incomplete
historical coverage and does not fabricate missing data.

Evidence:
- [Task 3.6 acceptance](task_3_6_acceptance.md)
- [ADR 0003](adr/0003-alert-delivery-and-deduplication.md)
- [Dual-source dashboard](screenshots/weatherflow-source-comparison.png)

## D3.7 — Weekly Reflection and Skills Tracker

Implementation status: COMPLETE AND MERGED

- [x] Week 3 reflection created.
- [x] Technical achievements documented.
- [x] Challenges and solutions documented.
- [x] Measured verification results documented.
- [x] Outstanding limitations documented.
- [x] Week 4 learning goals recorded.
- [x] Skills tracker updated.
- [x] Previous weekly assessments preserved.

Evidence:
- [Week 3 reflection](reflections/week_3.md)
- [Skills tracker](skills_tracker.md)

## Final Main Warehouse Results

| Metric | Verified result |
|---|---:|
| Cities | 5 |
| Weather providers | 2 |
| Open-Meteo archive | 3600 |
| Open-Meteo forecast | 240 |
| WeatherAPI forecast | 240 |
| Total weather facts | 4080 |
| Duplicate fact key groups | 0 |
| Matched cross-source city-hours | 120 |
| Maximum temperature disagreement C | 2.10 |
| Disagreements above 3 C | 0 |

These are measured verification results, not live totals.

## Final Clean-Clone Verification

Verification date: 28 November 2026

An isolated acceptance environment was created from
a fresh clone of the merged main branch.

Separate database storage, container images and
network ports protected the original environment.

| Component | Acceptance environment |
|---|---|
| Compose project | weatherflow-week3-acceptance |
| PostgreSQL host port | 5434 |
| Streamlit host port | 8502 |
| Historical backfill | 7 days |
| Configured cities | 5 |
| Database health | Healthy |
| Dashboard health response | ok |

### Historical Backfill and Dual-Source Idempotency

| Source | First run | Second run |
|---|---:|---:|
| open_meteo_archive | 840 | 840 |
| open_meteo_forecast | 240 | 240 |
| weatherapi_forecast | 240 | 240 |
| Total fact records | 1320 | 1320 |
| Duplicate key groups | 0 | 0 |

Both dual-source forecast executions succeeded.

| Load operation | First run | Second run |
|---|---:|---:|
| New Open-Meteo records | 240 | 0 |
| Updated Open-Meteo records | 0 | 35 |
| New WeatherAPI records | 240 | 0 |
| Updated WeatherAPI records | 0 | 240 |
| Quarantined forecast records | 0 | 0 |

The second execution added zero new fact records.

Cross-source data quality checks passed during
both executions.

Clean-clone pipeline reproducibility: PASS

Clean-clone idempotency: PASS

### Clean-Clone Dashboard

| Check | Result |
|---|---|
| Dashboard health endpoint | PASS |
| Warehouse record count | 1320 |
| Cities displayed | 5 |
| Latest DQ status | SUCCESS |
| Quarantined records | 0 |
| Forecast freshness | PASS |
| Available forecast city-hours | 120 |
| Missing forecast city-hours | 0 |
| Temperature and wind charts | PASS |
| Both forecast providers displayed | PASS |
| Birmingham matching hours | 4 |
| Disagreements above threshold | 0 |
| Disagreement rate | 0.0 percent |

Clean-clone dashboard verification: PASS

The dashboard displayed an incomplete historical
coverage warning, as expected.

The test used the containerised dashboard on the
existing Docker-enabled Windows machine rather than
a native Streamlit installation on a separate machine.

### Clean-Clone Evidence

- [First execution](screenshots/week3-clean-clone-first-run.png)
- [Second execution](screenshots/week3-clean-clone-second-run.png)
- [Dashboard](screenshots/week3-clean-clone-dashboard.png)

## Credential Security

Targeted security verification passed.

| Inspected content | Count |
|---|---:|
| Repository files | 100 |
| Raw weather files | 334 |
| Pipeline logs | 31 |
| DQ reports | 27 |
| Airflow logs | 22 |
| Parquet files | 28 |
| Decoded Parquet records | 14075 |
| PostgreSQL tables | 5 |
| PostgreSQL records | 5186 |
| Final staged WeatherAPI files | 25 |

The known WeatherAPI key was not detected in the
inspected content.

The key prefix was not detected in inspected local
Git history before the WeatherAPI commit.

Private environment files were excluded from Git.

The audit was targeted rather than comprehensive.

## Outstanding Requirements and Limitations

- Obtain programme agreement on the PostgreSQL
  alert delivery fallback.
- Complete the outstanding Week 2 peer-review exchange.
- Improve historical dashboard coverage.
- Improve individual CLI and WeatherAPI test coverage.
- Branch protection enforcement has not been verified.
- Independent clean-machine verification has not
  been performed; the clean-clone test used Docker
  on the existing development machine.

## Final Assessment

All seven Week 3 deliverables have been implemented
or created.

All six technical implementations are merged.

The final merged implementation passed GitHub Actions.

The fresh-clone Docker pipeline and dashboard tests passed.

The targeted credential security audit passed.

The architecture decision requirement was exceeded.

The remaining acceptance limitations are explicitly
recorded and should not be represented as completed
without supporting evidence.

Final documentation was merged through Pull Request 17.
The post-merge CI workflow passed.

## Final consecutive hourly scheduling verification

Verification date: 28 November 2026

| Scheduled UTC | Actual start UTC | Completion UTC | Duration | DAG version | Result |
|---|---|---|---|---|---|
| 19:00 | 19:00:01 | 19:00:12 | 11 seconds | v2 | SUCCESS |
| 20:00 | 20:00:00 | 20:00:10 | 10.1 seconds | v3 | SUCCESS |
| 21:00 | 21:00:00 | 21:00:09 | 8.42 seconds | v3 | SUCCESS |

All three executions were automatically scheduled.

All nine task executions succeeded:

- run_open_meteo
- run_weatherapi
- check_risk_alerts

Three consecutive successful hourly runs: PASS.

The DAG version changed from v2 to v3, but the
same three-task dependency graph was observed.

Evidence:

- [19:00 execution](screenshots/airflow-dual-source-success.png)
- [20:00 execution](screenshots/airflow-dual-source-2000-success.png)
- [21:00 execution](screenshots/airflow-dual-source-2100-success.png)
- [Airflow overview](screenshots/airflow-three-consecutive-successful-runs.png)

## Final documentation CI verification

Pull Request 17 successfully merged into main.

Documentation commit: 74cdc2f

Merge commit: 1d8853b

| CI run | Trigger | Duration | Result |
|---|---|---|---|
| 14 | Documentation commit | 48 seconds | SUCCESS |
| 15 | Documentation pull request | 1m 5s | SUCCESS |
| 16 | Main branch merge | 1m 4s | SUCCESS |

Evidence:

- [Final successful CI](screenshots/ci-week3-final-main-success.png)
- [Merged pull request](screenshots/week3-final-pr-merged.png)
