# Week 3 Reflection — WeatherFlow

**Date:** 28 November 2026

## What I built

During Week 3, I developed WeatherFlow from a modular
and tested ETL pipeline into a containerised,
multi-source data engineering solution with automated
orchestration, continuous integration, monitoring
and analytical visualisation.

### Task 3.1 — Second Weather Source and Secrets Management

- Integrated WeatherAPI alongside Open-Meteo.
- Configured API authentication using environment variables.
- Protected credentials using ignored .env files.
- Implemented provider-specific pure normalisers.
- Standardised WeatherAPI timestamps using time_epoch.
- Created a reference mapping for 60 weather condition codes.
- Reused existing transformation, validation and loading logic.
- Implemented configurable cross-source temperature validation.
- Added command-line source selection.
- Created a genuine WeatherAPI test fixture.
- Performed targeted credential security audits.

The first dual-source execution loaded 240 new WeatherAPI
records, increasing the warehouse fact count to 4080.

Repeated executions maintained the same fact count
without introducing duplicate records.

Cross-source validation compared 120 matching city-hours.
The maximum temperature difference was 2.10 C, with
zero observations exceeding the configured 3 C threshold.

### Task 3.2 — PostgreSQL Warehouse

- Migrated the analytical star schema to PostgreSQL 18.
- Used Docker to run the PostgreSQL database.
- Implemented database access using Psycopg 3.
- Preserved the city and date dimensions and weather fact table.
- Implemented transactional and idempotent upserts.
- Verified database constraints and foreign-key relationships.
- Executed five analytical SQL queries.
- Verified database persistence using a Docker volume.

The historical archive contained 3600 records across
five UK cities for the period 23 October to
21 November 2026.

Historical and forecast loading produced 3840 fact
records before the WeatherAPI integration.

### Task 3.3 — Docker Containerisation

- Created a Dockerfile for the WeatherFlow pipeline.
- Configured .dockerignore to exclude unnecessary files.
- Used Docker Compose to connect the pipeline and warehouse.
- Configured environment-based database connectivity.
- Implemented persistent volumes and bind mounts.
- Configured the pipeline to run as a non-root user.
- Verified reproducible image building.
- Verified safe repeated containerised pipeline executions.

I learned how containerisation reduces differences
between development environments and runtime systems.

### Task 3.4 — Airflow Orchestration

- Configured Apache Airflow using Docker Compose.
- Used CeleryExecutor with Redis and a separate
  PostgreSQL metadata database.
- Created an hourly WeatherFlow DAG.
- Configured task dependencies, retries and retry delays.
- Disabled catchup and limited active DAG runs.
- Implemented a PostgreSQL-based pipeline failure alert.
- Created a controlled failure demonstration.
- Verified successful scheduled executions.
- Integrated separate Open-Meteo and WeatherAPI tasks.

The final DAG executes:

run_open_meteo -> run_weatherapi -> check_risk_alerts

The scheduled execution at 19:00 UTC on
28 November 2026 completed all three tasks
successfully in 11 seconds.

### Task 3.5 — Continuous Integration

- Created a GitHub Actions CI workflow.
- Configured automated testing on pushes and pull requests.
- Configured a PostgreSQL service for integration testing.
- Added a minimum code coverage requirement of 70%.
- Added a CI status badge to the README.
- Deliberately introduced a failing test to verify that
  the CI workflow correctly reports unsuccessful checks.
- Removed the intentional failure and verified successful CI.

The final local WeatherAPI test suite contained
88 passing tests with 85.61% overall statement coverage.

### Task 3.6 — Dashboard and Risk Alerts

- Developed a Streamlit dashboard connected to PostgreSQL.
- Displayed weather information for five UK cities.
- Implemented upcoming outdoor work risk visualisation.
- Added temperature and wind trend charts.
- Implemented cross-source forecast comparison.
- Displayed freshness and data quality information.
- Implemented risk alert generation and deduplication.
- Created a Docker image for the dashboard.

I tested alert generation using isolated synthetic
high-risk observations and verified that repeated
alert execution did not generate duplicate alerts.

The dashboard displayed both weather sources for Cardiff,
with six matching future hours and no disagreements
above the configured threshold.

### Architecture Decision Records

I documented five architectural decisions:

1. PostgreSQL warehouse.
2. Pipeline containerisation.
3. Alert delivery and deduplication.
4. Airflow orchestration.
5. WeatherAPI integration and source comparison.

This exceeds the Week 3 minimum requirement of three ADRs.

