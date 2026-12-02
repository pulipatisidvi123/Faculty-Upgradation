from flask import Blueprint, request, jsonify
from flask_jwt_extended import jwt_required, get_jwt_identity
from backend.extensions import db
from backend.models.user import User
from backend.models.faculty import Faculty
from backend.models.gamification import Badge, FacultyBadge, Reward, FacultyReward
from backend.services.gamification_service import get_leaderboard, evaluate_all_faculty_badges

achievements_bp = Blueprint('achievements', __name__, url_prefix='/api')

def get_faculty(user_id: int):
    user = User.query.get(user_id)
    return user.faculty_profile if user else None

@achievements_bp.route('/badges', methods=['GET'])
@jwt_required()
def get_badges():
    user_id = int(get_jwt_identity())
    faculty = get_faculty(user_id)

    all_badges = Badge.query.all()
    earned_badge_ids = {}
    if faculty:
        evaluate_all_faculty_badges(faculty.faculty_id)
        earned = FacultyBadge.query.filter_by(faculty_id=faculty.faculty_id).all()
        earned_badge_ids = {b.badge_id: b.awarded_at.isoformat() for b in earned}

    badge_list = []
    for b in all_badges:
        b_dict = b.to_dict()
        b_dict['is_earned'] = b.id in earned_badge_ids
        b_dict['awarded_at'] = earned_badge_ids.get(b.id)
        badge_list.append(b_dict)

    return jsonify({
        'total_available': len(all_badges),
        'earned_count': len(earned_badge_ids),
        'badges': badge_list
    }), 200

@achievements_bp.route('/rewards', methods=['GET'])
@jwt_required()
def get_rewards():
    user_id = int(get_jwt_identity())
    faculty = get_faculty(user_id)
    if not faculty:
        return jsonify({'error': 'Faculty profile not found'}), 404

    history = FacultyReward.query.filter_by(faculty_id=faculty.faculty_id)\
        .order_by(FacultyReward.awarded_at.desc()).all()

    rules = Reward.query.filter_by(is_active=True).all()

    return jsonify({
        'total_points': faculty.total_points,
        'points_history': [h.to_dict() for h in history],
        'reward_rules': [r.to_dict() for r in rules]
    }), 200

@achievements_bp.route('/leaderboard', methods=['GET'])
@jwt_required()
def get_faculty_leaderboard():
    data = get_leaderboard()
    return jsonify(data), 200
