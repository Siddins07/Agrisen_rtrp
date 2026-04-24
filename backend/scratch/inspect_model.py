import joblib
import os

model_path = r"c:\Users\thanu\Downloads\agrisen(f1)\backend\models\crop_rf.pkl"
try:
    data = joblib.load(model_path)
    print("Keys in pkl:", data.keys())
    if 'feature_names' in data:
        print("Feature Names:", data['feature_names'])
    if 'label_encoder' in data:
        print("Label Encoder Classes:", data['label_encoder'].classes_)
except Exception as e:
    print("Error loading pkl:", e)
