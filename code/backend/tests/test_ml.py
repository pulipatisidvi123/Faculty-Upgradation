from backend.ml.preprocessing import extract_features_from_dict, FEATURE_COLUMNS
from backend.ml.prediction import predict_development_needs, get_model_evaluation_metrics

def test_feature_extraction():
    data = {
        'teaching_score': 85.0,
        'research_score': 65.0,
        'training_score': 70.0,
        'activity_score': 80.0,
        'avg_skill_level': 75.0,
        'experience_years': 5.0,
        'training_hours': 35.0,
        'research_outputs': 4.0,
        'student_feedback': 88.0
    }
    features = extract_features_from_dict(data)
    assert features.shape == (1, len(FEATURE_COLUMNS))
    assert features[0][0] == 85.0

def test_ml_prediction_pipeline():
    sample_input = {
        'teaching_score': 80.0,
        'research_score': 35.0,
        'training_score': 60.0,
        'activity_score': 65.0,
        'avg_skill_level': 65.0,
        'experience_years': 4.0,
        'training_hours': 15.0,
        'research_outputs': 1.0,
        'student_feedback': 82.0
    }
    result = predict_development_needs(sample_input)
    assert 'predicted_category' in result
    assert isinstance(result['predicted_category'], str)
    assert 'confidence_percentage' in result
    assert 0 <= result['confidence_percentage'] <= 100
    assert 'class_probabilities' in result
    assert 'feature_importances' in result
    assert 'model_name' in result

def test_model_evaluation_metrics():
    eval_metrics = get_model_evaluation_metrics()
    assert 'metrics_comparison' in eval_metrics or 'selected_model' in eval_metrics
