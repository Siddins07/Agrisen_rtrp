import logging
from services.prediction_service import PredictionService
from services.recommendation_service import RecommendationService

class PredictionEngine:
    @classmethod
    def predict(cls, state: str, district: str, soil_type: str, previous_crop: str, season: str) -> dict:
        logger = logging.getLogger(__name__)
        try:
            res = PredictionService.predict(
                state=state,
                district=district,
                soil_type=soil_type,
                previous_crop=previous_crop,
                season=season
            )
            logger.info("Prediction service completed")

            if res.get("is_mock", False):
                return {
                    "predicted_crop": res.get("predicted_crop", "Unable to retrieve data"),
                    "confidence_score": float(res.get("confidence_score", 0.0)),
                    "alternative_crops": res.get("alternative_crops", []),
                    "intercropping": res.get("intercropping", []),
                    "crop_rotation": res.get("crop_rotation", []),
                    "irrigation": res.get("irrigation", {}),
                    "fertilizer": res.get("fertilizer", {}),
                    "xai_explanation": res.get("xai_explanation", {}),
                    "is_mock": True,
                }
            
            recommendation = RecommendationService.get_recommendations(
                res["predicted_crop"],
                res["alternative_crops"]
            )
            logger.info("Recommendation service completed")
            
            return {
                "predicted_crop": res["predicted_crop"],
                "confidence_score": res["confidence_score"],
                "alternative_crops": res["alternative_crops"],
                "intercropping": res.get("intercropping", []),
                "crop_rotation": res.get("crop_rotation", []),
                "irrigation": recommendation["irrigation"],
                "fertilizer": recommendation["fertilizer"],
                "xai_explanation": res.get("xai_explanation", {}),
                "is_mock": res.get("is_mock", False)
            }
        except Exception as e:
            logger.error("Prediction engine failed: %s", e)
            return {
                "predicted_crop": "Unable to retrieve data",
                "confidence_score": 0.0,
                "alternative_crops": [],
                "intercropping": [],
                "crop_rotation": [],
                "irrigation": {},
                "fertilizer": {},
                "xai_explanation": {},
                "is_mock": True,
            }
