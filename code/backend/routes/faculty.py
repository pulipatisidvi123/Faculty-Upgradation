from flask import Blueprint, request, jsonify
from flask_jwt_extended import jwt_required, get_jwt_identity
from datetime import datetime
from backend.extensions import db
from backend.models.user import User
from backend.models.faculty import Faculty
from backend.models.performance import Assessment, PerformanceHistory
from backend.models.capacity import TrainingRecord
from backend.models.gamification import Goal, FacultyBadge
from backend.models.recommendation import Recommendation
from backend.services.skill_gap_detector import detect_skill_gaps
from backend.services.gamification_service import evaluate_all_faculty_badges
from backend.services.audit_service import log_audit

faculty_bp = Blueprint('faculty', __name__, url_prefix='/api/faculty')

def get_current_faculty(user_id: int):
    user = User.query.get(user_id)
    if not user or not user.faculty_profile:
        return None
    return user.faculty_profile

@faculty_bp.route('/profile', methods=['GET'])
@jwt_required()
def get_profile():
    user_id = int(get_jwt_identity())
    faculty = get_current_faculty(user_id)
    if not faculty:
        return jsonify({'error': 'Faculty profile not found'}), 404
    return jsonify(faculty.to_dict(include_details=True)), 200

@faculty_bp.route('/profile', methods=['PUT'])
@jwt_required()
def update_profile():
    user_id = int(get_jwt_identity())
    faculty = get_current_faculty(user_id)
    if not faculty:
        return jsonify({'error': 'Faculty profile not found'}), 404

    data = request.get_json() or {}
    
    # Update User name if provided
    if 'name' in data and data['name'].strip():
        faculty.user.name = data['name'].strip()

    if 'designation' in data:
        faculty.designation = data['designation']
    if 'qualification' in data:
        faculty.qualification = data['qualification']
    if 'experience' in data:
        faculty.experience = float(data['experience'])
    if 'department_id' in data:
        faculty.department_id = data['department_id']
    if 'research_interests' in data:
        faculty.research_interests = data['research_interests']
    if 'bio' in data:
        faculty.bio = data['bio']
    if 'profile_photo' in data:
        faculty.profile_photo = data['profile_photo']

    faculty.updated_at = datetime.utcnow()
    db.session.commit()

    log_audit(user_id, 'PROFILE_UPDATE', 'Faculty updated profile information')
    return jsonify({
        'message': 'Profile updated successfully',
        'faculty': faculty.to_dict(include_details=True)
    }), 200

@faculty_bp.route('/dashboard', methods=['GET'])
@jwt_required()
def get_dashboard():
    user_id = int(get_jwt_identity())
    faculty = get_current_faculty(user_id)
    if not faculty:
        return jsonify({'error': 'Faculty profile not found'}), 404

    # Trigger automatic badge check on dashboard visit
    evaluate_all_faculty_badges(faculty.faculty_id)

    # 1. Latest assessment & Category Scores
    latest_assessment = Assessment.query.filter_by(faculty_id=faculty.faculty_id)\
        .order_by(Assessment.assessed_at.desc()).first()

    has_assessment = latest_assessment is not None

    # 2. Historical performance trend for charts (only if assessed)
    history = PerformanceHistory.query.filter_by(faculty_id=faculty.faculty_id)\
        .order_by(PerformanceHistory.recorded_at.asc()).all() if has_assessment else []

    # 3. Priority skill gaps (only if assessed)
    gaps = detect_skill_gaps(faculty.faculty_id) if has_assessment else []

    # 4. Top recommendations (only if assessed)
    recommendations = Recommendation.query.filter_by(faculty_id=faculty.faculty_id, status='Suggested')\
        .order_by(Recommendation.recommendation_score.desc()).limit(4).all() if has_assessment else []

    # 5. Goals summary
    goals = Goal.query.filter_by(faculty_id=faculty.faculty_id).order_by(Goal.deadline.asc()).all()
    completed_goals = sum(1 for g in goals if g.status == 'Completed')

    # 6. Badges
    badges = FacultyBadge.query.filter_by(faculty_id=faculty.faculty_id).all()

    # 7. Training stats
    trainings = TrainingRecord.query.filter_by(faculty_id=faculty.faculty_id).all()
    completed_trainings = sum(1 for t in trainings if t.completion_status == 'Completed')
    total_training_hours = sum(t.duration_hours for t in trainings if t.completion_status == 'Completed')

    # Calculate average comparison
    all_assessments = Assessment.query.all()
    university_avg_score = round(sum(a.overall_score for a in all_assessments) / max(1, len(all_assessments)), 1) if all_assessments else 70.0

    has_assessment = latest_assessment is not None

    return jsonify({
        'faculty': faculty.to_dict(),
        'performance': {
            'has_assessment': has_assessment,
            'assessment_required': not has_assessment,
            'latest': latest_assessment.to_dict() if latest_assessment else None,
            'overall_score': latest_assessment.overall_score if latest_assessment else None,
            'performance_level': latest_assessment.performance_level if latest_assessment else 'Assessment Not Completed',
            'teaching_score': latest_assessment.teaching_score if latest_assessment else None,
            'research_score': latest_assessment.research_score if latest_assessment else None,
            'training_score': latest_assessment.training_score if latest_assessment else None,
            'activity_score': latest_assessment.activity_score if latest_assessment else None,
            'university_avg_score': university_avg_score,
            'improvement_pct': history[-1].improvement_pct if history else 0.0
        },
        'history': [h.to_dict() for h in history] if has_assessment else [],
        'skill_gaps': gaps[:5] if has_assessment else [],
        'total_gaps_count': len(gaps) if has_assessment else 0,
        'recommendations': [r.to_dict() for r in recommendations] if has_assessment else [],
        'goals': {
            'total': len(goals),
            'completed': completed_goals,
            'in_progress': sum(1 for g in goals if g.status == 'In Progress'),
            'list': [g.to_dict() for g in goals[:4]]
        },
        'achievements': {
            'total_points': faculty.total_points,
            'badges_count': len(badges),
            'badges': [b.to_dict() for b in badges[:6]]
        },
        'training_summary': {
            'completed_count': completed_trainings,
            'total_hours': total_training_hours
        }
    }), 200
