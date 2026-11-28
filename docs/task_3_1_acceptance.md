# Task 3.1: A Second Source and Secrets

Verification date: 28 November 2026

## Implementation

- WeatherAPI account and API key configured.
- Environment-based secrets management.
- Secure request handling and transient retries.
- Pure provider-specific normalisers.
- WeatherAPI reference CSV containing 60 condition codes.
- Shared transformation, validation and loading.
- Configurable cross-source temperature DQ warning.
- Genuine six-hour WeatherAPI London fixture.
- Explicit CLI source selection.

## Automated testing

| Metric | Result |
|---|---:|
| Tests passed | 88 |
| Tests failed | 0 |
| Code coverage | 85.61% |
| Required coverage | 70% |
| Execution duration | 8.15 seconds |

## Missing-key verification

The Docker pipeline was executed with WEATHERAPI_KEY
temporarily overridden with an empty value.

The pipeline returned a clear missing-key error and
exit code 1.

Automated testing verified that a missing API key
prevents a network request.

## Live warehouse verification

| Source | Records | Cities |
|---|---:|---:|
| open_meteo_archive | 3600 | 5 |
| open_meteo_forecast | 240 | 5 |
| weatherapi_forecast | 240 | 5 |
| Total | 4080 | |

The first dual-source execution succeeded at 18:25 UTC.

The default run command was executed again at 18:34 UTC.

| Metric | First run | Second run |
|---|---:|---:|
| New Open-Meteo records | 0 | 0 |
| Updated Open-Meteo records | 40 | 40 |
| New WeatherAPI records | 240 | 0 |
| Updated WeatherAPI records | 0 | 240 |
| Quarantined records | 0 | 0 |
| Total warehouse facts | 4080 | 4080 |
| Duplicate key groups | 0 | 0 |
| Exit code | 0 | 0 |

Live dual-source idempotency verified.

## Cross-source data quality

| Metric | Result |
|---|---|
| Check | cross_source_temperature |
| Dimension | consistency |
| Severity | warn |
| Configured threshold | 3 C |
| Matched city-hours | 120 |
| Above threshold | 0 |
| Worst city reported | Cardiff |
| Maximum difference | 2.10 C |
| Result | PASS |

Independent PostgreSQL verification:

| City | Matched hours | Average difference C | Maximum difference C |
|---|---:|---:|---:|
| Cardiff | 24 | 0.93 | 2.10 |
| Manchester | 24 | 0.74 | 2.10 |
| Birmingham | 24 | 0.66 | 1.80 |
| Edinburgh | 24 | 0.50 | 1.20 |
| London | 24 | 0.23 | 0.50 |

DQ report:
20261128T182504237349.md

## Dashboard verification

The Cardiff source comparison displayed both forecasts,
six matching future hours and zero threshold violations.

The disagreement rate was 0.0 percent.

Different provider forecast horizons explain the
limited matching coverage in the dashboard.

## Airflow integration

DAG: weatherflow_hourly
Version: v2
Schedule: hourly
Catchup: False
Maximum active runs: 1
Retries: 2
Retry delay: 5 minutes

Task dependencies:

run_open_meteo -> run_weatherapi -> check_risk_alerts

All seven Airflow services were healthy.
No DAG import errors were reported.

Scheduled execution:
2026-11-28T19:00:00+00:00

Actual start: 19:00:01 UTC
Completion: 19:00:12 UTC
Duration: 11 seconds
Successful tasks: 3 of 3
Result: SUCCESS

## Credential security audit

| Inspected component | Result |
|---|---|
| Local Git history key-prefix scan | PASS |
| Repository files | 100 checked |
| Raw weather files | 334 checked |
| Pipeline logs | 31 checked |
| DQ reports | 27 checked |
| Airflow logs | 22 checked |
| Parquet files | 28 checked |
| Decoded Parquet records | 14075 checked |
| PostgreSQL tables | 5 checked |
| PostgreSQL records | 5186 checked |
| Legacy SQLite database | PASS |
| Private environment files ignored | PASS |
| .env.example tracked | PASS |

No WeatherAPI credential was detected in the inspected
repository files, logs, raw data or decoded records.

The Airflow log scan was performed inside Linux after
Windows could not access the latest symbolic link.
One symbolic link was skipped.

This was a targeted audit of the known credential,
not a comprehensive security assessment.

## Screenshot evidence

- [Missing API key](screenshots/weatherapi-missing-key.png)
- [PostgreSQL source counts](screenshots/weatherapi-source-counts.png)
- [Cross-source DQ](screenshots/weatherapi-cross-source-dq.png)
- [Idempotency](screenshots/weatherapi-idempotency.png)
- [Dashboard comparison](screenshots/weatherflow-source-comparison.png)
- [Dual-source DAG graph](screenshots/airflow-dual-source-graph.png)
- [Successful scheduled run](screenshots/airflow-dual-source-success.png)
- [Security audit](screenshots/weatherapi-security-audit.png)

## Architecture decision

[ADR 0005](adr/0005-weatherapi-and-source-comparison.md)

## Acceptance checklist

- [x] API key configured through environment variables.
- [x] API key prefix absent from locally inspected Git history.
- [x] Private credential files excluded from Git.
- [x] .env.example committed.
- [x] Missing key returns exit code 1.
- [x] Missing key prevents network requests in automated testing.
- [x] Both providers load into the same fact table.
- [x] Pure normalisers and genuine test fixture verified.
- [x] Cross-source DQ warning implemented and verified.
- [x] Configured 3 C disagreement threshold.
- [x] Automated tests and coverage requirement passed.
- [x] Live dual-source idempotency verified.
- [x] Dashboard comparison verified.
- [x] Scheduled dual-source Airflow execution verified.
- [x] Targeted credential scans passed.
- [x] Final staged credential verification passed.
- [ ] Confirm visual credential review of every screenshot.
- [x] Final commit and push: ba081fb.
- [x] GitHub Actions checks passed: CI runs 11, 12 and 13.
- [x] Pull request 16 merged: 618b0ce.

## Known limitations

Historical weather coverage remains incomplete for the
dashboard's seven-day trend window.

The forecast providers have different available horizons.

Uninterrupted hourly scheduling remains subject to
local Docker availability.

Programme agreement on PostgreSQL-based alert delivery
remains outstanding.

The WeatherAPI module and CLI have lower individual
automated coverage despite passing overall coverage.
Live execution checks supplement the automated tests.

## Final merged implementation verification

28 November 2026:

- Implementation commit: ba081fb.
- Pull Request 16 merged into main.
- Merge commit: 618b0ce.
- CI run 13: SUCCESS in 1 minute and 3 seconds.
- All 25 staged files passed targeted credential scans.
- Clean-clone seven-day backfill: 840 archive records.
- First dual-source execution: 1320 total facts.
- Second dual-source execution: 1320 total facts.
- Duplicate key groups: zero.
- Clean-clone dashboard health: PASS.
- Both forecast providers displayed.

See the [Week 3 deliverables audit](week3_deliverables_audit.md).
