from pydantic import BaseModel
from typing import List, Optional

class PredictionRequest(BaseModel):
    state: str
    district: str
    soil_type: str
    previous_crop: str
    season: str
    temperature: Optional[float] = None
    humidity: Optional[float] = None
    rainfall: Optional[float] = None

class PredictionResponse(BaseModel):
    predicted_crop: str
    confidence_score: float
    alternative_crops: List[str]
    intercropping: List[str] = []
    crop_rotation: List[str] = []
    irrigation: dict = {}
    fertilizer: dict = {}
    xai_explanation: dict = {}
    is_mock: bool = False

class ChatRequest(BaseModel):
    message: str
    location: Optional[str] = "Delhi"
    language: str = "en"
    crop: Optional[str] = None
    state: Optional[str] = None
    district: Optional[str] = None
    lat: Optional[float] = 28.6139
    lon: Optional[float] = 77.2090
    weather: Optional[dict] = None
    prediction: Optional[dict] = None
    forecast: Optional[dict] = None
    market_data: Optional[dict] = None
    irrigation_data: Optional[dict] = None
    fertilizer_data: Optional[dict] = None

class ChatResponse(BaseModel):
    response: str
    message: Optional[str] = None
    weather: dict = {}
    prediction: dict = {}
