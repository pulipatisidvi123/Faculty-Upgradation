from flask import Blueprint, request, jsonify
from flask_jwt_extended import jwt_required
from backend.ml.prediction import predict_development_needs, predict_for_faculty, get_model_evaluation_metrics

ml_bp = Blueprint('ml', __name__, url_prefix='/api/ml')

@ml_bp.route('/predict', methods=['POST'])
@jwt_required()
def run_prediction():
    data = request.get_json() or {}
    try:
        result = predict_development_needs(data)
        return jsonify(result), 200
    except Exception as e:
        return jsonify({'error': str(e)}), 400

@ml_bp.route('/faculty/<string:faculty_id>', methods=['GET'])
@jwt_required()
def predict_for_faculty_endpoint(faculty_id):
    try:
        result = predict_for_faculty(faculty_id)
        return jsonify(result), 200
    except ValueError as ve:
        return jsonify({'error': str(ve)}), 404
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@ml_bp.route('/evaluation', methods=['GET'])
def get_evaluation():
    try:
        metrics = get_model_evaluation_metrics()
        return jsonify(metrics), 200
    except Exception as e:
        return jsonify({'error': str(e)}), 500