## What went well

- I successfully integrated two independent weather
  providers into a shared processing architecture.
- I preserved the existing canonical data schema.
- I maintained idempotent loading while introducing
  additional providers and infrastructure.
- I gained practical experience with PostgreSQL,
  Docker, Airflow, GitHub Actions and Streamlit.
- I continued developing automated tests throughout
  the implementation.
- I verified security, data quality and database
  integrity rather than relying only on successful
  execution messages.
- I documented technical decisions and measurable
  acceptance evidence.
- I completed and merged the six Week 3 technical
  implementation pull requests.

## What was hard, and how I solved it

### 1. PostgreSQL and Windows compatibility

Installing and using native PostgreSQL dependencies
on Windows presented compatibility and application
control challenges.

I used a Linux Docker environment for integration
testing and database execution.

This helped me understand the value of isolated,
reproducible environments.

### 2. Historical extraction failures

Some historical API requests returned invalid responses.

Rather than treating incomplete extraction as successful,
the data quality checks prevented an incomplete load.

I reused valid raw responses through a controlled replay
workflow and verified the expected 3600 archive records.

This demonstrated the importance of raw data retention
and completeness checks.

### 3. Docker networking and permissions

Understanding container networking, database hostnames,
persistent volumes and file permissions was challenging.

I investigated container configuration and verified
that the non-root pipeline could access the required
storage locations.

### 4. Airflow orchestration

Airflow introduced several unfamiliar components,
including the scheduler, worker, triggerer, DAG
processor, metadata database and message broker.

I learned how task dependencies, retries, execution
states and failure callbacks work together.

I also observed delayed scheduled executions and learned
that successful run states do not necessarily prove
uninterrupted scheduling.

### 5. Continuous integration

I learned how GitHub Actions can create an isolated
testing environment and automatically execute tests.

Deliberately introducing a failing test helped me
understand the difference between a successful local
implementation and an automated quality gate.

### 6. Dashboard visualisation

The dashboard initially contained a chart compatibility
issue.

I corrected the trend visualisation using Altair and
verified the dashboard again.

I also learned that missing historical data should
be displayed transparently rather than connected
across missing periods.

### 7. Multiple data sources

Open-Meteo and WeatherAPI use different response
structures, weather codes and timestamp conventions.

I implemented provider-specific normalisation while
preserving shared downstream processing.

I learned that different forecasts can legitimately
disagree and that these disagreements should remain
visible rather than being silently removed.

### 8. Credential security

I learned that excluding .env from Git is only
one part of protecting credentials.

I also checked Git history, repository files, raw
JSON, logs, DQ reports, decoded Parquet records
and stored database records.

Windows could not access an Airflow symbolic link,
so I completed the log audit inside the Linux container.

The targeted scans found no matching WeatherAPI
credential in the inspected content.

## What surprised me

- Docker containers can provide a consistent execution
  environment despite operating system differences.
- PostgreSQL data can survive container recreation when
  stored in a persistent volume.
- Airflow can automatically retry failed tasks and
  trigger a failure alert.
- Including the source in the composite fact key
  allows different forecasts to coexist safely.
- A dashboard may show fewer matching observations
  than the warehouse because it uses a narrower
  time window.
- Repeated ingestion does not need to increase
  database record counts.
- Code coverage can decrease when additional
  functionality is introduced, even when more tests
  are passing.
- Automated testing and data quality validation
  protect different aspects of a data pipeline.

## Measured Week 3 achievements

| Metric | Result |
|---|---|
| Local automated tests | 88/88 passed |
| Failed tests | 0 |
| Test execution duration | 8.15 seconds |
| Overall statement coverage | 85.61% |
| Required minimum coverage | 70% |
| Weather providers | 2 |
| Configured cities | 5 |
| Open-Meteo archive records | 3600 |
| Open-Meteo forecast records | 240 |
| WeatherAPI forecast records | 240 |
| Verified total weather facts | 4080 |
| Duplicate fact key groups | 0 |
| Quarantined records during final live verification | 0 |
| Cross-source matched city-hours | 120 |
| Maximum temperature disagreement | 2.10 C |
| Disagreements above threshold | 0 |
| Configured disagreement threshold | 3 C |
| Airflow successful dual-source tasks | 3/3 |
| Scheduled dual-source execution duration | 11 seconds |
| Architecture decision records | 5 |
| Minimum required ADRs | 3 |
| Repository files inspected during audit | 100 |
| Raw weather files inspected | 334 |
| Pipeline log files inspected | 31 |
| DQ reports inspected | 27 |
| Airflow log files inspected | 22 |
| Parquet files inspected | 28 |
| Decoded Parquet records inspected | 14075 |
| PostgreSQL tables inspected | 5 |
| PostgreSQL records inspected | 5186 |
| Final staged files inspected | 25 |
| Targeted credential audit | PASS |
| Week 3 technical implementations merged | 6/6 |

