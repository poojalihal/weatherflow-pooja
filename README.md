# WeatherFlow — Automated Weather Data Engineering Pipeline

[![CI](https://github.com/poojalihal/weatherflow-pooja/actions/workflows/ci.yml/badge.svg?branch=main)](https://github.com/poojalihal/weatherflow-pooja/actions/workflows/ci.yml)
[![Release](https://img.shields.io/badge/release-v1.0-blue)](https://github.com/poojalihal/weatherflow-pooja/tree/v1.0)
![Python](https://img.shields.io/badge/Python-3.13-blue)
![PostgreSQL](https://img.shields.io/badge/PostgreSQL-18-blue)
![Coverage](https://img.shields.io/badge/verified_coverage-85.61%25-green)

## Week 4 — Final Project

WeatherFlow is an automated, dual-source weather data engineering
pipeline developed during a four-week Data Engineering Internship.

The project addresses a practical business question:
**Where and when might weather conditions make outdoor work risky?**

WeatherFlow collects, validates, enriches and stores hourly weather
observations and forecasts, providing an analytical warehouse,
an interactive dashboard and risk-alert functionality.

### Cities covered

| City | Country |
|---|---|
| Birmingham | England |
| Cardiff | Wales |
| Edinburgh | Scotland |
| London | England |
| Manchester | England |

## Key Features

- Dual-source ingestion using Open-Meteo and WeatherAPI.
- Historical backfills and watermark-based incremental extraction.
- Raw JSON landing and partitioned Parquet storage.
- Configurable data quality checks and invalid-row quarantine.
- UTC observation timestamps and UK local calendar dimensions.
- PostgreSQL dimensional modelling and transactional upserts.
- Hourly Apache Airflow orchestration with retries.
- Streamlit dashboard for outdoor work risk and weather analysis.
- Database-backed alerts with duplicate-notification prevention.
- Docker-based execution and GitHub Actions CI.
- Automated unit and integration testing.
- Architecture decision records and reproducibility evidence.

## System Architecture

```mermaid
flowchart TD
    A[Open-Meteo API] --> C[Python Extraction]
    B[WeatherAPI] --> C
    C --> D[Raw JSON Storage]
    D --> E[Transform and Enrich]
    E --> F{Data Quality Gate}
    F -->|Invalid rows| G[Quarantine Parquet]
    F -->|Validated records| H[Processed Parquet]
    F --> I[DQ Reports]
    H --> J[PostgreSQL 18 Warehouse]
    J --> K[Streamlit Dashboard]
    J --> L[Risk Alerts and Deduplication]
    M[Apache Airflow] -. Hourly orchestration .-> C
    M -. Schedule alerts .-> L
    N[Docker Compose] -. Runtime environment .-> J
    O[GitHub Actions] -. Automated testing .-> E
    O -. Quality assurance .-> F
```

The shared processing architecture separates extraction,
transformation, validation and loading. Historical and forecast
records remain distinguishable by source.

The fact table grain is one row per city, per hour, per source.

## Technology Stack

| Layer | Technologies |
|---|---|
| Programming | Python 3.13, SQL |
| Data ingestion | Requests, REST APIs |
| Transformation | Pandas |
| Storage | JSON, Apache Parquet, PyArrow |
| Warehouse | PostgreSQL 18, Psycopg |
| Orchestration | Apache Airflow 3.4.0 |
| Containerisation | Docker, Docker Compose |
| Dashboard | Streamlit, Altair |
| Testing | Pytest, pytest-cov |
| CI and version control | Git, GitHub, GitHub Actions |
| Configuration | YAML, environment variables |
| Documentation | Markdown, Mermaid, ADRs |

SQLite and Jupyter Notebook were also used during the earlier
development stages.

## Repository Structure

| Path | Purpose |
|---|---|
| src/weatherflow/ | Modular pipeline implementation |
| dashboard/ | Streamlit dashboard |
| orchestration/ | Airflow configuration and DAGs |
| sql/ | Database schemas and analytical queries |
| tests/ | Automated tests and fixtures |
| docs/adr/ | Architecture decision records |
| docs/reflections/ | Weekly and final learning reflections |
| docs/screenshots/ | Verified implementation evidence |
| notebooks/ | Exploratory data analysis |
| config.yaml | Centralised pipeline configuration |
| Dockerfile | Pipeline container definition |
| Dockerfile.dashboard | Dashboard container definition |
| docker-compose.yml | Warehouse and application services |
| .github/workflows/ | Continuous integration workflows |
| .env.example | Environment variable template |

Generated data, databases, logs and actual credentials are
excluded from version control.

## Quick Start

### Prerequisites

- Git
- Docker with Docker Compose
- A WeatherAPI account and API key for dual-source ingestion
- Python 3.13 for local development and Airflow environment setup

### 1. Clone the repository

```bash
git clone https://github.com/poojalihal/weatherflow-pooja.git
cd weatherflow-pooja
```

To use the verified release code:

```bash
git checkout v1.0
```

### 2. Configure environment variables

Create a local environment file from the supplied template
if one does not already exist:

```bash
cp .env.example .env
```

Configure the database password and matching DATABASE_URL.
Set WEATHERAPI_KEY using your own credential.

Never commit or publicly display the actual .env file.

### 3. Build and start the warehouse

```bash
docker compose build pipeline dashboard
docker compose up -d --wait warehouse
```

### 4. Load historical weather data

```bash
docker compose run --rm pipeline backfill --days 7
```

### 5. Run both forecast providers

```bash
docker compose run --rm pipeline run
```

Alternatively, run a single provider:

```bash
docker compose run --rm pipeline run --source open_meteo
docker compose run --rm pipeline run --source weatherapi
```

### 6. Start the dashboard

```bash
docker compose up -d dashboard
```

Open http://localhost:8501.

### 7. Generate risk alerts

```bash
docker compose run --rm pipeline alerts
```

### 8. Enable hourly orchestration

Follow the detailed Airflow installation instructions in the
historical documentation below, under Week 3: Airflow orchestration.

The weatherflow_hourly DAG executes:

```text
run_open_meteo -> run_weatherapi -> check_risk_alerts
```

Airflow is available at http://localhost:8080 after installation
and successful service startup.

### 9. Stop the application

```bash
docker compose down
```

Do not use down -v unless you intentionally want to delete
the persistent warehouse volume.

## Verified Results

The following measurements are recorded acceptance-test results,
not continuously updated operational metrics.

| Metric | Verified result |
|---|---:|
| Latest complete automated test suite | 88 passed |
| Overall statement coverage | 85.61% |
| Minimum required coverage | 70% |
| Historical thirty-day archive load | 3,600 facts |
| Original warehouse acceptance snapshot | 4,080 facts |
| Final isolated fresh-clone snapshot | 1,320 facts |
| Duplicate key groups in acceptance checks | 0 |
| Consecutive hourly Airflow runs | 3 successful |
| Scheduled Airflow task executions | 9 successful |
| Architecture decision records | 5 |
| Final release CI | Passed |

### Final fresh-clone acceptance

Verified on 29 November 2026 against commit 19afbc5.

A fresh GitHub clone and newly created, isolated PostgreSQL volume
were used on the development laptop. Existing acceptance
configuration and cached Docker image layers were reused.

| Source | First execution | Second execution |
|---|---:|---:|
| Open-Meteo archive | 840 | 840 |
| Open-Meteo forecast | 240 | 240 |
| WeatherAPI forecast | 240 | 240 |
| Total fact records | 1,320 | 1,320 |
| Duplicate key groups | 0 | 0 |

All five historical requests succeeded. Both forecast executions
completed successfully with zero quarantined records.

During the demonstrated incremental run, Open-Meteo extracted
15 records rather than 240, a 93.75% reduction for that window.

The dashboard HTTP health check returned ok.

These results demonstrate reproducibility in an isolated environment
and record-count idempotency. Independent-machine reproducibility
has not been verified.

## Dashboard and Orchestration

### Streamlit dashboard

![WeatherFlow dashboard](docs/screenshots/week3-clean-clone-dashboard.png)

The dashboard displays outdoor work risk, weather trends,
source comparisons, data freshness and data quality summaries.
Missing observations are identified rather than treated as safe.

### Apache Airflow

![Successful Airflow execution](docs/screenshots/airflow-dual-source-2100-success.png)

Three consecutive automatically scheduled hourly runs succeeded
on 28 November 2026, with all nine task executions successful.

### Continuous integration

![Successful CI workflows](docs/screenshots/ci-week3-final-main-success.png)

The final release commit 19afbc5 also passed GitHub Actions
workflow run 19.

[View GitHub Actions](https://github.com/poojalihal/weatherflow-pooja/actions)

## Architecture Decisions

- [ADR 0001 — PostgreSQL warehouse](docs/adr/0001-postgresql-warehouse.md)
- [ADR 0002 — Containerise the pipeline](docs/adr/0002-containerise-pipeline.md)
- [ADR 0003 — Alert delivery and deduplication](docs/adr/0003-alert-delivery-and-deduplication.md)
- [ADR 0004 — Airflow orchestration](docs/adr/0004-airflow-orchestration.md)
- [ADR 0005 — WeatherAPI and source comparison](docs/adr/0005-weatherapi-and-source-comparison.md)

## Known Limitations and Future Improvements

- Partial historical extraction failure can block the entire backfill.
- CLI date validation requires clearer error handling and mutually
  exclusive date arguments.
- Direct automated CLI coverage remains outstanding.
- Peer-review feedback has been received, but the requested fixes
  and reviewed follow-up PR are deferred.
- Alert delivery currently uses PostgreSQL and application logs;
  programme agreement for this fallback remains outstanding.
- Historical coverage gaps can affect dashboard trend comparisons.
- WeatherAPI historical availability depends on subscription access.
- WeatherAPI-specific test coverage can be improved.
- Independent-machine reproduction and larger-scale performance
  testing remain future work.

WeatherFlow is an internship project and analytical decision-support
prototype, not a certified occupational safety system.

## Release and Programme Status

The annotated v1.0 tag identifies the verified application code
at commit 19afbc5.

The final fresh-clone verification and release were completed after
the original 25 November 2026 code-freeze deadline.

Late assessment and acceptance remain subject to the programme lead.
The original release tag has not been backdated or moved.

## Project Documentation

- [Data dictionary](docs/data_dictionary.md)
- [Entity relationship diagram](docs/erd.md)
- [Reference architecture](docs/reference_architecture.md)
- [Reference critique](docs/reference_critique.md)
- [Week 3 acceptance audit](docs/week3_deliverables_audit.md)
- [Week 1 reflection](docs/reflections/week_1.md)
- [Week 2 reflection](docs/reflections/week_2.md)
- [Week 3 reflection](docs/reflections/week_3.md)
- [Final reflection](docs/reflections/final.md)
- [Skills tracker](docs/skills_tracker.md)

## Author

Pooja Lihal

Developed as part of a Data Engineering Internship.

---

## Historical Development and Acceptance Evidence

<details>
<summary>Expand detailed Week 1–3 implementation and testing history</summary>

The following sections preserve the project's development history.
Measurements and implementation descriptions reflect their original
development stages unless a subsequent update is explicitly stated.

## Project Overview

WeatherFlow is a data engineering project that collects weather data for five UK cities using the Open-Meteo API.

The project implements an ETL (Extract, Transform, Load) pipeline that retrieves hourly weather information, stores the original raw data, transforms it into a structured format and loads the results into a SQLite database for SQL analysis.

The five cities covered are:

- Birmingham
- Cardiff
- Edinburgh
- London
- Manchester

## Technologies

- Python
- Git and GitHub
- Requests
- Pandas
- Jupyter Notebook
- SQLite
- SQL
- Python Logging
- VS Code

## Project Structure

```text
weatherflow-pooja/
├── data/
│   ├── raw/
│   └── backups/
├── docs/
│   ├── reflections/
│   │   └── week_1.md
│   ├── reference_critique.md
│   ├── reference_architecture.md
│   ├── data_dictionary.md
│   └── skills_tracker.md
├── logs/
│   └── pipeline.log
├── notebooks/
│   └── 01_explore.ipynb
├── scripts/
│   └── migrate_utc.py
├── sql/
│   └── week1_queries.sql
├── extract.py
├── etl_v1.py
├── requirements.txt
├── requirements-dev.txt
├── README.md
├── .gitignore
└── weather.db
```

The raw data, database, backup and log files are local runtime artefacts and are excluded from version control.

## How to Set Up

1. Clone the repository:

   ```bash
   git clone https://github.com/poojalihal/weatherflow-pooja.git
   cd weatherflow-pooja
   ```

2. Open the project folder in VS Code.

3. Create a Python virtual environment:

   ```bash
   python -m venv .venv
   ```

4. Activate the virtual environment.

   Windows (Git Bash):

   ```bash
   source .venv/Scripts/activate
   ```

   macOS and Linux:

   ```bash
   source .venv/bin/activate
   ```

5. Install the required dependencies:

   ```bash
   python -m pip install -r requirements.txt
   python -m pip install -e .
   ```

6. For notebook exploration, testing and development, install the development dependencies:

   ```bash
   python -m pip install -r requirements-dev.txt
   ```

7. Verify the installed dependencies:

   ```bash
   python -m pip check
   ```

## How to Run the ETL Pipeline

Run the following command from the project root directory:

```bash
python etl_v1.py
```

The pipeline uses absolute project paths derived from `PROJECT_ROOT` using `pathlib`. This ensures that raw data, logs and the SQLite database are stored in the correct project locations regardless of the current working directory.

The pipeline performs three main stages:

### 1. Extract

- Fetches hourly weather data from the Open-Meteo API for five UK cities.
- Requests weather observation timestamps in UTC.
- Uses a configurable request timeout of 10 seconds by default.
- Retries transient API failures up to three times using exponential backoff.
- Does not retry HTTP 4xx client errors.
- Tracks successful extractions and failed cities separately.
- Continues processing the remaining cities if an individual city fails.
- Saves the complete successful API responses as raw JSON files.
- Stores raw files in `data/raw/`, organised by extraction date.
- Prevents raw JSON files from being overwritten when multiple extractions occur within the same second.

### 2. Transform

- Converts API observation timestamps into timezone-aware UTC datetime values.
- Stores the primary observation timestamp as `observed_at_utc`.
- Derives `observed_at_local` using the `Europe/London` timezone.
- Handles UK daylight saving time through timezone-aware conversion.
- Renames weather measurement columns to include their units.
- Adds city and UTC ingestion timestamp information.
- Removes duplicate records using city and UTC observation time.

### 3. Load

- Loads transformed weather records into the SQLite database.
- Creates the `weather_hourly` table if it does not already exist.
- Uses `(city, observed_at_utc)` as the composite primary key.
- Stores timestamps in ISO 8601 format with explicit timezone offsets.
- Uses `INSERT OR REPLACE` to support repeated pipeline runs without creating duplicate city/time records.

## Centralised Pipeline Configuration

The WeatherFlow pipeline uses a shared configuration defined in `extract.py` to avoid duplicated settings and improve maintainability.

### Configuration Constants

| Constant | Purpose |
|---|---|
| `PROJECT_ROOT` | Absolute path to the WeatherFlow project directory |
| `RAW_DIR` | Directory for storing raw API responses |
| `DB_PATH` | Location of the SQLite weather database |
| `LOG_DIR` | Directory for storing structured pipeline logs |
| `BASE_URL` | Open-Meteo API endpoint |
| `HOURLY_VARIABLES` | Weather variables requested from the API |
| `CITIES` | Configured UK cities and their geographical coordinates |

All seven pipeline configuration constants are defined in `extract.py`. The ETL module imports the shared database path, logging directory and extraction function rather than defining them again.

```python
from extract import DB_PATH, LOG_DIR, extract
```

This approach reduces configuration duplication, improves consistency and allows shared pipeline settings to be maintained in one location.

### Working Directory Independence

All pipeline storage paths are derived from `PROJECT_ROOT` using `pathlib`.

The project root is determined from the location of the Python module rather than the current working directory.

```python
PROJECT_ROOT = Path(__file__).resolve().parent
RAW_DIR = PROJECT_ROOT / "data" / "raw"
DB_PATH = PROJECT_ROOT / "weather.db"
LOG_DIR = PROJECT_ROOT / "logs"
```

This ensures that raw JSON files, the SQLite database and pipeline logs remain in their intended project locations even when the pipeline is executed from another directory.

### Configuration and Portability Validation

The centralised configuration was successfully validated on 24 November 2026.

| Validation check | Result |
|---|---|
| Shared pipeline configuration definitions | Passed |
| Shared module imports | Passed |
| Absolute project paths | Passed |
| Standalone extraction for five cities | Passed |
| Full ETL execution with 240 records | Passed |
| Execution from outside the project directory | Passed |
| Correct raw data, database and log locations | Passed |
| No pipeline files created in the home directory | Passed |
| Successful pipeline exit code | 0 |
| Database record count retained | 600 |
| Duplicate primary keys | 0 |
| Database integrity | Passed |

The portability test confirmed that the pipeline could run successfully from the user's home directory while storing all generated files inside the WeatherFlow project directory.

Repeated execution over the same observation window retained the database record count of 600 without creating duplicate primary keys.

The standalone historical migration utility, `scripts/migrate_utc.py`, retains independent project, database and backup paths so that it can operate separately from the normal weather extraction pipeline.

## Timestamp Handling

The pipeline uses three timestamp columns:

| Column | Description |
|---|---|
| `observed_at_utc` | Weather observation timestamp in UTC |
| `observed_at_local` | Weather observation timestamp in the Europe/London timezone |
| `ingested_at_utc` | Timestamp recording when the data was processed, in UTC |

UTC is used as the canonical observation timestamp to provide a consistent timeline and avoid ambiguity during daylight saving time transitions.

Example during British Summer Time:

| Timestamp | Example |
|---|---|
| UTC | `2026-07-15T12:00:00+00:00` |
| UK local | `2026-07-15T13:00:00+01:00` |

## Structured Logging

The pipeline uses Python's built-in logging module instead of print statements.

Log messages include:

- Execution timestamp
- Logging severity level
- Module name
- Descriptive message

Logs are displayed in the terminal and saved to:

```text
logs/pipeline.log
```

## API Retry and Failure Handling

The extraction process includes a retry mechanism to improve pipeline reliability when temporary API or network failures occur.

### Retry Policy

The `fetch_city()` function in `extract.py` makes one initial API request and allows up to three additional retries.

The default request timeout is 10 seconds.

| Error type | Retry behaviour |
|---|---|
| Request timeout | Retry |
| Connection error | Retry |
| HTTP 5xx server error | Retry |
| HTTP 4xx client error | Do not retry |

HTTP 4xx client errors are raised immediately because repeating the same invalid request is unlikely to resolve the problem.

### Exponential Backoff

Temporary failures are retried using exponential backoff, calculated as `2 ** attempt`.

| Request attempt | Waiting time before attempt |
|---|---|
| Initial request | None |
| Retry 1 | 1 second |
| Retry 2 | 2 seconds |
| Retry 3 | 4 seconds |

A maximum of four request attempts is permitted per city by default.

The total scheduled waiting time is seven seconds if all three retries are required, excluding the time spent making the API requests.

If all permitted attempts fail, the final request exception is raised.

### Partial and Complete Failure Handling

The `extract()` function returns two collections:

- Successful city extractions containing the city name and API response.
- Failed city names for which extraction could not be completed.

If an individual city fails, the pipeline continues attempting the remaining cities.

Successful city records are transformed and loaded into SQLite, even when another city fails. However, the overall pipeline execution reports failure.

If all cities fail, transformation and loading are skipped.

Existing database records are not deleted when a city extraction fails. However, previously stored observations for a failed city may become stale.

### Pipeline Exit Codes

The pipeline uses process exit codes to communicate execution status to external systems and future workflow schedulers.

| Exit code | Meaning |
|---|---|
| `0` | All configured cities were successfully processed |
| `1` | One or more city extractions failed |

A partial load does not represent a fully successful pipeline execution.

To run the pipeline and inspect its exit code in Git Bash, macOS or Linux:

```bash
python etl_v1.py
echo $?
```

In Windows PowerShell:

```powershell
python etl_v1.py
echo $LASTEXITCODE
```

Retry attempts, failed cities, extraction summaries and the final pipeline status are recorded in `logs/pipeline.log`.

This prevents incomplete weather data from being silently reported as a successful pipeline execution.

## Example Pipeline Output

### Successful Execution

The following log excerpt was recorded on 24 November 2026 after restoring the correct API endpoint:

```text
2026-11-24 03:52:15,438 | INFO | __main__ | Starting WeatherFlow ETL pipeline...
2026-11-24 03:52:15,438 | INFO | extract | Fetching weather for Birmingham...
2026-11-24 03:52:16,871 | INFO | extract | Extraction summary: 5 successful, 0 failed
2026-11-24 03:52:16,882 | INFO | __main__ | Transformed records: 240
2026-11-24 03:52:16,893 | INFO | __main__ | Loaded 240 rows into weather.db
2026-11-24 03:52:16,893 | INFO | __main__ | Total rows in database: 600
2026-11-24 03:52:16,893 | INFO | __main__ | WeatherFlow ETL pipeline completed successfully!
```

Process exit code: `0`.

The total database record count depends on the existing data and the number of overlapping observation timestamps.

### Failed Execution

The following log excerpt was recorded during a deliberately incorrect API endpoint test on 24 November 2026:

```text
2026-11-24 03:49:10,518 | INFO | extract | Extraction summary: 0 successful, 5 failed
2026-11-24 03:49:10,518 | WARNING | etl_v1 | No successful extractions. Skipping transformation and loading.
2026-11-24 03:49:10,518 | ERROR | etl_v1 | Run FAILED: no data for Birmingham, Cardiff, Edinburgh, London, Manchester
```

Process exit code: `1`.

The incorrect endpoint returned HTTP 404 errors for all five cities. No retries were performed because HTTP 404 is a client error.

The incorrect endpoint was temporarily configured in memory without permanently modifying the source code.

The original database remained unchanged, as verified by matching SHA-256 checksums before and after the failed execution.

A subsequent execution using the correct API endpoint successfully processed all five cities and returned exit code `0`.

## Database Schema

The `weather_hourly` table contains ten columns:

| Column | SQLite Type |
|---|---|
| `city` | TEXT |
| `observed_at_utc` | TEXT |
| `observed_at_local` | TEXT |
| `temperature_c` | REAL |
| `feels_like_c` | REAL |
| `humidity_pct` | INTEGER |
| `precipitation_mm` | REAL |
| `wind_speed_kmh` | REAL |
| `weather_code` | INTEGER |
| `ingested_at_utc` | TEXT |

Composite primary key:

```text
(city, observed_at_utc)
```

Detailed column definitions are available in `docs/data_dictionary.md`.

## Database Migration

The original database schema used a timezone-naive `observed_at` column.

The migration script, `scripts/migrate_utc.py`, was developed to convert existing records to the new timezone-aware schema while preserving historical weather measurements.

The migration process included:

- Creating a SQLite database backup.
- Validating database integrity.
- Converting existing UK local timestamps to UTC.
- Creating a staging table with the updated schema.
- Migrating records within a database transaction.
- Validating record counts and database integrity.
- Rolling back transactional changes if an error occurs.
- Comparing migrated data against the original backup.

The migration was successfully tested on a disposable database copy before being applied to the original database.

All 480 existing records were preserved, with no data mismatches detected during reconciliation.

The migration script is intended only for databases using the legacy schema. It is not required for a fresh installation or a database that has already been migrated.

Before migrating a legacy database, create and validate a backup at:

```text
data/backups/weather_before_utc_migration.db
```

The migration command is:

```bash
python scripts/migrate_utc.py
```

Do not execute the migration again on an already migrated database.

## Data Validation and Idempotency

The updated pipeline was successfully tested on 24 November 2026.

### Database Quality Validation

| Validation metric | Result |
|---|---|
| Cities successfully processed | 5 |
| Hourly records per city per run | 48 |
| Records processed per successful run | 240 |
| Historical records preserved during migration | 480 |
| Total database records after updated pipeline run | 600 |
| Stored records per city | 120 |
| Duplicate primary keys | 0 |
| Missing mandatory values | 0 |
| Invalid or inconsistent observation timestamps | 0 |
| Composite primary key validation | Passed |
| Database integrity | Passed |
| Migration data reconciliation | Passed |
| Record-count idempotency test | Passed |

Running the pipeline again over the same observation window retained the total database record count of 600, with zero duplicate primary keys.

Existing weather measurements and ingestion timestamps may be updated when overlapping records are processed.

### Retry Mechanism Validation

The retry mechanism was tested using Python's `unittest.mock` module to simulate temporary and permanent API failures.

| Test scenario | Verified behaviour | Result |
|---|---|---|
| Temporary request timeout | Successful retry | Passed |
| Temporary connection error | Successful retry | Passed |
| HTTP 503 server error | Successful retry | Passed |
| Multiple transient failures | Backoff intervals of 1, 2 and 4 seconds | Passed |
| Persistent request timeout | Maximum of four attempts followed by an exception | Passed |
| HTTP 404 client error | Immediate exception without retries | Passed |

Mocked waiting functions were used to verify the scheduled exponential backoff intervals without introducing unnecessary delays during testing.

### Pipeline Integration Testing

| Test scenario | Successful cities | Records loaded | Pipeline exit code | Result |
|---|---:|---:|---:|---|
| Normal operation | 5 | 240 | 0 | Passed |
| Simulated partial city failure | 4 | 192 | 1 | Passed |
| Simulated complete city failure | 0 | 0 | 1 | Passed |
| Real incorrect API endpoint | 0 | 0 | 1 | Passed |
| Successful recovery | 5 | 240 | 0 | Passed |

The simulated integration tests used temporary directories and disposable SQLite databases to protect the original project data.

The partial failure test simulated a persistent extraction failure for Cardiff while allowing the remaining four cities to complete successfully.

The complete failure test confirmed that raw data saving, transformation and loading were skipped when all five cities failed.

The incorrect API endpoint test made real HTTP requests and confirmed that the pipeline reported failure with an actual process exit code of `1`.

SHA-256 checksum comparisons confirmed that the original database remained unchanged during the failure tests.

After restoring normal operation, the final database validation confirmed that all 600 records remained available, with no duplicate primary keys, missing mandatory values, inconsistent observation timestamps or SQLite integrity errors.

These results demonstrate that the pipeline can recover from temporary API failures, report unsuccessful executions accurately and preserve existing database records.

## SQL Analysis

SQL queries are available in `sql/week1_queries.sql`.

The queries answer three business questions:

1. How many weather records are available for each city, and what are the earliest and latest UTC observation times?
2. What was the average temperature in each city yesterday, based on the UK local calendar date?
3. What were the five windiest hours across all cities, including UTC and UK local observation timestamps?

The second query assumes that the computer's local timezone is set to UK time.

All three queries were successfully executed against the migrated `weather_hourly` table.

## Data Storage

- Raw API responses are stored as JSON files under `data/raw/`.
- Database backups are stored under `data/backups/`.
- Transformed weather records are stored in the SQLite database `weather.db`.
- Structured pipeline logs are stored under `logs/`.
- Absolute project paths ensure that runtime files are stored in their intended locations.
- Raw data, database files, backups, logs and virtual environments are excluded from Git using `.gitignore`.

## Author

Pooja Lihal

## Week 2 — Modular WeatherFlow Pipeline

WeatherFlow has been refactored into a modular Python package using a `src/` layout.

### Run the pipeline

```bash
python -m weatherflow run
```

### Run automated tests

```bash
python -m pip install -r requirements-dev.txt
python -m pytest tests/ -v
```

### Configuration

Pipeline settings are stored in `config.yaml`, including API endpoints, city coordinates, retry settings and storage paths.

### Package modules

- `config.py` — Configuration loading and validation.
- `extract.py` — API extraction, exponential backoff and raw JSON storage.
- `transform.py` — Data cleaning and standardisation.
- `load.py` — Idempotent SQLite loading.
- `pipeline.py` — ETL orchestration.
- `__main__.py` — Command-line interface and logging.

### Pipeline outputs

- Raw JSON: `data/raw/`
- SQLite database: `data/weather.db`
- Pipeline logs: `logs/pipeline.log`

### Validation

- Successful pipeline execution from the project root and its parent directory.
- 240 hourly weather records across five UK cities.
- No increase in database row count when repeating the same extraction window.
- Nine passing automated configuration and retry tests.

The original Week 1 scripts and database are retained for historical reference.

#### Task 2.2 Validation Results

Validation date: 25 November 2026.

| Validation metric | Result |
|---|---|
| Automated tests | 34 passed |
| Pipeline exit code | 0 |
| Processed records | 240 |
| Processed columns | 19 |
| Cities | 5 |
| Records per city | 48 |
| Duplicate records | 0 |
| Missing daylight values | 0 |
| Low outdoor work risk | 236 |
| Medium outdoor work risk | 4 |
| High outdoor work risk | 0 |
| Daylight records | 84 |
| Nighttime records | 156 |

#### CSV vs Parquet Comparison

The same 240-row, 19-column dataset was stored in both formats.

| File format | Size in bytes |
|---|---:|
| CSV | 44,386 |
| Parquet (Snappy compression) | 16,395 |

Parquet reduced storage size by 63.06%, saving 27,991 bytes.

Parquet also preserves column data types and supports efficient
column-level reading for analytical workloads.

The measured storage reduction applies to this particular dataset.

### Task 2.2 — Implementation Overview

The transformation layer consists of five independently
testable functions:

- flatten_payload
- standardise_columns
- add_weather_description
- add_derived_metrics
- deduplicate

Derived metrics include Fahrenheit temperature, wind speed
in metres per second, Beaufort scale, daylight status and
outdoor work risk.

Weather descriptions are mapped using the WMO reference CSV.

Processed Parquet files are stored under:

data/processed/weather_hourly/run_date=YYYY-MM-DD/

The storage module handles reference data loading and
Parquet writing separately from the pure transformations.

Metric definitions and formulas are documented in
docs/data_dictionary.md.

### Task 2.3 — Star Schema and Idempotent Load

WeatherFlow now uses a dimensional database model consisting
of three tables:

- dim_city
- dim_date
- fact_weather_hourly

Grain: one row per city, per hour, per source.

The fact table uses a composite primary key and foreign keys
to maintain uniqueness and referential integrity.

All enriched weather metrics are stored in the fact table.

The date dimension uses the Europe/London local calendar date.

Database loads use transactional upserts to prevent duplicates
and roll back all database changes if an error occurs.

The city metadata, date dimension range and schema location
are configured in config.yaml.

Database schema:

sql/schema.sql

Entity Relationship Diagram:

docs/erd.md

Analytical SQL queries:

sql/analysis_queries.sql

Run the pipeline:

```bash
python -m weatherflow run
```

Run automated tests:

```bash
python -m pytest tests/ -v
```

The original weather_hourly table is preserved for historical
reference. New records are loaded into fact_weather_hourly.

#### Task 2.3 Validation Results

Validation date: 26 November 2026.

| Validation metric | Result |
|---|---|
| Automated tests | 41/41 passed |
| Test execution time | 0.91 seconds |
| Live pipeline run 1 | 240 fact records |
| Live pipeline run 2 | 240 fact records |
| Live pipeline run 3 | 240 fact records |
| City dimension records | 5 |
| Date dimension records | 1,095 |
| Duplicate fact keys | 0 |
| Foreign key violations | 0 |
| Database integrity | ok |
| Preserved legacy records | 240 |
| Transaction rollback test | Passed |
| Separate weather sources test | Passed |
| UK local calendar date test | Passed |
| Analytical SQL queries | 5/5 passed |

All three live pipeline executions maintained identical
fact row counts, demonstrating record-count idempotency.

Atomicity was verified by forcing a constraint violation
after successful writes in a temporary database.
All preceding fact and dimension changes were rolled back.

#### Analytical Query Results

| Query | Result rows |
|---|---:|
| Record counts by city | 5 |
| Yesterday's average temperature | 5 |
| Five windiest hours | 5 |
| Weekday versus weekend wind speed | 5 |
| Outdoor work risk by city and date | 10 |

The observation window covers 25-26 November 2026.

Query 4 currently returns weekday observations only.
Weekend comparisons will become available when historical
data is loaded during Task 2.6.

### Task 2.4 — Data Quality Checks and Quarantine

WeatherFlow includes a configurable data quality validation
gate between transformation and database loading.

Eight validation checks cover five data quality dimensions:

- Completeness
- Validity
- Uniqueness
- Timeliness
- Consistency

| Check | Severity |
|---|---|
| Mandatory fields | Quarantine |
| Temperature range | Quarantine |
| Humidity range | Quarantine |
| Non-negative precipitation and wind speed | Quarantine |
| Duplicate observation keys | Fail |
| Expected hourly coverage | Fail |
| Observation freshness | Warn |
| Feels-like temperature consistency | Warn |

Thresholds are defined in config.yaml under data_quality.

Invalid rows are written to partitioned Parquet files under:

data/quarantine/run_date=YYYY-MM-DD/

Each quarantined row contains a dq_failure_reason field.

Blocking checks raise DataQualityError and prevent the
database load.

Warning checks are recorded without blocking valid data.

Hourly coverage is evaluated before quarantine so that
invalid measurements can be isolated without automatically
causing a missing-hour failure.

Duplicate observations are retained during transformation
until the uniqueness validation has been performed.

Only validated records reach processed Parquet storage
and the analytical database.

Data quality reports are generated under:

docs/dq_reports/

Reports include check results, severity, affected record
counts, quarantined records and loaded records.

Generated reports are excluded from Git.

The timeliness check applies to incremental runs and
ignores future forecast observations. Incremental extraction
will be introduced in Task 2.6.

Run the pipeline:

```bash
python -m weatherflow run
```

Run the automated tests:

```bash
python -m pytest tests/ -v
```

The automated tests include deliberately invalid temperatures,
duplicate observations, missing hourly records, freshness
warnings and extraction failures.

#### Task 2.4 Validation Results

Validation date: 26 November 2026.

| Validation metric | Result |
|---|---|
| Automated tests | 56/56 passed |
| Test execution time | 1.34 seconds |
| Pipeline exit code | 0 |
| Input records | 240 |
| Valid records | 240 |
| Quarantined records | 0 |
| Loaded records | 240 |
| Valid record rate | 100% |
| Applicable DQ checks passed | 8 |
| DQ checks skipped | 1 |
| Failed DQ checks | 0 |
| Processed dataset | 240 rows, 20 columns |
| Duplicate observation keys | 0 |
| Foreign key violations | 0 |
| Database integrity | ok |

#### Bad Data Injection Results

| Scenario | Input | Quarantined | Loaded | Exit code |
|---|---:|---:|---:|---:|
| Invalid 99-degree temperature | 24 | 1 | 23 | 0 |
| Duplicate and invalid temperature | 25 | 1 | 0 | 1 |

Both scenarios successfully generated data quality reports.

The duplicate test confirmed that the entire database load
was blocked before any invalid batch records were loaded.

The freshness check was skipped during the live full-window
run but successfully verified through automated tests.

Generated DQ reports and quarantine files are excluded
from Git.

### Task 2.5 — Testing with Pytest

WeatherFlow includes automated unit and integration tests
covering configuration, extraction, transformation,
data quality validation, storage and database loading.

Shared test fixtures are defined in tests/conftest.py.

The genuine Open-Meteo London response fixture is stored at:

tests/fixtures/open_meteo_london.json

The fixture contains six hourly observations extracted
from the real API response collected on 26 November 2026.

External API requests and retry delays are mocked.
An automatic pytest fixture prevents accidental real
HTTP requests through the Requests library.

Integration tests use temporary databases and directories
to avoid modifying operational weather data.

#### Running Tests and Measuring Coverage

```bash
python -m pytest tests/ -v
```

Coverage command:

```bash
python -m pytest tests/ --cov=src --cov-report=term-missing --cov-fail-under=70
```

#### Task 2.5 Validation Results

Validation date: 26 November 2026.

| Validation metric | Result |
|---|---|
| Automated tests | 62/62 passed |
| Failed tests | 0 |
| Test execution time | 1.88 seconds |
| Total executable statements | 469 |
| Covered statements | 435 |
| Missed statements | 34 |
| Overall statement coverage | 92.75% |
| Required minimum coverage | 70% |
| Test and coverage exit code | 0 |
| Real API response fixture | 6 hourly observations |
| Real HTTP requests through Requests | Blocked |
| Real-response integration test | Passed |

#### Coverage Output

```text
Name                              Stmts   Miss  Cover
-----------------------------------------------------
src/weatherflow/__init__.py           2      0   100%
src/weatherflow/__main__.py          23     23     0%
src/weatherflow/config.py            34      6    82%
src/weatherflow/dq_reporting.py      37      0   100%
src/weatherflow/extract.py           60      0   100%
src/weatherflow/load.py              72      2    97%
src/weatherflow/pipeline.py          70      2    97%
src/weatherflow/storage.py           20      0   100%
src/weatherflow/transform.py         55      1    98%
src/weatherflow/validate.py          96      0   100%
-----------------------------------------------------
TOTAL                               469     34    93%
```

Required test coverage of 70% reached.
Total coverage: 92.75%.

The displayed TOTAL percentage is rounded to 93%.

#### Real-Response Database Integration Test

| Load | Fact records |
|---|---:|
| First load | 6 |
| Second load | 6 |
| Duplicate fact keys | 0 |

The integration test demonstrated idempotent loading
using a genuine six-hour weather response.

#### Known Coverage Limitations

The command-line entry point in __main__.py is not directly
covered by the current automated test suite.

The overall statement coverage exceeds the programme
requirement by 22.75 percentage points.

Coverage will be measured again after implementing
historical backfill and incremental extraction in Task 2.6.

#### Offline Testing Verification

The complete automated test suite was executed with
the internet connection disconnected.

All 62 tests passed with 92.75% source code coverage,
demonstrating that the automated tests do not depend
on access to the external weather API.

### Task 2.6 — Backfill and Incremental Loading

WeatherFlow supports historical weather backfills and
watermark-based incremental forecast extraction.

#### Historical Backfill

Load thirty days of historical weather data:

```bash
python -m weatherflow backfill --days 30
```

The default end date is five days before the current
UTC date to accommodate historical data availability.

Explicit historical dates can also be requested:

```bash
python -m weatherflow backfill --start-date 2026-10-23 --end-date 2026-11-21
```

Historical requests are divided into seven-day,
non-overlapping chunks for each configured city.

Raw JSON responses are retained for reproducibility
and future historical reprocessing.

Historical facts use the source open_meteo_archive.

#### Incremental Forecast Loading

```bash
python -m weatherflow run
```

The latest loaded non-future observation is used as
the high-water mark for each city and source.

A configurable two-hour overlap allows late
corrections to be incorporated through database upserts.

Future forecast hours are refreshed during every run.

Cities without an existing forecast watermark use
the configured one-day historical fallback.

Forecast facts use the source open_meteo_forecast.

The original full-window mode remains available:

```bash
python -m weatherflow run --full
```

#### Shared Processing Architecture

Historical and forecast extraction use shared API retry logic.

Both modes reuse the same transformation, validation,
quarantine, processed storage and transactional database
loading functions.

Expected hourly coverage is calculated from planned
request windows rather than received response timestamps.

Records outside the requested observation window
trigger a blocking data quality failure.

Incremental forecast runs evaluate observation freshness.

Historical backfills skip the incremental freshness check.

New and updated fact keys are counted and logged
before and after successful database loading.

Historical and forecast records remain distinguishable
through the composite fact primary key:

city_id, observed_at_utc, source

#### Automated Testing

```bash
python -m pytest tests/ --cov=src --cov-report=term-missing --cov-fail-under=70
```

Tests cover historical date calculations, seven-day
chunking, watermark isolation, exclusion of future
forecast hours, incremental overlap, fallback behaviour,
API request parameters, archive idempotency and
blocking extraction failures.

#### Known Limitations

Historical availability depends on the external API.

New-versus-updated counts assume one pipeline writer
at a time.

The archive availability lag may leave a gap between
historical and forecast records.

Generated raw files, processed data, quarantine records,
databases, coverage files and logs are excluded from Git.

#### Task 2.6 — Measured Acceptance Results

Validation date: 26 November 2026.

##### Automated Testing

| Metric | Result |
|---|---|
| Automated tests | 73/73 passed |
| Existing tests retained | 62 |
| New tests | 11 |
| Execution time | 2.43 seconds |
| Total executable statements | 644 |
| Covered statements | 596 |
| Missed statements | 48 |
| Overall statement coverage | 92.55% |
| Required minimum coverage | 70% |
| Watermark module coverage | 94% |
| Pipeline module coverage | 99% |

Coverage output:

```text
TOTAL                               644     48    93%
Required test coverage of 70% reached.
Total coverage: 92.55%
73 passed in 2.43s
```

##### Historical Backfill Results

| Metric | Result |
|---|---|
| Historical start date | 2026-10-23 |
| Historical end date | 2026-11-21 |
| Historical days | 30 |
| Configured cities | 5 |
| Chunks per city | 5 |
| Successful requests per run | 25 |
| Failed requests per run | 0 |
| Expected archive records | 3600 |
| Actual archive records | 3600 |
| Valid record rate | 100% |
| Quarantined records | 0 |

Each city contained exactly 720 hourly observations.

##### Historical Idempotency

| Metric | First run | Second run |
|---|---:|---:|
| Input records | 3600 | 3600 |
| New archive records | 3600 | 0 |
| Updated archive records | 0 | 3600 |
| Archive fact records | 3600 | 3600 |
| Forecast fact records | 240 | 240 |
| Total fact records | 3840 | 3840 |
| Duplicate keys | 0 | 0 |
| Foreign key violations | 0 | 0 |

The database snapshot comparison returned exit code 0.

Both historical snapshots were identical.

Database integrity: ok.

##### Incremental Loading Results

| Metric | First run | Second run |
|---|---:|---:|
| Watermark UTC | 2026-11-26 23:00 | 2026-11-26 23:00 |
| Request start UTC | 2026-11-26 21:00 | 2026-11-26 21:00 |
| Request end UTC | 2026-11-26 23:00 | 2026-11-26 23:00 |
| Overlap hours | 2 | 2 |
| Input records | 15 | 15 |
| Valid records | 15 | 15 |
| Quarantined records | 0 | 0 |
| New records | 0 | 0 |
| Updated records | 15 | 15 |
| Freshness check | PASS | PASS |

The demonstrated incremental request retrieved 15
records instead of the original 240-record full window.

This represents a 93.75% reduction in extracted records
for the demonstrated request interval.

The reduction varies with the watermark and forecast horizon.

Historical and incremental loads successfully reused the
same transformation, validation and loading functions.

##### Peer Code Review

Technical acceptance criteria have been satisfied.

Peer-review feedback was subsequently received from
@potamv01 after the original PR was merged.
The requested backfill and CLI fixes remain deferred.
A reviewed follow-up PR is still outstanding.

## Week 3: PostgreSQL warehouse

WeatherFlow supports a PostgreSQL 18 dimensional warehouse
running in Docker Compose.

### Start the warehouse

Copy .env.example to .env if it does not already exist.
Replace the example password with a strong, URL-safe password
and update DATABASE_URL to match.

Never commit .env.

    docker compose up -d --wait warehouse
    docker compose ps

Connection addresses:

- From the host: localhost:5433
- From another container: warehouse:5432

The named volume preserves the database when the warehouse
container is recreated.

Do not use docker compose down -v unless you intentionally
want to delete the warehouse data.

### Pipeline execution with Docker

Docker Desktop must be running.

If .env does not exist, create it from the template:

    cp .env.example .env

Replace the example database password with a strong,
URL-safe password and update DATABASE_URL to match.
Never commit .env.

Build and start the services:

    docker compose build pipeline
    docker compose up -d --wait warehouse

Run the pipeline:

    docker compose run --rm pipeline run

Load seven days of historical data:

    docker compose run --rm pipeline backfill --days 7

The pipeline connects to PostgreSQL at warehouse:5432
inside the Compose network.

From the host, PostgreSQL is available at localhost:5433.

The pipeline runs as a non-root user with UID 1000.
Generated files are retained in these mounted directories:

- data/raw/
- data/processed/
- data/quarantine/
- logs/
- docs/dq_reports/

Normal Docker execution does not require a local Python
virtual environment or the temporary wfdev helper.

### Troubleshooting directory permissions

Existing directories created by a root-based development
container may not be writable by the non-root pipeline.

If a PermissionError occurs, inspect the affected directory
ownership and correct only the generated directories as needed.

For the existing raw, processed and quarantine directories:

    docker compose run --rm -T --no-deps --user 0:0 --entrypoint sh pipeline -c 'find /app/data/raw /app/data/processed /app/data/quarantine -type d -exec chown 1000:1000 {} +'

Do not permanently run the pipeline as root.
On Linux, bind-mounted directories must allow writes
by the container user.

### Verified Task 3.3 results

- Fresh-clone Docker build passed.
- Non-root execution verified.
- Image secret exclusion verified.
- 76 regression tests passed.
- Overall coverage: 91.70%.
- Two containerised runs retained 3840 fact records.
- Invalid date range returned exit code 1.

The WeatherAPI missing-key acceptance test was
subsequently completed during Task 3.1.

Additional documentation:

- [Task 3.3 acceptance evidence](docs/task_3_3_acceptance.md)
- [ADR 0002: Containerise the pipeline](docs/adr/0002-containerise-pipeline.md)

### PostgreSQL analytical queries

    docker compose exec -T warehouse psql \
    -U weatherflow -d weatherflow \
    -v ON_ERROR_STOP=1 \
    -f - < sql/analysis_queries.sql

### Verified Task 3.2 results

- 76 automated tests passed.
- Overall test coverage: 91.69%.
- Historical archive records: 3,600.
- Forecast records: 240.
- Total fact records: 3,840.
- Three consecutive live runs retained identical fact counts.
- Atomic rollback and persistent storage verified.
- Five analytical queries executed successfully.

Additional documentation:

- [Task 3.2 acceptance evidence](docs/task_3_2_acceptance.md)
- [ADR 0001: PostgreSQL warehouse](docs/adr/0001-postgresql-warehouse.md)
- [PostgreSQL schema](sql/schema_postgres.sql)

## Week 3: WeatherFlow dashboard and alerts

### Start the dashboard

    docker compose build dashboard
    docker compose up -d dashboard

Open http://localhost:8501 in a browser.

The dashboard reads PostgreSQL and displays outdoor work
risk, temperature and wind trends, source comparisons,
forecast freshness and data quality summaries.

Missing observations are explicitly identified.

### Generate risk alerts

    docker compose run --rm pipeline alerts

Alerts are stored in PostgreSQL and written to the
application log. Unique city-hour keys prevent repeated
notifications.

The database-and-log fallback requires programme agreement.

### Stop the dashboard

    docker compose stop dashboard

This does not remove PostgreSQL warehouse data.

### Verified results

- 79 automated tests passed.
- Overall coverage: 89.99%.
- Alert module coverage: 78%.
- Dashboard HTTP health check passed.
- Five cities and 3840 warehouse records displayed.
- End-to-end alert generation and deduplication passed.

### Subsequent integration

The following items were subsequently implemented:

- WeatherAPI source comparison: Task 3.1.
- Airflow failure notifications: Task 3.4.
- Week 3 reflection.

Additional documentation:

- [Task 3.6 acceptance evidence](docs/task_3_6_acceptance.md)
- [ADR 0003: Alert delivery](docs/adr/0003-alert-delivery-and-deduplication.md)

## Week 3: Airflow orchestration

WeatherFlow uses Apache Airflow 3.4.0 to schedule
hourly weather ingestion and risk alert generation.

### Initial setup

Start the existing WeatherFlow warehouse:

    docker compose up -d --wait warehouse

Create the Airflow runtime directories:

    mkdir -p orchestration/dags orchestration/logs orchestration/plugins orchestration/config

Generate the local Airflow environment if it does
not already exist:

    python orchestration/setup_env.py

Define the Airflow Compose helper in Git Bash:

    af() {
        docker compose \
        -p weatherflow-airflow \
        --project-directory orchestration \
        --env-file orchestration/.env \
        -f orchestration/docker-compose.yaml \
        "$@"
    }

Build and initialise Airflow:

    af build airflow-worker
    af up -d --no-build airflow-init
    af wait airflow-init

Start the services:

    af up -d --no-build
    af ps

Open http://localhost:8080 in a browser.

The generated administrator credentials are stored
privately in orchestration/.env.

Enable weatherflow_hourly to activate hourly scheduling.

### Failure handling

Tasks retry twice with five-minute delays.

Final failures generate a PostgreSQL alert and an
application log message.

The weatherflow_failure_demo DAG is intended only for
controlled testing and should remain paused otherwise.

### Stop Airflow

    af stop

This stops Airflow without deleting warehouse records
or Airflow metadata volumes.

### Documentation

- [Task 3.4 acceptance evidence](docs/task_3_4_acceptance.md)
- [ADR 0004: Airflow orchestration](docs/adr/0004-airflow-orchestration.md)

## Dual-source weather ingestion

WeatherFlow supports Open-Meteo and WeatherAPI.

Configure WEATHERAPI_KEY in your local .env file.
Never commit the actual credential.

Run both providers:

~~~bash
docker compose run --rm pipeline run
~~~

Run a single provider:

~~~bash
docker compose run --rm pipeline run --source open_meteo
docker compose run --rm pipeline run --source weatherapi
~~~

The default source selection is all.

Historical backfills continue to use Open-Meteo.

Cross-source temperature disagreements above the
configured 3 C threshold generate non-blocking
data quality warnings.

Both provider forecasts are retained in PostgreSQL.

The hourly Airflow DAG executes:

run_open_meteo -> run_weatherapi -> check_risk_alerts

For an existing Airflow installation, synchronise
WEATHERAPI_KEY from the project .env into orchestration/.env
without regenerating other credentials. Rebuild and
recreate the Airflow application containers before
resuming the DAG.

See:
- [Task 3.1 acceptance](docs/task_3_1_acceptance.md)
- [ADR 0005](docs/adr/0005-weatherapi-and-source-comparison.md)

## Week 3 final acceptance evidence

- [Week 3 deliverables audit](docs/week3_deliverables_audit.md)
- [Week 3 reflection](docs/reflections/week_3.md)
- [Skills tracker](docs/skills_tracker.md)
- [Final successful CI](docs/screenshots/ci-weatherapi-main-success.png)
- [Clean-clone first run](docs/screenshots/week3-clean-clone-first-run.png)
- [Clean-clone second run](docs/screenshots/week3-clean-clone-second-run.png)
- [Clean-clone dashboard](docs/screenshots/week3-clean-clone-dashboard.png)

The final clean-clone test loaded 840 historical
records and 480 forecast records.

Both dual-source executions maintained 1320 fact
records with zero duplicate key groups.

The dashboard health check and final merged
GitHub Actions workflow passed.

Remaining acceptance limitations are documented
in the Week 3 deliverables audit.

### Final hourly scheduling and CI evidence

Three consecutive scheduled dual-source Airflow runs
succeeded at 19:00, 20:00 and 21:00 UTC on
28 November 2026.

All nine task executions succeeded.

Final documentation Pull Request 17 was merged,
and CI run 16 passed on merge commit 1d8853b.

- [Airflow scheduling evidence](docs/screenshots/airflow-three-consecutive-successful-runs.png)
- [Final CI evidence](docs/screenshots/ci-week3-final-main-success.png)
- [Final Week 3 audit](docs/week3_deliverables_audit.md)

</details>
