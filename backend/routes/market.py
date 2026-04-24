from typing import Any

from fastapi import APIRouter, Body

from services.market_service import fetch_market_price


router = APIRouter()


@router.get("/market-price")
def get_market_price(
    crop: str = "",
    state: str = "",
    district: str = "",
    commodity: str = "",
    strict: bool = False,
):
    selected_crop = (commodity or crop).strip()
    return fetch_market_price(selected_crop, state, district=district, commodity=commodity, strict=strict)


@router.post("/market-price")
def post_market_price(payload: dict[str, Any] = Body(...)):
    state = str(payload.get("state", "")).strip()
    district = str(payload.get("district", "")).strip()
    commodity = str(payload.get("commodity", "")).strip()
    return fetch_market_price(commodity, state, district=district, commodity=commodity)


@router.get("/prices")
def get_prices(crop: str, state: str, district: str = "", commodity: str = ""):
    selected_crop = (commodity or crop).strip()
    return fetch_market_price(selected_crop, state, district=district, commodity=commodity)