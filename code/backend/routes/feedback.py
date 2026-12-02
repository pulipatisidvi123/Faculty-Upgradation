from flask import Blueprint, request, jsonify
from flask_jwt_extended import jwt_required, get_jwt_identity
from backend.extensions import db
from backend.models.feedback import Feedback
from backend.models.user import User

feedback_bp = Blueprint('feedback', __name__, url_prefix='/api/feedback')

@feedback_bp.route('', methods=['POST'])
@jwt_required()
def submit_feedback():
    user_id = int(get_jwt_identity())
    data = request.get_json() or {}

    target_type = data.get('target_type', 'System')  # Course, Training, System, Recommendation
    target_id = data.get('target_id')
    rating = int(data.get('rating', 5))
    comments = data.get('comments', '').strip()

    feedback = Feedback(
        user_id=user_id,
        target_type=target_type,
        target_id=target_id,
        rating=max(1, min(5, rating)),
        comments=comments
    )
    db.session.add(feedback)
    db.session.commit()

    return jsonify({'message': 'Thank you! Your feedback has been recorded.', 'feedback': feedback.to_dict()}), 201

@feedback_bp.route('/summary', methods=['GET'])
@jwt_required()
def get_feedback_summary():
    user_id = int(get_jwt_identity())
    user = User.query.get(user_id)
    if not user or user.role not in ['ADMIN', 'SUPER_ADMIN']:
        return jsonify({'error': 'Unauthorized: Admin access required'}), 403

    all_feedback = Feedback.query.order_by(Feedback.created_at.desc()).limit(100).all()
    avg_rating = round(sum(f.rating for f in all_feedback) / max(1, len(all_feedback)), 1) if all_feedback else 5.0

    return jsonify({
        'total_feedback': len(all_feedback),
        'average_rating': avg_rating,
        'feedback_list': [f.to_dict() for f in all_feedback]
    }), 200
