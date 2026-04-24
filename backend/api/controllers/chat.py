from fastapi import APIRouter, HTTPException
import asyncio
from models.schemas import ChatRequest, ChatResponse
from services.chat_engine import ChatEngine

router = APIRouter()

@router.post("/chat", response_model=ChatResponse)
async def chat_with_bot(request: ChatRequest):
    try:
        context = {
            "weather": request.weather or {},
            "prediction": request.prediction or {},
            "forecast": request.forecast or {},
        }

        reply = await asyncio.wait_for(
            ChatEngine.get_response(message=request.message, context=context),
            timeout=8.0,
        )
        return reply
    except asyncio.TimeoutError:
        return {
            "message": "Chat request timed out. Please retry with a shorter question.",
            "response": "Chat request timed out. Please retry with a shorter question.",
            "weather": request.weather or {},
            "prediction": request.prediction or {},
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