These measurements represent the recorded verification
runs rather than continuously updated production totals.

## Applying my professional experience

My professional experience as a Data Quality Analyst
helped me understand the importance of consistency,
traceability, accuracy and reliable quality reporting.

Week 3 allowed me to apply these principles across
multiple data providers and operational systems.

The cross-source temperature checks particularly
helped me understand how data consistency can be
measured when two independent sources describe
the same underlying conditions.

I also developed a stronger understanding of how
quality controls, software testing, database
constraints and monitoring work together.

These skills are relevant to my professional
development in data quality, analytics and
data engineering.

## What I would do differently

- Plan infrastructure and environment configuration earlier.
- Practise Docker and PostgreSQL commands independently.
- Improve test coverage for command-line execution
  and the WeatherAPI extraction module.
- Investigate continuous scheduling and recovery
  after longer outages.
- Test daylight saving time edge cases more thoroughly.
- Establish alert delivery requirements earlier.
- Arrange peer review earlier in the development process.
- Review README instructions from a fresh-clone perspective.
- Continue developing smaller implementations independently.
- Allocate more time for final integration and documentation.

## What remains outstanding

All six Week 3 technical implementations have been
merged into main through Pull Requests #11 to #16.

The WeatherAPI implementation is commit ba081fb,
merged through Pull Request #16 as commit 618b0ce.

The following acceptance matters still require
confirmation or additional evidence:

- Programme agreement on PostgreSQL-based alert delivery.
- Outstanding Week 2 peer-review exchange.
- Improved historical dashboard coverage.
- Additional CLI and WeatherAPI test coverage.

The original Week 3 submission deadline was
25 November 2026 at 18:00 UK time.

This reflection documents the subsequent technical
completion and verification work on 28 November 2026.

## Goals for Week 4

1. Consolidate my understanding of the complete
   WeatherFlow architecture.

2. Become more confident explaining technical decisions
   and demonstrating the pipeline independently.

3. Verify project reproducibility from a clean clone.

4. Strengthen independent Python and SQL development.

5. Improve operational monitoring and recovery procedures.

6. Increase automated test coverage for uncovered
   execution paths.

7. Improve dashboard interpretation and communication
   of analytical findings.

8. Complete outstanding collaboration and peer-review
   requirements.

9. Prepare clear project documentation and a final
   portfolio presentation.

## Overall reflection

Week 3 was the most technically challenging stage of
WeatherFlow so far.

I progressed from building individual ETL components
to integrating several technologies into a connected
data engineering system.

I gained practical experience with PostgreSQL,
Docker, Airflow, GitHub Actions, Streamlit, multiple
weather providers and secure configuration management.

My main achievement was developing a containerised,
dual-source pipeline with automated orchestration,
88 passing local tests, 85.61% code coverage,
4080 verified weather fact records and no duplicate
fact keys.

Although I still require guidance for complex
implementations, I have developed a stronger
understanding of how data engineering systems
are designed, tested, operated and maintained.

My next priority is to consolidate this knowledge
and become more independent in implementing and
explaining these concepts.

## Final reproducibility and CI verification

After completing the technical implementations,
I tested the final merged repository using a fresh
clone and an isolated Docker environment.

The seven-day historical backfill produced 840 records.
Both dual-source executions maintained 1320 weather
fact records with zero duplicate key groups.

The dashboard successfully connected to the new
warehouse, displayed all five cities and both
weather providers, and returned a healthy response.

GitHub Actions also passed for the WeatherAPI
implementation commit, pull request and final
merge into main.

These checks helped me understand how reproducibility
and independent verification contribute to reliable
data engineering systems.

The verification used Docker on my existing machine,
rather than a separate physical machine.

## Final hourly scheduling verification

I verified three consecutive automatically scheduled
dual-source Airflow executions at 19:00, 20:00 and
21:00 UTC on 28 November 2026.

All nine task executions succeeded.

This demonstrated successful hourly ingestion from
both providers followed by automated risk checking.

The final documentation pull request was also merged
and its post-merge continuous integration checks passed.
