from pathlib import Path
import os
from dotenv import load_dotenv
import httpx

load_dotenv(dotenv_path=Path(__file__).resolve().parent.parent / ".env")
API_KEY = os.getenv("OPENWEATHER_API_KEY")

print("🔑 OPENWEATHER KEY:", API_KEY)

class WeatherService:
    @staticmethod
    async def get_current_weather(lat, lon):
        try:
            api_key = os.getenv("OPENWEATHER_API_KEY")
            url = "https://api.openweathermap.org/data/2.5/weather"
            params = {
                "lat": lat,
                "lon": lon,
                "appid": api_key,
                "units": "metric",
            }

            async with httpx.AsyncClient(timeout=5) as client:
                res = await client.get(url, params=params)
                data = res.json()

            if res.status_code != 200:
                print("❌ API FAILED:", res.status_code, data)
                raise Exception("Weather API request failed")

            print("🌦 RAW WEATHER:", data)

            if "main" not in data:
                print("❌ Invalid API response:", data)
                raise Exception("Invalid API response")

            processed_weather = {
                "temperature": data.get("main", {}).get("temp"),
                "humidity": data.get("main", {}).get("humidity"),
                "conditions": data.get("weather", [{}])[0].get("description", "Unknown"),
                "wind_speed": data.get("wind", {}).get("speed"),
                "rain_probability": data.get("clouds", {}).get("all", 0),
            }

            print("✅ PROCESSED WEATHER:", processed_weather)

            return processed_weather

        except Exception as e:
            print("🔥 WEATHER ERROR:", e)
            return {
                "temperature": 27,
                "humidity": 60,
                "conditions": "Weather service unavailable",
                "wind_speed": 3,
                "rain_probability": 20,
                "fallback": True,
            }

    @staticmethod
    async def get_forecast(lat, lon):
        try:
            api_key = os.getenv("OPENWEATHER_API_KEY")
            url = "https://api.openweathermap.org/data/2.5/forecast"
            params = {
                "lat": lat,
                "lon": lon,
                "appid": api_key,
                "units": "metric",
            }

            async with httpx.AsyncClient(timeout=5) as client:
                res = await client.get(url, params=params)
                data = res.json()

            if res.status_code != 200:
                print("❌ API FAILED:", res.status_code, data)
                raise Exception("Forecast API request failed")

            print("📊 RAW FORECAST:", data)

            if "list" not in data:
                print("❌ Invalid forecast response:", data)
                raise Exception("Invalid forecast")

            print("✅ PROCESSED FORECAST COUNT:", len(data.get("list", [])))

            return {
                "list": data.get("list", []),
                "city": data.get("city", {}),
            }

        except Exception as e:
            print("🔥 FORECAST ERROR:", e)
            return {"list": [], "fallback": True}
