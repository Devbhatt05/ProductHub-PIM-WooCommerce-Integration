"""Application configuration loaded from the project-level .env file."""
from __future__ import annotations

import os
from pathlib import Path
from dotenv import load_dotenv

BASE_DIR = Path(__file__).resolve().parent.parent
ENV_FILE = BASE_DIR / ".env"

# For this local project, values in .env take precedence over stale shell values.
load_dotenv(ENV_FILE, override=True)


def _as_bool(value: str | None, default: bool = True) -> bool:
    if value is None:
        return default
    return value.strip().lower() in {"1", "true", "yes", "on"}


def get_settings() -> dict:
    store_url = os.getenv("WOOCOMMERCE_STORE_URL", "").strip().rstrip("/")
    consumer_key = os.getenv("WOOCOMMERCE_CONSUMER_KEY", "").strip()
    consumer_secret = os.getenv("WOOCOMMERCE_CONSUMER_SECRET", "").strip()
    api_version = os.getenv("WOOCOMMERCE_API_VERSION", "wc/v3").strip("/")
    # LocalWP's *.local certificates are often self-signed and may not be
    # trusted by Python even when LocalWP says they are trusted.  Default to
    # verification disabled only for .local development hosts; real HTTPS
    # domains keep normal certificate verification enabled.  An explicit
    # WOOCOMMERCE_SSL_VERIFY value in .env always takes precedence.
    local_development_host = store_url.lower().split("://")[-1].split("/")[0].endswith(".local")
    verify_ssl = _as_bool(
        os.getenv("WOOCOMMERCE_SSL_VERIFY"),
        default=not local_development_host,
    )

    configured = bool(store_url and consumer_key and consumer_secret)
    return {
        "store_url": store_url,
        "consumer_key": consumer_key,
        "consumer_secret": consumer_secret,
        "api_version": api_version,
        "verify_ssl": verify_ssl,
        "configured": configured,
    }
