import os
import json
import joblib
import numpy as np
from typing import Dict, Any

from backend.ml.preprocessing import extract_features_from_dict, extract_features_from_faculty, FEATURE_COLUMNS

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
MODEL_FILE = os.path.join(BASE_DIR, 'model.pkl')
SCALER_FILE = os.path.join(BASE_DIR, 'scaler.pkl')
EVAL_FILE = os.path.join(BASE_DIR, 'evaluation.json')

_model = None
_scaler = None
_eval_info = None

def load_ml_pipeline():
    global _model, _scaler, _eval_info
    if _model is None or _scaler is None:
        if not os.path.exists(MODEL_FILE) or not os.path.exists(SCALER_FILE):
            print("[ML Engine] Model or Scaler not found on disk. Initializing and training ML pipeline...")
            from backend.ml.model_training import train_and_evaluate_models
            _model, _scaler, _eval_info = train_and_evaluate_models()
        else:
            _model = joblib.load(MODEL_FILE)
            _scaler = joblib.load(SCALER_FILE)
            if os.path.exists(EVAL_FILE):
                with open(EVAL_FILE, 'r') as f:
                    _eval_info = json.load(f)
    return _model, _scaler, _eval_info

def predict_development_needs(feature_dict: Dict[str, Any]) -> Dict[str, Any]:
    """
    Runs real ML inference on feature inputs.
    Returns predicted development cluster, class probabilities, and input feature values.
    """
    model, scaler, eval_info = load_ml_pipeline()

    raw_features = extract_features_from_dict(feature_dict)
    scaled_features = scaler.transform(raw_features)

    prediction = model.predict(scaled_features)[0]

    # Probabilities if supported by model (RandomForest, LogisticRegression)
    probabilities = {}
    if hasattr(model, 'predict_proba'):
        probs = model.predict_proba(scaled_features)[0]
        for cls_name, prob in zip(model.classes_, probs):
            probabilities[str(cls_name)] = round(float(prob) * 100, 2)

    confidence = max(probabilities.values()) if probabilities else 95.0

    # Extract feature importances if available
    importances = {}
    if hasattr(model, 'feature_importances_'):
        for feat, imp in zip(FEATURE_COLUMNS, model.feature_importances_):
            importances[feat] = round(float(imp) * 100, 2)

    return {
        'predicted_category': prediction,
        'confidence_percentage': confidence,
        'class_probabilities': probabilities,
        'feature_importances': importances,
        'model_name': eval_info.get('selected_model', 'Random Forest') if eval_info else 'Random Forest',
        'input_features': {col: round(float(raw_features[0][i]), 2) for i, col in enumerate(FEATURE_COLUMNS)}
    }

def predict_for_faculty(faculty_id: str) -> Dict[str, Any]:
    from backend.models.faculty import Faculty
    from backend.models.performance import Assessment

    faculty = Faculty.query.filter_by(faculty_id=faculty_id).first()
    if not faculty:
        raise ValueError(f"Faculty with ID {faculty_id} not found")

    latest_assessment = Assessment.query.filter_by(faculty_id=faculty_id)\
        .order_by(Assessment.assessed_at.desc()).first()

    features = extract_features_from_faculty(faculty, latest_assessment)
    prediction_result = predict_development_needs(features)
    prediction_result['faculty_id'] = faculty_id
    return prediction_result

def get_model_evaluation_metrics() -> Dict[str, Any]:
    _, _, eval_info = load_ml_pipeline()
    if not eval_info and os.path.exists(EVAL_FILE):
        with open(EVAL_FILE, 'r') as f:
            eval_info = json.load(f)
    return eval_info or {}
