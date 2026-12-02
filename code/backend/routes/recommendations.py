from flask import Blueprint, request, jsonify
from flask_jwt_extended import jwt_required, get_jwt_identity
from backend.extensions import db
from backend.models.user import User
from backend.models.faculty import Faculty
from backend.models.recommendation import Recommendation
from backend.models.capacity import TrainingRecord
from backend.services.recommendation_engine import generate_personalized_recommendations
from backend.services.audit_service import log_audit

recommendations_bp = Blueprint('recommendations', __name__, url_prefix='/api/recommendations')

def get_faculty(user_id: int):
    user = User.query.get(user_id)
    return user.faculty_profile if user else None

@recommendations_bp.route('', methods=['GET'])
@jwt_required()
def get_recommendations():
    user_id = int(get_jwt_identity())
    faculty = get_faculty(user_id)
    if not faculty:
        return jsonify({'error': 'Faculty profile not found'}), 404

    recs = Recommendation.query.filter_by(faculty_id=faculty.faculty_id, status='Suggested')\
        .order_by(Recommendation.recommendation_score.desc()).all()

    if not recs:
        # Generate on first visit or if none active
        recs_data = generate_personalized_recommendations(faculty.faculty_id)
        return jsonify(recs_data), 200

    return jsonify([r.to_dict() for r in recs]), 200

@recommendations_bp.route('/refresh', methods=['POST'])
@jwt_required()
def refresh_recommendations():
    user_id = int(get_jwt_identity())
    faculty = get_faculty(user_id)
    if not faculty:
        return jsonify({'error': 'Faculty profile not found'}), 404

    recs_data = generate_personalized_recommendations(faculty.faculty_id)
    return jsonify({
        'message': 'Personalized recommendations refreshed successfully',
        'recommendations': recs_data
    }), 200

@recommendations_bp.route('/<int:id>/accept', methods=['POST'])
@jwt_required()
def accept_recommendation(id):
    user_id = int(get_jwt_identity())
    faculty = get_faculty(user_id)
    if not faculty:
        return jsonify({'error': 'Faculty profile not found'}), 404

    rec = Recommendation.query.filter_by(id=id, faculty_id=faculty.faculty_id).first()
    if not rec:
        return jsonify({'error': 'Recommendation not found'}), 404

    rec.status = 'Accepted'

    # Automatically create TrainingRecord for course enrollment
    course = rec.course
    if course:
        existing_training = TrainingRecord.query.filter_by(
            faculty_id=faculty.faculty_id,
            course_id=course.id
        ).first()

        if not existing_training:
            training = TrainingRecord(
                faculty_id=faculty.faculty_id,
                course_id=course.id,
                title=course.title,
                provider=course.provider,
                category=course.category,
                duration_hours=course.duration_hours,
                completion_status='In Progress'
            )
            db.session.add(training)

    db.session.commit()
    log_audit(user_id, 'ACCEPT_RECOMMENDATION', f"Accepted recommendation for {course.title if course else id}")

    return jsonify({
        'message': 'Recommendation accepted and course enrollment initialized',
        'recommendation': rec.to_dict()
    }), 200

@recommendations_bp.route('/<int:id>/dismiss', methods=['POST'])
@jwt_required()
def dismiss_recommendation(id):
    user_id = int(get_jwt_identity())
    faculty = get_faculty(user_id)
    if not faculty:
        return jsonify({'error': 'Faculty profile not found'}), 404

    rec = Recommendation.query.filter_by(id=id, faculty_id=faculty.faculty_id).first()
    if not rec:
        return jsonify({'error': 'Recommendation not found'}), 404

    rec.status = 'Dismissed'
    db.session.commit()

    return jsonify({'message': 'Recommendation dismissed', 'id': id}), 200
