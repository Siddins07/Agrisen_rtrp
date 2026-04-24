import pandas as pd
import os
import logging

logger = logging.getLogger(__name__)

class RecommendationService:
    _df = None

    @classmethod
    def _load_data(cls):
        if cls._df is None:
            csv_path = os.path.join(os.path.dirname(__file__), '..', 'data', 'crop_fertilizer_irrigation.csv')
            try:
                df = pd.read_csv(csv_path)
                # Normalize column names internally
                df.columns = [col.strip().lower() for col in df.columns]
                
                # Check for expected columns and map dynamically
                cls._df = df
                logger.info("✅ Crop Fertilizer Irrigation Data Loaded Successfully")
            except Exception as e:
                logger.error(f"Failed to load crop_fertilizer_irrigation.csv: {e}")
                cls._df = pd.DataFrame() # empty fallback

    @classmethod
    def get_recommendations(cls, crop: str, alternatives: list = None):
        cls._load_data()
        
        fallback = {
            "irrigation": {
                "water_requirement": "Moderate",
                "frequency": "Weekly"
            },
            "fertilizer": {
                "type": "General NPK",
                "amount": "Standard dosage"
            }
        }
        
        if cls._df.empty:
            return fallback

        # Attempt to match
        crops_to_try = [crop]
        if alternatives:
            crops_to_try.extend(alternatives)
            
        for c in crops_to_try:
            # find matching row case insensitive
            match = cls._df[cls._df['crop name'] == c] if 'crop name' in cls._df.columns else cls._df[cls._df.iloc[:, 0].str.lower() == c.lower()]
            if not match.empty:
                logger.info(f"📊 CSV Lookup Crop: {c}")
                row = match.iloc[0]
                
                # Extract dynamically handling mismatches
                irrigation_method = row.get('irrigation method', 'Moderate')
                organic_fert = row.get('organic fertilizer', 'General NPK')
                chemical_fert = row.get('chemical fertilizer (npk kg/ha)', 'Standard dosage')
                
                irrigation = {
                    "water_requirement": str(irrigation_method),
                    "frequency": "Standard cycle based on method" # Missing from CSV
                }
                fertilizer = {
                    "type": str(organic_fert),
                    "amount": f"NPK: {chemical_fert}"
                }
                
                logger.info(f"💧 Irrigation: {irrigation}")
                logger.info(f"🌿 Fertilizer: {fertilizer}")
                
                return {
                    "irrigation": irrigation,
                    "fertilizer": fertilizer
                }

        # If completely missed
        return fallback
