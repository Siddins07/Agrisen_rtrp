#!/usr/bin/env python3
"""
🔍 COMPREHENSIVE CODE VALIDATION
Reviews backend for critical issues and best practices
"""

import os
import re
from pathlib import Path

print("\n" + "="*80)
print("🔍 BACKEND CODE VALIDATION")
print("="*80 + "\n")

# Check prediction service
print("📋 Checking: Prediction Engine\n")

pred_file = Path("services/prediction_engine.py")
if pred_file.exists():
    content = pred_file.read_text(encoding="utf-8", errors="ignore")
    
    checks = {
        "✅ Has error handling": "except Exception as e" in content,
        "✅ Returns mock data on error": "is_mock" in content,
        "✅ Loads recommendation service": "RecommendationService" in content,
        "✅ Has logging": "logger" in content or "print(" in content,
    }
    
    for check, result in checks.items():
        symbol = "✅" if result else "❌"
        print(f"{symbol} {check}")
else:
    print("❌ Prediction engine file not found")

# Check chat engine
print("\n📋 Checking: Chat Engine\n")

chat_file = Path("services/chat_engine.py")
if chat_file.exists():
    content = chat_file.read_text(encoding="utf-8", errors="ignore")
    
    checks = {
        "✅ Has intent detection": "_detect_intent" in content,
        "✅ Handles context": "_normalize_context" in content,
        "✅ Has crop finding logic": "_find_explicit_crop" in content,
        "✅ Implements timeout handling": "asyncio.TimeoutError" in content or "timeout" in content.lower(),
    }
    
    for check, result in checks.items():
        symbol = "✅" if result else "❌"
        print(f"{symbol} {check}")
else:
    print("❌ Chat engine file not found")

# Check weather service
print("\n📋 Checking: Weather Service\n")

weather_file = Path("services/weather_service.py")
if weather_file.exists():
    content = weather_file.read_text(encoding="utf-8", errors="ignore")
    
    checks = {
        "✅ Loads env variables": "load_dotenv" in content and "OPENWEATHER_API_KEY" in content,
        "✅ Has fallback data": "fallback" in content or "Weather service unavailable" in content,
        "✅ Uses async/await": "async def" in content,
        "✅ Has error handling": "except Exception" in content,
        "✅ Validates API response": "status_code" in content,
    }
    
    for check, result in checks.items():
        symbol = "✅" if result else "❌"
        print(f"{symbol} {check}")
else:
    print("❌ Weather service file not found")

# Check market service
print("\n📋 Checking: Market Service\n")

market_file = Path("services/market_service.py")
if market_file.exists():
    content = market_file.read_text(encoding="utf-8", errors="ignore")
    
    checks = {
        "✅ Has normalization function": "def normalize(" in content,
        "✅ Cleans crop names": "def clean_crop_name(" in content,
        "✅ Has caching": "_cache" in content,
        "✅ Validates API response": "records = payload.get" in content,
        "✅ Handles empty results": "if not markets:" in content,
        "✅ Has error messages": "_build_error" in content,
    }
    
    for check, result in checks.items():
        symbol = "✅" if result else "❌"
        print(f"{symbol} {check}")
else:
    print("❌ Market service file not found")

# Check main.py
print("\n📋 Checking: Main Application\n")

main_file = Path("main.py")
if main_file.exists():
    content = main_file.read_text()
    
    checks = {
        "✅ Loads env variables": "load_dotenv" in content,
        "✅ Creates FastAPI app": "FastAPI(" in content,
        "✅ Adds CORS middleware": "CORSMiddleware" in content,
        "✅ Includes routers": "include_router" in content,
        "✅ Runs on correct port": ":8000" in content or "8000" in content,
    }
    
    for check, result in checks.items():
        symbol = "✅" if result else "❌"
        print(f"{symbol} {check}")
else:
    print("❌ Main file not found")

# Check models/schemas
print("\n📋 Checking: Data Models\n")

schemas_file = Path("models/schemas.py")
if schemas_file.exists():
    content = schemas_file.read_text(encoding="utf-8", errors="ignore")
    
    checks = {
        "✅ Has PredictionRequest": "class PredictionRequest" in content,
        "✅ Has PredictionResponse": "class PredictionResponse" in content,
        "✅ Has ChatRequest": "class ChatRequest" in content,
        "✅ Has ChatResponse": "class ChatResponse" in content,
        "✅ Uses Pydantic": "BaseModel" in content,
        "✅ Includes XAI field": "xai_explanation" in content,
    }
    
    for check, result in checks.items():
        symbol = "✅" if result else "❌"
        print(f"{symbol} {check}")
else:
    print("❌ Schemas file not found")

print("\n" + "-"*80)
print("\n⚠️  CRITICAL ISSUES FOUND:\n")

critical_issues = []

# Check for missing error handling
prediction_service_file = Path("services/prediction_service.py")
if prediction_service_file.exists():
    content = prediction_service_file.read_text(encoding="utf-8", errors="ignore")
    if "except" not in content:
        critical_issues.append("❌ Prediction service lacks error handling")

# Check for proper imports
main_file = Path("main.py")
if main_file.exists():
    content = main_file.read_text(encoding="utf-8", errors="ignore")
    if "from core.config import settings" not in content:
        critical_issues.append("❌ Main.py doesn't import settings from core.config")

if not critical_issues:
    print("✅ No critical issues found in code structure")
else:
    for issue in critical_issues:
        print(f"{issue}")

print("\n" + "="*80)
print("\n💡 RECOMMENDATIONS:\n")

recommendations = [
    "1. Market service: Update crop mapping to match actual API commodities",
    "2. Add monitoring/metrics for API response times",
    "3. Consider implementing rate limiting for external APIs",
    "4. Add request validation middleware",
    "5. Document the market API commodity names in README",
]

for rec in recommendations:
    print(f"   {rec}")

print("\n" + "="*80 + "\n")
