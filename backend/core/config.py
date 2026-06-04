from pathlib import Path

from pydantic_settings import BaseSettings

class Settings(BaseSettings):
    PROJECT_NAME: str = "AgriSen FullStack API"
    API_V1_STR: str = "/api/v1"
    USE_LOCAL_MARKET_ENGINE: bool = True
    
    # API Keys (will be injected via env)
    OPENAI_API_KEY: str = ""
    OPENWEATHER_API_KEY: str = ""
    AGMARKNET_API_KEY: str = ""
    HF_API_KEY: str = ""
    API_KEY: str = ""
    
    class Config:
        env_file = Path(__file__).resolve().parent.parent / ".env"
        case_sensitive = True

settings = Settings()
