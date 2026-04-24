from __future__ import annotations

import os
from threading import Lock
from typing import Any

import requests

from core.config import settings


MARKET_API_URL = "https://api.data.gov.in/resource/9ef84268-d588-465a-a308-a864a43d0070"
REQUEST_TIMEOUT_SECONDS = 10
DEFAULT_LIMIT = 200

_cache: dict[tuple[str, str, str], dict[str, Any]] = {}
_cache_lock = Lock()


def normalize(text: Any) -> str:
    return str(text).strip().lower()


def clean_crop_name(crop: str) -> str:
    return str(crop).split("(")[0].strip().lower()


def normalize_crop(crop: str) -> str:
    mapping = {
        "chickpea": "gram",
        "gram": "gram",
        "bengal gram": "gram",
        "rice": "rice",
        "paddy": "rice",
        "groundnut": "groundnut",
        "peanut": "groundnut",
    }
    return mapping.get(normalize(crop), normalize(crop))


def match_market_data(
    data: list[dict[str, Any]],
    state: str,
    district: str,
    crop: str,
) -> tuple[list[dict[str, Any]] | None, str]:
    crop = normalize_crop(clean_crop_name(crop))

    matches = [
        item for item in data
        if normalize(item.get("commodity")) == crop
    ]

    if not matches:
        return None, "none"

    matches.sort(
        key=lambda x: float(x.get("modal_price", 0) or 0),
        reverse=True,
    )

    top_markets = matches[:5]
    return top_markets, "top_markets"


def _to_float(value: Any) -> float:
    try:
        if value in (None, ""):
            return 0.0
        return float(value)
    except (TypeError, ValueError):
        return 0.0


def _build_error(message: str) -> dict[str, Any]:
    return {
        "markets": [],
        "error": message,
    }


def fetch_market_price(
    crop: str,
    state: str,
    district: str = "",
    commodity: str = "",
    strict: bool = False,
) -> dict[str, Any]:
    crop_value = (commodity or crop).strip()
    state_value = state.strip()
    district_value = district.strip()

    if not crop_value or not state_value:
        return _build_error("crop and state are required")

    cache_key = (
        normalize(crop_value),
        normalize(state_value),
        normalize(district_value),
    )
    with _cache_lock:
        cached_response = _cache.get(cache_key)
    if cached_response is not None:
        return cached_response

    api_key = (
        os.getenv("API_KEY")
        or getattr(settings, "API_KEY", "")
        or os.getenv("DATA_GOV_IN_API_KEY")
    ).strip()

    if not api_key:
        return _build_error("No market data available for selected region")

    params = {
        "api-key": api_key,
        "format": "json",
        "limit": DEFAULT_LIMIT,
    }

    print("MARKET_PRICE_REQUEST_PARAMS:", {"crop": crop_value, "state": state_value, **params})

    try:
        response = requests.get(MARKET_API_URL, params=params, timeout=REQUEST_TIMEOUT_SECONDS)
        response.raise_for_status()
        payload = response.json()
    except requests.exceptions.Timeout:
        return _build_error("No market data available for selected region")
    except requests.exceptions.RequestException as exc:
        print(f"Market API request failed: {exc}")
        return _build_error("No market data available for selected region")
    except ValueError:
        return _build_error("No market data available for selected region")

    records = payload.get("records") if isinstance(payload, dict) else None
    if not isinstance(records, list) or not records:
        return _build_error("No market data available for selected region")

    print("MARKET_PRICE_RECORD_COUNT:", len(records))
    for record in records[:5]:
        if isinstance(record, dict):
            print(record.get("commodity", ""), record.get("state", ""))

    normalized_records = [record for record in records if isinstance(record, dict)]
    markets, match_type = match_market_data(
        normalized_records,
        state_value,
        district_value,
        crop_value,
    )
    print("MARKET_PRICE_MATCH_TYPE:", match_type)

    if not markets:
        return _build_error("No market data available for selected region")

    result = {
        "match_type": match_type,
        "markets": [
            {
                "state": m.get("state"),
                "district": m.get("district"),
                "market": m.get("market"),
                "price": float(m.get("modal_price", 0) or 0),
            }
            for m in markets
        ],
    }

    with _cache_lock:
        _cache[cache_key] = result

    return result


class MarketService:
    @staticmethod
    def get_prices(crop: str, state: str):
        market_response = fetch_market_price(crop, state)
        markets = market_response.get("markets", [])
        if not markets:
            return []
        return markets
