"""Extract weather data and save raw API responses."""

import json
import logging
import time
from datetime import datetime, timezone
from pathlib import Path

import requests

logger = logging.getLogger(__name__)


def fetch_city(city: dict, api: dict) -> dict:
    """Fetch weather data with retries for transient request failures."""
    params = {
        "latitude": city["latitude"],
        "longitude": city["longitude"],
        "hourly": ",".join(api["hourly_variables"]),
        "past_days": api["past_days"],
        "forecast_days": api["forecast_days"],
        "timezone": api["timezone"],
    }

    return _request_json(
        api["forecast_url"],
        params,
        api,
        city["name"],
    )


def _request_json(
    url: str,
    params: dict,
    api: dict,
    city_name: str,
    *,
    secret: str | None = None,
) -> dict:
    """Request JSON with bounded retries; never expose secret-bearing URLs."""
    max_retries = api["max_retries"]

    for attempt in range(max_retries + 1):
        try:
            if secret is None:
                response = requests.get(
                    url,
                    params=params,
                    timeout=api["timeout_seconds"],
                )
                response.raise_for_status()
                return response.json()

            # The CLI runs requests serially. Suppress HTTP debug output
            # while a credential-bearing URL is in use.
            previous_disable = logging.root.manager.disable
            logging.disable(logging.CRITICAL)
            try:
                response = requests.get(
                    url,
                    params=params,
                    timeout=api["timeout_seconds"],
                    allow_redirects=False,
                )
                status = response.status_code
                if not 200 <= status < 300:
                    raise requests.HTTPError(
                        f"HTTP {status}", response=response
                    )
                payload = response.json()
                if not isinstance(payload, dict) or secret in json.dumps(
                    payload, ensure_ascii=False
                ):
                    raise ValueError("Unsafe or unexpected response")
                return payload
            finally:
                logging.disable(previous_disable)

        except requests.HTTPError as error:
            status = (
                error.response.status_code
                if error.response is not None
                else None
            )
            if secret is not None:
                safe_error = requests.RequestException(
                    f"WeatherAPI HTTP {status}"
                )
                if status is None or not 500 <= status < 600:
                    raise safe_error from None
                last_error = safe_error
            else:
                if status is None or not 500 <= status < 600:
                    raise
                last_error = error

        except requests.Timeout as error:
            last_error = (
                requests.RequestException("WeatherAPI request timed out")
                if secret is not None else error
            )

        except requests.ConnectionError as error:
            if secret is not None:
                # WeatherAPI retries only timeouts and HTTP 5xx.
                raise requests.RequestException(
                    "WeatherAPI connection failed"
                ) from None
            last_error = error

        except (requests.RequestException, ValueError):
            if secret is not None:
                raise requests.RequestException(
                    "WeatherAPI returned an invalid or unsafe response"
                ) from None
            raise

        if attempt < max_retries:
            wait = 2 ** attempt
            logger.warning(
                "%s: request attempt %s failed (%s); retrying in %s seconds",
                city_name,
                attempt + 1,
                last_error,
                wait,
            )
            time.sleep(wait)

    raise last_error from None


def fetch_weatherapi(city: dict, config: dict, key: str) -> dict:
    """Request the configured rolling forecast without logging credentials."""
    if not key or not key.strip():
        raise ValueError("WEATHERAPI_KEY is missing")
    settings = config["weatherapi"]
    return _request_json(
        settings["forecast_url"],
        {
            "key": key.strip(),
            "q": f'{city["latitude"]},{city["longitude"]}',
            "days": settings["forecast_days"],
            "aqi": "no",
            "alerts": "no",
        },
        config["api"],
        city["name"],
        secret=key.strip(),
    )


def fetch_window(
    city: dict,
    api: dict,
    start,
    end,
    *,
    archive: bool = False,
) -> dict:
    """Fetch an explicit inclusive UTC observation window."""

    params = {
        "latitude": city["latitude"],
        "longitude": city["longitude"],
        "hourly": ",".join(api["hourly_variables"]),
        "timezone": "UTC",
    }

    if archive:
        url = api["archive_url"]

        params.update({
            "start_date": start.strftime("%Y-%m-%d"),
            "end_date": end.strftime("%Y-%m-%d"),
        })

    else:
        url = api["forecast_url"]

        params.update({
            "start_hour": start.strftime("%Y-%m-%dT%H:%M"),
            "end_hour": end.strftime("%Y-%m-%dT%H:%M"),
        })

    return _request_json(
        url,
        params,
        api,
        city["name"],
    )


def save_raw(city_name: str, payload: dict, raw_dir: Path) -> Path:
    """Save the complete API response without overwriting existing files."""
    now = datetime.now(timezone.utc)

    date_folder = now.strftime("%Y-%m-%d")
    timestamp = now.strftime("%Y%m%dT%H%M%S")

    output_folder = raw_dir / date_folder
    output_folder.mkdir(parents=True, exist_ok=True)

    output_file = output_folder / f"{city_name.lower()}_{timestamp}.json"

    counter = 1

    while output_file.exists():
        output_file = output_folder / (
            f"{city_name.lower()}_{timestamp}_{counter}.json"
        )
        counter += 1

    with output_file.open("w", encoding="utf-8") as file:
        json.dump(payload, file, indent=2)

    return output_file


def extract(config: dict) -> tuple[list[tuple[str, dict]], list[str]]:
    """Extract weather data and return successful and failed cities."""
    results = []
    failed = []

    for city in config["cities"]:
        city_name = city["name"]

        try:
            logger.info("Fetching weather for %s...", city_name)
            payload = fetch_city(city, config["api"])

        except requests.RequestException as error:
            logger.error("%s: extraction failed: %s", city_name, error)
            failed.append(city_name)
            logger.warning("Continuing with the next city...")
            continue

        saved_file = save_raw(
            city_name,
            payload,
            config["paths"]["raw_dir"],
        )

        hourly_records = len(payload["hourly"]["time"])

        results.append((city_name, payload))

        logger.info(
            "Success: %s - %s hourly records saved to %s",
            city_name,
            hourly_records,
            saved_file,
        )

    logger.info(
        "Extraction summary: %s successful, %s failed",
        len(results),
        len(failed),
    )

    return results, failed
