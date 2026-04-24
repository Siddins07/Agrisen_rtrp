from fastapi import APIRouter
from api.controllers import prediction, chat, geo, weather

api_router = APIRouter()

@api_router.get("/health")
def health_check():
    return {"status": "ok", "message": "AgriSen Backend is active"}

# Core Controllers
api_router.include_router(prediction.router, prefix="/prediction", tags=["ML Prediction"])
api_router.include_router(chat.router, prefix="/chat", tags=["Chatbot Engine"])
api_router.include_router(geo.router, prefix="/geo", tags=["Geo"])
api_router.include_router(weather.router, prefix="/weather", tags=["Weather"])