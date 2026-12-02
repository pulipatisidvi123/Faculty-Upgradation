from flask import Blueprint, request, jsonify
from flask_jwt_extended import jwt_required, get_jwt_identity
from datetime import datetime
from backend.extensions import db
from backend.models.user import User
from backend.models.faculty import Faculty
from backend.models.gamification import Goal, GoalProgress
from backend.services.gamification_service import award_points, award_badge_if_eligible
from backend.services.audit_service import log_audit, create_notification

goals_bp = Blueprint('goals', __name__, url_prefix='/api/goals')

def get_faculty(user_id: int):
    user = User.query.get(user_id)
    return user.faculty_profile if user else None

@goals_bp.route('', methods=['GET'])
@jwt_required()
def get_goals():
    user_id = int(get_jwt_identity())
    faculty = get_faculty(user_id)
    if not faculty:
        return jsonify({'error': 'Faculty profile not found'}), 404

    goals = Goal.query.filter_by(faculty_id=faculty.faculty_id).order_by(Goal.deadline.asc()).all()
    return jsonify([g.to_dict() for g in goals]), 200

@goals_bp.route('', methods=['POST'])
@jwt_required()
def create_goal():
    user_id = int(get_jwt_identity())
    faculty = get_faculty(user_id)
    if not faculty:
        return jsonify({'error': 'Faculty profile not found'}), 404

    data = request.get_json() or {}
    title = data.get('title', '').strip()
    description = data.get('description', '')
    category = data.get('category', 'Teaching')
    goal_type = data.get('goal_type', 'Semester')
    target_metric = data.get('target_metric', '')
    deadline_str = data.get('deadline')

    if not title or not deadline_str:
        return jsonify({'error': 'Title and deadline are required'}), 400

    try:
        deadline = datetime.strptime(deadline_str, '%Y-%m-%d').date()
    except ValueError:
        return jsonify({'error': 'Deadline must be formatted as YYYY-MM-DD'}), 400

    goal = Goal(
        faculty_id=faculty.faculty_id,
        title=title,
        description=description,
        category=category,
        goal_type=goal_type,
        target_metric=target_metric,
        deadline=deadline,
        progress=0.0,
        status='Not Started'
    )
    db.session.add(goal)
    db.session.commit()

    log_audit(user_id, 'GOAL_CREATED', f"Created goal: {title}")
    return jsonify({
        'message': 'Goal created successfully',
        'goal': goal.to_dict()
    }), 201

@goals_bp.route('/<int:id>', methods=['PUT'])
@jwt_required()
def update_goal(id):
    user_id = int(get_jwt_identity())
    faculty = get_faculty(user_id)
    if not faculty:
        return jsonify({'error': 'Faculty profile not found'}), 404

    goal = Goal.query.filter_by(id=id, faculty_id=faculty.faculty_id).first()
    if not goal:
        return jsonify({'error': 'Goal not found'}), 404

    data = request.get_json() or {}
    if 'title' in data:
        goal.title = data['title'].strip()
    if 'description' in data:
        goal.description = data['description']
    if 'category' in data:
        goal.category = data['category']
    if 'goal_type' in data:
        goal.goal_type = data['goal_type']
    if 'target_metric' in data:
        goal.target_metric = data['target_metric']
    if 'deadline' in data:
        goal.deadline = datetime.strptime(data['deadline'], '%Y-%m-%d').date()

    if 'progress' in data:
        new_progress = float(data['progress'])
        was_completed = goal.status == 'Completed'
        goal.progress = min(100.0, max(0.0, new_progress))
        goal.check_status()

        if goal.status == 'Completed' and not was_completed:
            award_points(faculty.faculty_id, 'goal_completion', f"Completed goal: {goal.title}")
            award_badge_if_eligible(faculty.faculty_id, 'GOAL_ACHIEVER')

    db.session.commit()
    return jsonify({'message': 'Goal updated successfully', 'goal': goal.to_dict()}), 200

@goals_bp.route('/<int:id>/progress', methods=['POST'])
@jwt_required()
def log_goal_progress(id):
    user_id = int(get_jwt_identity())
    faculty = get_faculty(user_id)
    if not faculty:
        return jsonify({'error': 'Faculty profile not found'}), 404

    goal = Goal.query.filter_by(id=id, faculty_id=faculty.faculty_id).first()
    if not goal:
        return jsonify({'error': 'Goal not found'}), 404

    data = request.get_json() or {}
    increment = float(data.get('increment', 10.0))
    notes = data.get('notes', '')

    was_completed = goal.status == 'Completed'
    goal.progress = min(100.0, max(0.0, goal.progress + increment))
    goal.check_status()

    log_entry = GoalProgress(
        goal_id=goal.id,
        progress_increment=increment,
        notes=notes
    )
    db.session.add(log_entry)

    if goal.status == 'Completed' and not was_completed:
        award_points(faculty.faculty_id, 'goal_completion', f"Completed goal: {goal.title}")
        award_badge_if_eligible(faculty.faculty_id, 'GOAL_ACHIEVER')

    db.session.commit()

    return jsonify({
        'message': 'Goal progress logged',
        'goal': goal.to_dict()
    }), 200

@goals_bp.route('/<int:id>', methods=['DELETE'])
@jwt_required()
def delete_goal(id):
    user_id = int(get_jwt_identity())
    faculty = get_faculty(user_id)
    if not faculty:
        return jsonify({'error': 'Faculty profile not found'}), 404

    goal = Goal.query.filter_by(id=id, faculty_id=faculty.faculty_id).first()
    if not goal:
        return jsonify({'error': 'Goal not found'}), 404

    db.session.delete(goal)
    db.session.commit()
    log_audit(user_id, 'GOAL_DELETED', f"Deleted goal ID {id}")

    return jsonify({'message': 'Goal deleted successfully'}), 200
