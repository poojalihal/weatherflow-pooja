"""WeatherAPI rolling forecasts and cross-source DQ."""

import logging
import sqlite3
from contextlib import closing

import pandas as pd
import requests

from .extract import fetch_weatherapi, save_raw
from .validate import CheckResult

logger = logging.getLogger(__name__)
WEATHERAPI_SOURCE = "weatherapi_forecast"


def extract_weatherapi(config, run_time, key):
    """Request today's and tomorrow's local forecast; retain raw responses."""
    days = config["weatherapi"]["forecast_days"]
    if type(days) is not int or not 1 <= days <= 3:
        raise ValueError("WeatherAPI forecast_days must be between 1 and 3")
    start = pd.Timestamp(run_time).tz_convert("Europe/London").normalize()
    end = start + pd.DateOffset(days=days)
    hours = pd.date_range(
        start.tz_convert("UTC"), end.tz_convert("UTC"),
        freq="h", inclusive="left",
    )
    expected = {city["name"]: hours for city in config["cities"]}
    raw, failed = [], []
    for city in config["cities"]:
        name = city["name"]
        try:
            payload = fetch_weatherapi(city, config, key)
        except requests.RequestException as error:
            # fetch_weatherapi emits only sanitised errors.
            logger.error("%s: %s", name, error)
            failed.append(name)
            continue
        path = save_raw(
            f"{name}_weatherapi_forecast", payload,
            config["paths"]["raw_dir"],
        )
        raw.append((name, payload))
        logger.info("%s: WeatherAPI response saved to %s", name, path)
    return raw, failed, expected


def compare_temperatures(incoming, counterpart, threshold):
    """Pure warning check on matching city and UTC-hour keys."""
    columns = ["city", "observed_at_utc", "temperature_c"]
    left = incoming[columns].copy()
    right = counterpart[columns].copy()
    for frame in (left, right):
        frame["observed_at_utc"] = pd.to_datetime(
            frame["observed_at_utc"], utc=True, errors="coerce"
        )
    matched = left.merge(
        right, on=["city", "observed_at_utc"],
        suffixes=("_new", "_other"), validate="one_to_one",
    ).dropna(subset=["temperature_c_new", "temperature_c_other"])
    if matched.empty:
        return CheckResult(
            "cross_source_temperature", "consistency", "warn", True, 0,
            f"Threshold: {threshold:g} C; no matching source observations",
            skipped=True,
        )
    difference = (
        matched["temperature_c_new"] - matched["temperature_c_other"]
    ).abs()
    affected = int(difference.gt(threshold).sum())
    worst = matched.loc[difference.idxmax(), "city"]
    return CheckResult(
        "cross_source_temperature", "consistency", "warn",
        affected == 0, affected,
        f"Threshold: {threshold:g} C; matched city-hours: {len(matched)}; "
        f"above threshold: {affected}; worst city: {worst}; "
        f"maximum difference: {difference.max():.2f} C",
    )


def read_counterpart(config, incoming):
    """Read Open-Meteo facts for the WeatherAPI observation range."""
    columns = ["city", "observed_at_utc", "temperature_c"]
    empty = pd.DataFrame(columns=columns)
    if incoming.empty:
        return empty
    start = pd.Timestamp(incoming["observed_at_utc"].min()).tz_convert("UTC")
    end = pd.Timestamp(incoming["observed_at_utc"].max()).tz_convert("UTC")
    query = """
        SELECT c.city_name, f.observed_at_utc, f.temperature_c
        FROM fact_weather_hourly f
        JOIN dim_city c ON c.city_id = f.city_id
        WHERE f.source = {p}
          AND f.observed_at_utc BETWEEN {p} AND {p}
    """
    if config.get("database_backend") == "postgres":
        from .postgres import connect_postgres
        with connect_postgres() as conn:
            if conn.execute(
                "SELECT to_regclass('fact_weather_hourly')"
            ).fetchone()[0] is None:
                return empty
            rows = conn.execute(
                query.format(p="%s"),
                ("open_meteo_forecast", start.to_pydatetime(), end.to_pydatetime()),
            ).fetchall()
    else:
        path = config["paths"]["database"]
        if not path.is_file():
            return empty
        with closing(sqlite3.connect(path)) as conn:
            if conn.execute(
                "SELECT 1 FROM sqlite_master WHERE type='table' "
                "AND name='fact_weather_hourly'"
            ).fetchone() is None:
                return empty
            rows = conn.execute(
                query.format(p="?"),
                ("open_meteo_forecast", start.isoformat(timespec="seconds"),
                 end.isoformat(timespec="seconds")),
            ).fetchall()
    return pd.DataFrame(rows, columns=columns)


def cross_source_check(config, incoming):
    """Compare valid WeatherAPI observations against loaded Open-Meteo facts."""
    threshold = float(config["data_quality"]["cross_source_max_difference_c"])
    return compare_temperatures(
        incoming, read_counterpart(config, incoming), threshold
    )
