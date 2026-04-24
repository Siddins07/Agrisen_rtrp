import os
import re

import httpx


class ChatEngine:
    _history = []
    _last_turn = {
        "intent": None,
        "question": "",
        "answer": "",
        "context": {},
    }
    _turn_counter = 0

    @staticmethod
    def _normalize_context(context: dict):
        context = context or {}
        prediction = context.get("prediction", {}) if isinstance(context.get("prediction", {}), dict) else {}
        weather = context.get("weather", {}) if isinstance(context.get("weather", {}), dict) else {}
        forecast = context.get("forecast", {}) if isinstance(context.get("forecast", {}), dict) else {}
        return prediction, weather, forecast

    @staticmethod
    def _clean_text(value: str) -> str:
        return re.sub(r"\s+", " ", (value or "").strip().lower())

    @staticmethod
    def _find_explicit_crop(message: str, prediction: dict) -> tuple[str, str]:
        crops = [
            "rice", "wheat", "maize", "cotton", "sugarcane", "soybean", "groundnut",
            "chickpea", "mustard", "millet", "barley", "lentil", "tomato", "potato",
            "onion", "cucumber", "watermelon", "paddy"
        ]
        message_lower = message.lower()
        for crop in crops:
            if re.search(rf"\b{re.escape(crop)}\b", message_lower):
                mapped = "Rice" if crop == "paddy" else crop.title()
                return mapped, "user"
        pred_crop = prediction.get("predicted_crop") or "this crop"
        return pred_crop, "prediction"

    @staticmethod
    def _intent_keywords():
        return {
            "crop_rotation": ["crop rotation", "rotation ideas", "rotation advice", "rotation plan"],
            "crop_recommendation": ["low rainfall crops", "best crop", "which crop", "suitable crop", "recommend crop", "why this crop"],
            "fertilizer_advice": ["fertilizer for", "fertilizer advice", "how much fertilizer", "fertilizer dose", "npk for", "urea for"],
            "irrigation_advice": ["irrigation advice", "need irrigation", "water advice", "watering schedule", "irrigation tips", "how much water"],
            "disease_diagnosis": ["yellow leaves", "leaves turning yellow", "leaf spots", "blight", "wilt", "pest attack", "disease", "pest", "infection", "fungus"],
            "market_trends": ["market price trends", "market price", "market trends", "price trend", "mandi price"],
            "soil_improvement": ["improve soil", "soil improvement", "soil health", "soil fertility", "soil nutrient", "compost"],
            "general_farming": ["farming", "agriculture", "yield", "farming tips", "best practice"],
        }

    @classmethod
    def _detect_intent(cls, message: str):
        msg = cls._clean_text(message)
        matched = []

        intent_patterns = [
            ("crop_rotation", [r"\bcrop rotation\b", r"\brotation ideas\b", r"\brotation advice\b", r"\brotation plan\b"]),
            ("crop_recommendation", [r"\blow rainfall crops\b", r"\bbest crop\b", r"\bwhich crop\b", r"\bsuitable crop\b", r"\brecommend crop\b", r"\bwhy this crop\b"]),
            ("fertilizer_advice", [r"\bfertilizer for\s+[a-z]+\b", r"\bfertilizer advice\b", r"\bhow much fertilizer\b", r"\bfertilizer dose\b", r"\bnpk for\s+[a-z]+\b", r"\burea for\s+[a-z]+\b"]),
            ("irrigation_advice", [r"\birrigation advice\b", r"\bneed irrigation\b", r"\bwater advice\b", r"\birrigation tips\b", r"\bwatering schedule\b", r"\bhow much water\b"]),
            ("disease_diagnosis", [r"yellow leaves", r"leaves turning yellow", r"leaf spots", r"\bblight\b", r"\bwilt\b", r"pest attack", r"\bdisease\b", r"\bpest\b", r"\binfection\b", r"\bfungus\b"]),
            ("market_trends", [r"market price trends", r"market price", r"market trends", r"price trend", r"mandi price"]),
            ("soil_improvement", [r"improve soil", r"soil improvement", r"soil health", r"soil fertility", r"soil nutrient", r"compost"]),
            ("general_farming", [r"\bfarming\b", r"\bagriculture\b", r"\byield\b", r"farming tips", r"best practice"]),
        ]

        for intent, patterns in intent_patterns:
            for pattern in patterns:
                if re.search(pattern, msg):
                    matched.append(pattern)
                    return intent, matched

        if any(word in msg for word in ["recommend", "suggest", "suitable"]):
            return "crop_recommendation", ["recommend/suggest/suitable"]

        return "unknown", matched

    @staticmethod
    def _is_strict_follow_up(message: str) -> bool:
        msg = message.strip().lower()
        vague_words = ["which", "why", "how", "what about that", "explain more"]
        return len(msg.split()) < 5 and any(word in msg for word in vague_words)

    @classmethod
    def _choose_variant(cls, intent: str, variants: list[str]) -> str:
        idx = cls._turn_counter % len(variants)
        return variants[idx]

    @staticmethod
    def _is_generic_response(text: str) -> bool:
        generic_phrases = [
            "soil suitability",
            "seasonal alignment",
            "feature-impact signals",
            "please ask questions related",
            "unable to fetch ai-generated answer",
            "i could not fetch",
        ]
        return len(text.split()) < 20 or any(phrase in text.lower() for phrase in generic_phrases)

    @classmethod
    def _remember_turn(cls, intent: str, question: str, answer: str, context: dict):
        cls._history.append({
            "intent": intent,
            "question": question,
            "answer": answer,
            "context": context,
        })
        cls._history = cls._history[-3:]
        cls._last_turn = {
            "intent": intent,
            "question": question,
            "answer": answer,
            "context": context,
        }
        cls._turn_counter += 1

    @staticmethod
    async def _huggingface_fallback(message: str) -> str:
        hf_api_key = os.getenv("HF_API_KEY")
        api_url = "https://api-inference.huggingface.co/models/meta-llama/Meta-Llama-3-8B-Instruct"
        headers = {"Authorization": f"Bearer {hf_api_key}"}
        payload = {
            "inputs": (
                "You are an agricultural expert. Answer clearly, practically, and specifically for farmers.\n"
                f"Question: {message}"
            )
        }

        timeout = httpx.Timeout(7.0)
        async with httpx.AsyncClient(timeout=timeout) as client:
            response = await client.post(api_url, headers=headers, json=payload)

        if response.status_code == 200:
            result = response.json()
            if isinstance(result, list) and result and "generated_text" in result[0]:
                return result[0]["generated_text"]
            return str(result)

        raise RuntimeError(f"HuggingFace request failed with status {response.status_code}")

    @classmethod
    async def _fallback_response(cls, message: str, intent: str, crop: str, weather: dict, prediction: dict) -> str:
        prompt = (
            "You are an agricultural expert. Answer clearly, practically, and specifically for farmers. "
            f"User asked: {message}. Crop: {crop}. Weather: {weather}. Prediction: {prediction}."
        )
        try:
            llm_text = await cls._huggingface_fallback(prompt)
            if cls._is_generic_response(llm_text):
                raise RuntimeError("Generic HuggingFace response")
            return llm_text
        except Exception:
            return cls._rule_based_response(
                intent=intent,
                crop=crop,
                weather=weather,
                prediction=prediction,
                message=message,
            )

    @classmethod
    def _rule_based_response(cls, intent: str, crop: str, weather: dict, prediction: dict, message: str) -> str:
        temp = weather.get("temperature")
        rain_prob = weather.get("rainfall_probability", 0)
        humidity = weather.get("humidity")
        xai = prediction.get("xai_explanation", {}) if isinstance(prediction.get("xai_explanation", {}), dict) else {}
        crop_factors = []
        for k, v in xai.items():
            num = int(re.sub(r"[^0-9]", "", str(v)) or "0")
            crop_factors.append((k, num))
        crop_factors.sort(key=lambda item: item[1], reverse=True)
        top = ", ".join([f"{k} ({v}%)" for k, v in crop_factors[:2]]) or "soil and season"

        if intent == "crop_recommendation":
            return (
                f"{crop} is the better fit here. The strongest signals are {top}. "
                f"With temperature around {temp}°C and rainfall probability near {rain_prob}%, sow within 3-5 days and keep moisture steady for the first 2 weeks."
            )

        if intent == "irrigation_advice":
            if rain_prob < 30:
                return (
                    f"Rain chance is {rain_prob}%, so irrigate every 2-3 days. Use about 25-35 mm per cycle, water early in the morning, and check soil moisture at 5-7 cm depth daily."
                )
            return (
                f"Rain chance is {rain_prob}%, so reduce watering. Use one light irrigation every 4-5 days, skip watering after rain, and keep the field mulched to limit evaporation."
            )

        if intent == "fertilizer_advice":
            return (
                f"For {crop}, split fertilizer into 3 doses: 40% at sowing, 30% after 20-25 days, and 30% before flowering. Add 2-3 tons of compost per acre and irrigate within 12 hours after top-dressing."
            )

        if intent == "soil_improvement":
            return (
                f"To improve soil for {crop}, add 2-3 tons of well-decomposed compost per acre, retain crop residue, and mulch within 7 days. If humidity is {humidity}%, keep the field covered so moisture stays stable and microbes stay active."
            )

        if intent == "crop_rotation":
            return (
                f"A practical rotation after {crop} is chickpea or mustard, followed by a cereal next season. That breaks pest cycles, improves nitrogen balance, and keeps the land productive."
            )

        if intent == "disease_diagnosis":
            return (
                f"Yellowing leaves on {crop} often point to nitrogen deficiency, overwatering, or pest pressure. Check the lower leaves first, reduce excess irrigation, and correct nutrients with a balanced feed in the next 48 hours."
            )

        if intent == "market_trends":
            return (
                f"For {crop}, watch mandi prices twice a week and avoid selling everything on one day. Split sales into 2-3 lots, keep 20-30% of stock for better price windows, and set a minimum target before harvest."
            )

        if intent == "general_farming":
            return (
                "Keep the crop on a tight schedule: inspect the field every 2-3 days, irrigate based on soil moisture, and correct nutrient stress within 48 hours. Timely action usually gives the best yield improvement."
            )

        return (
            f"For {crop}, start with the current weather: temperature around {temp}°C and rainfall probability near {rain_prob}%. "
            "If the question is about a crop, soil, irrigation, fertilizer, rotation, disease, or market, I can narrow it down further."
        )

    @staticmethod
    def _extract_recent_topic(history: list) -> str:
        if not history:
            return "general_farming"
        return history[-1].get("intent") or "general_farming"

    @staticmethod
    def _matched_crop_source_log(crop_source: str):
        print("🔎 selected crop source:", crop_source)

    @staticmethod
    def _matched_keywords_log(matched_keywords: list[str]):
        print("🔎 matched keywords:", matched_keywords)

    @staticmethod
    def _selected_path_log(intent: str):
        print("🔎 selected response path:", intent)

    @staticmethod
    async def get_response(message: str, context: dict = None):
        try:
            prediction, weather, forecast = ChatEngine._normalize_context(context)
            msg = ChatEngine._clean_text(message)
            intent, matched_keywords = ChatEngine._detect_intent(msg)
            is_followup = ChatEngine._is_strict_follow_up(msg)

            if intent == "unknown" and is_followup and ChatEngine._last_turn["intent"]:
                intent = ChatEngine._last_turn["intent"]


            crop, crop_source = ChatEngine._find_explicit_crop(message, prediction)
            if crop_source == "prediction" and intent in {"crop_recommendation", "irrigation_advice", "fertilizer_advice", "crop_rotation", "disease_diagnosis"}:
                crop = prediction.get("predicted_crop", crop)

            if is_followup and intent == ChatEngine._last_turn["intent"] and ChatEngine._last_turn["context"]:
                last_context = ChatEngine._last_turn["context"]
                if not weather:
                    weather = last_context.get("weather", {})
                if not prediction:
                    prediction = last_context.get("prediction", {})

            print("📩 CHATBOT INPUT:", message)
            print("🔎 detected intent:", intent)
            print("🔎 is_followup:", is_followup)
            print("🔎 matched keywords:", matched_keywords)
            ChatEngine._matched_crop_source_log(crop_source)
            print("🌦 CHATBOT WEATHER CONTEXT:", weather)
            print("🌾 CHATBOT PREDICTION CONTEXT:", prediction)

            def build_output(text: str):
                output = {
                    "message": text,
                    "weather": weather if isinstance(weather, dict) else {},
                    "prediction": prediction if isinstance(prediction, dict) else {},
                    "response": text,
                }
                ChatEngine._remember_turn(
                    intent=intent,
                    question=message,
                    answer=text,
                    context={"weather": weather, "prediction": prediction, "forecast": forecast},
                )
                print("🤖 CHATBOT OUTPUT:", output)
                return output

            temp = weather.get("temperature")
            rain_prob = weather.get("rainfall_probability", 0)
            humidity = weather.get("humidity")

            if intent == "crop_recommendation":
                answer = (
                    f"{crop} fits this field well. Temperature near {temp}°C and rainfall around {rain_prob}% support establishment. "
                    f"Focus on the strongest factors from the model and keep the seedbed moist for the first 10-14 days."
                )
                return build_output(answer)

            if intent == "crop_rotation":
                answer = (
                    f"After {crop}, rotate with chickpea or mustard, then return to a cereal in the next season. "
                    "That sequence breaks pest cycles, improves nitrogen balance, and keeps soil structure healthier."
                )
                return build_output(answer)

            if intent == "irrigation_advice":
                if rain_prob < 30:
                    answer = (
                        f"Rain chance is {rain_prob}%, so irrigate every 2-3 days. Use 25-35 mm each time, water early in the morning, and check topsoil moisture daily."
                    )
                else:
                    answer = (
                        f"Rain chance is {rain_prob}%, so keep watering light. Use one maintenance irrigation every 4-5 days and skip watering for 24 hours after rainfall."
                    )
                return build_output(answer)

            if intent == "fertilizer_advice":
                answer = (
                    f"For {crop}, split fertilizer into 3 stages: 40% at sowing, 30% at 20-25 days, and 30% before flowering. "
                    "Add 2-3 tons compost per acre and irrigate within 12 hours after application."
                )
                return build_output(answer)

            if intent == "soil_improvement":
                answer = (
                    f"To improve soil for {crop}, add 2-3 tons of compost per acre, keep crop residue on the field, and mulch within a week. "
                    f"With humidity at {humidity}%, that will help hold moisture and improve microbial activity."
                )
                return build_output(answer)

            if intent == "disease_diagnosis":
                answer = (
                    f"Yellow leaves on {crop} usually point to nitrogen deficiency, overwatering, or pests. Check the lower leaves first, reduce excess irrigation, and correct nutrients within 48 hours."
                )
                return build_output(answer)

            if intent == "market_trends":
                answer = (
                    f"For {crop}, watch mandi prices twice a week and sell in 2-3 lots instead of one bulk sale. Keep 20-30% of stock if prices are rising and set a minimum target before harvest."
                )
                return build_output(answer)

            if intent == "general_farming":
                answer = (
                    "Keep the crop on schedule: inspect fields every 2-3 days, irrigate based on soil moisture, and fix nutrient stress within 48 hours. "
                    "That routine usually gives stronger and more stable yields."
                )
                return build_output(answer)

            llm_text = await ChatEngine._fallback_response(message, intent, crop, weather, prediction)
            if ChatEngine._is_generic_response(llm_text):
                llm_text = ChatEngine._rule_based_response(intent, crop, weather, prediction, message)
            ChatEngine._selected_path_log("huggingface_fallback" if llm_text else "rule_based_fallback")
            return build_output(llm_text)

        except Exception as e:
            fallback_text = ChatEngine._rule_based_response("general_farming", "this crop", weather if isinstance(weather, dict) else {}, prediction if isinstance(prediction, dict) else {}, message)
            return {
                "message": fallback_text,
                "response": fallback_text,
                "weather": context.get("weather", {}) if isinstance(context, dict) else {},
                "prediction": context.get("prediction", {}) if isinstance(context, dict) else {},
            }
