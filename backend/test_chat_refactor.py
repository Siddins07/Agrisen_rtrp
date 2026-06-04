import os
import sys
import asyncio
from backend.services.chat_engine import ChatEngine
from dotenv import load_dotenv

if sys.platform == "win32":
    sys.stdout.reconfigure(encoding='utf-8')

# Mock environment variables if needed
os.environ["HF_API_KEY"] = os.getenv("HF_API_KEY", "mock_key")

async def test_chat():
    context = {
        "prediction": {
            "predicted_crop": "Rice",
            "state": "Andhra Pradesh",
            "district": "Guntur"
        },
        "weather": {
            "temperature": 28,
            "rainfall_probability": 10,
            "humidity": 60
        }
    }

    test_queries = [
        ("When should I irrigate my rice?", "en"),
        ("What's the market price for Rice?", "hi"),
        ("Who is Virat Kohli?", "en"),
        ("Tell me about low rainfall crops", "te")
    ]

    for query, lang in test_queries:
        print(f"\n--- Testing Query: {query} ({lang}) ---")
        try:
            # Note: This will attempt to call HF API if key is valid. 
            # If not, it will hit rule-based fallback.
            response = await ChatEngine.get_response(query, context, lang)
            print(f"Response: {response['message']}")
        except Exception as e:
            print(f"Error: {e}")

if __name__ == "__main__":
    load_dotenv()
    asyncio.run(test_chat())
