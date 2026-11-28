"""Generate local Airflow runtime configuration securely."""

import argparse
import base64
import secrets
from pathlib import Path
from urllib.parse import urlsplit, urlunsplit

from dotenv import dotenv_values, set_key


ROOT = Path(__file__).resolve().parents[1]

parser = argparse.ArgumentParser()

parser.add_argument(
    "--network",
    default=f"{ROOT.name}_default",
)

args = parser.parse_args()

target = ROOT / "orchestration" / ".env"

if target.exists():
    raise SystemExit(
        "Airflow .env already exists; refusing to overwrite it."
    )

values = dotenv_values(ROOT / ".env")

url = values.get("DATABASE_URL")

if not url:
    raise SystemExit("WeatherFlow DATABASE_URL is missing")

parts = urlsplit(url)

if "@" not in parts.netloc:
    raise SystemExit("Invalid database connection configuration")

credentials = parts.netloc.rsplit("@", 1)[0]

container_url = urlunsplit(
    parts._replace(
        netloc=credentials + "@warehouse:5432"
    )
)

settings = {
    "AIRFLOW_UID": "1000",
    "WEATHERFLOW_NETWORK": args.network,
    "FERNET_KEY": base64.urlsafe_b64encode(
        secrets.token_bytes(32)
    ).decode("ascii"),
    "AIRFLOW__API_AUTH__JWT_SECRET":
        secrets.token_urlsafe(48),
    "_AIRFLOW_WWW_USER_USERNAME": "airflow",
    "_AIRFLOW_WWW_USER_PASSWORD":
        secrets.token_urlsafe(18),
    "DATABASE_URL": container_url,
    "WEATHERAPI_KEY":
        values.get("WEATHERAPI_KEY") or "",
}

with target.open("x", encoding="utf-8"):
    pass

for key, value in settings.items():
    set_key(
        str(target),
        key,
        value,
        quote_mode="always",
    )

print("Airflow environment created successfully")
print("Runtime UID: 1000")
print("Warehouse address: warehouse:5432")
print("Shared network:", args.network)
print("Administrator username: airflow")
print("Credentials saved without displaying them")
