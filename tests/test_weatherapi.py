"""WeatherAPI adapter, secure requests and cross-source tests."""

import json
import logging
from copy import deepcopy
from pathlib import Path
from unittest.mock import Mock

import pandas as pd
import pytest
import requests

from weatherflow.config import load_config
from weatherflow.extract import fetch_weatherapi
from weatherflow.pipeline import run
from weatherflow.storage import load_weatherapi_codes
from weatherflow.transform import normalise_weatherapi, transform
from weatherflow.weatherapi import compare_temperatures


def test_weatherapi_fixture():
    path = Path(__file__).parent / "fixtures/weatherapi_london.json"
    payload = json.loads(path.read_text(encoding="utf-8"))
    original = deepcopy(payload)
    frame = normalise_weatherapi(payload, "London")
    assert payload == original
    assert len(frame) == 6
    first = payload["forecast"]["forecastday"][0]["hour"][0]
    assert frame.iloc[0]["observed_at_utc"] == pd.to_datetime(
        first["time_epoch"], unit="s", utc=True
    )
    assert frame.iloc[0]["temperature_c"] == first["temp_c"]
    assert frame.iloc[0]["wind_speed_kmh"] == first["wind_kph"]
    assert frame.iloc[0]["weather_code"] == first["condition"]["code"]
    assert bool(frame.iloc[0]["is_daylight"]) == bool(first["is_day"])
    output = transform(
        [("London", payload)], load_weatherapi_codes(),
        "2026-11-28T00:00:00+00:00",
        normaliser=normalise_weatherapi,
    )
    assert len(output) == 6
    assert not output["weather_category"].eq("unknown").any()


@pytest.mark.parametrize("status", [401, 403, 429, 302])
def test_auth_errors_do_not_retry(monkeypatch, caplog, status):
    config = load_config()
    key = "fake-private-test-key"
    response = Mock(status_code=status)
    request = Mock(return_value=response)
    monkeypatch.setattr("weatherflow.extract.requests.get", request)
    sleep = Mock()
    monkeypatch.setattr("weatherflow.extract.time.sleep", sleep)
    with pytest.raises(requests.RequestException) as error:
        fetch_weatherapi(config["cities"][0], config, key)
    assert key not in str(error.value)
    assert key not in caplog.text
    assert request.call_count == 1
    sleep.assert_not_called()


def test_transient_retry_and_no_key_in_logs(monkeypatch, caplog):
    config = load_config()
    key = "fake-private-test-key"
    config["api"]["max_retries"] = 2
    good = Mock(status_code=200)
    good.json.return_value = {"forecast": {}}

    def debug_request(*args, **kwargs):
        logging.getLogger("urllib3.connectionpool").debug("URL key=%s", key)
        return good

    request = Mock(side_effect=[
        requests.Timeout("https://example.invalid/?key=" + key),
        Mock(status_code=503),
        good,
    ])
    monkeypatch.setattr("weatherflow.extract.requests.get", request)
    monkeypatch.setattr("weatherflow.extract.time.sleep", Mock())
    with caplog.at_level(logging.DEBUG):
        assert fetch_weatherapi(config["cities"][0], config, key) == {"forecast": {}}
        monkeypatch.setattr("weatherflow.extract.requests.get", debug_request)
        fetch_weatherapi(config["cities"][0], config, key)
    assert request.call_count == 3
    assert key not in caplog.text


def test_missing_key_fails_before_any_request(monkeypatch, caplog):
    monkeypatch.delenv("WEATHERAPI_KEY", raising=False)
    request = Mock(side_effect=AssertionError("Network must not be used"))
    monkeypatch.setattr("weatherflow.extract.requests.get", request)
    assert run(load_config(), source="all") == 1
    assert run(load_config(), source="weatherapi") == 1
    request.assert_not_called()
    assert "WEATHERAPI_KEY is missing" in caplog.text


def test_response_containing_key_is_rejected(monkeypatch):
    config = load_config()
    key = "fake-private-test-key"
    response = Mock(status_code=200)
    response.json.return_value = {"echo": key}
    monkeypatch.setattr("weatherflow.extract.requests.get", Mock(return_value=response))
    with pytest.raises(requests.RequestException) as error:
        fetch_weatherapi(config["cities"][0], config, key)
    assert key not in str(error.value)


def test_cross_source_threshold():
    incoming = pd.DataFrame({
        "city": ["London", "Cardiff", "Edinburgh"],
        "observed_at_utc": ["2026-11-28T12:00:00Z"] * 3,
        "temperature_c": [8.0, 5.0, 7.0],
    })
    other = incoming.iloc[:2].copy()
    other["temperature_c"] = [5.0, 0.0]
    result = compare_temperatures(incoming, other, 3.0)
    assert result.severity == "warn"
    assert not result.passed
    assert result.failed_rows == 1
    assert "Cardiff" in result.details
    assert "matched city-hours: 2" in result.details
    assert compare_temperatures(incoming, other.iloc[:0], 3).skipped
