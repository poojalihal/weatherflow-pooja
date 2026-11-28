# ADR 0005: WeatherAPI Integration and Source Comparison

Date: 2026-11-28

Status: Accepted

## Context

WeatherFlow previously depended on Open-Meteo as its
only weather provider. A second provider improves
source diversity and enables consistency checks.

WeatherAPI requires an API key and uses a different
response structure and weather condition code system.

## Decision

Integrate WeatherAPI into the existing shared
extract, transform, validate and load architecture.

Store WEATHERAPI_KEY in ignored environment files.
Commit only placeholder configuration in .env.example.

Use provider-specific pure normalisers and reference
CSV files while preserving the shared canonical
weather schema and derived metrics.

Use time_epoch to convert WeatherAPI timestamps to UTC.

Retain the original provider weather codes and map
them to the existing weather categories.

Store both providers in fact_weather_hourly using
city_id, observed_at_utc and source as the primary key.

Compare temperatures for matching cities and UTC
hours. A difference greater than the configured
3 C threshold generates a non-blocking DQ warning.

Retain both forecasts rather than silently choosing
one or averaging conflicting temperatures.

For outdoor work risk, use the highest available
risk classification as a conservative decision.

Run Open-Meteo before WeatherAPI in Airflow so that
cross-source validation can use refreshed observations.
Run risk alerts after both ingestion tasks succeed.

Use Open-Meteo for historical backfills.
WeatherAPI refreshes a rolling two-day forecast window
compatible with the intended free-plan usage.

## Alternatives considered

- Maintain a separate pipeline for each provider.
- Replace Open-Meteo with WeatherAPI.
- Average temperatures from both providers.
- Hard-code the WeatherAPI key in configuration.
- Run both Airflow ingestion tasks independently.

These alternatives were rejected because they increase
duplication, conceal disagreements, introduce security
risks or complicate cross-source validation.

## Evidence

The genuine London fixture returned the locality
Strand with timezone Europe/London.

Provider local timestamp:
2026-11-28 00:00

Converted UTC timestamp:
2026-11-28T00:00:00+00:00

Timestamp conversion was verified successfully.

The first live dual-source load inserted 240 WeatherAPI
records and increased warehouse facts from 3840 to 4080.

The second execution inserted zero new records and
updated 240 WeatherAPI and 40 Open-Meteo records.

The total remained 4080 with zero duplicate key groups.

Cross-source validation compared 120 city-hour pairs.
The maximum temperature difference was 2.10 C.
Cardiff was reported as the worst city, with Manchester
sharing the same maximum at the reported precision.
No observations exceeded the 3 C threshold.

The final Airflow DAG version v2 completed its scheduled
19:00 UTC execution on 28 November 2026 successfully.
All three tasks succeeded within 11 seconds.

## Consequences

Good:
- Reduced dependence on one weather provider.
- Shared transformation and validation functionality.
- Transparent source disagreement reporting.
- Idempotent loading with source-specific primary keys.
- Credentials excluded from source code and Git.
- Automated ingestion of both providers.

Limitations:
- Different forecast horizons reduce matching coverage.
- WeatherAPI historical backfill is not implemented.
- Sequential ingestion means a provider failure can
  prevent downstream tasks from executing.
- The two source loads are separate transactions.
- API availability and subscription limits remain
  external dependencies.
- Local Airflow execution requires Docker to remain
  available.
- Continuous uninterrupted scheduling has not yet
  been fully demonstrated.
