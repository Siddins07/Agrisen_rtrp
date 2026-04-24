from fastapi import APIRouter
from services.weather_service import WeatherService

router = APIRouter()

@router.get("")
async def current_weather(lat: float, lon: float):
    return await WeatherService.get_current_weather(lat, lon)

@router.get("/forecast")
async def forecast(lat: float, lon: float):
    return await WeatherService.get_forecast(lat, lon)
