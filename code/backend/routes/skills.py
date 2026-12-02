from flask import Blueprint, request, jsonify
from flask_jwt_extended import jwt_required, get_jwt_identity
from backend.extensions import db
from backend.models.user import User
from backend.models.faculty import Faculty
from backend.models.skill import Skill, FacultySkill, SKILL_CATEGORIES
from backend.services.skill_gap_detector import detect_skill_gaps
from backend.services.recommendation_engine import generate_personalized_recommendations
from backend.services.gamification_service import award_badge_if_eligible
from backend.services.audit_service import log_audit

skills_bp = Blueprint('skills', __name__, url_prefix='/api/skills')

def get_faculty(user_id: int):
    user = User.query.get(user_id)
    return user.faculty_profile if user else None

@skills_bp.route('', methods=['GET'])
def get_all_skills():
    skills = Skill.query.order_by(Skill.category, Skill.name).all()
    return jsonify({
        'categories': SKILL_CATEGORIES,
        'skills': [s.to_dict() for s in skills]
    }), 200

@skills_bp.route('/my-skills', methods=['GET'])
@jwt_required()
def get_my_skills():
    user_id = int(get_jwt_identity())
    faculty = get_faculty(user_id)
    if not faculty:
        return jsonify({'error': 'Faculty profile not found'}), 404

    faculty_skills = FacultySkill.query.filter_by(faculty_id=faculty.faculty_id).all()
    return jsonify([fs.to_dict() for fs in faculty_skills]), 200

@skills_bp.route('/my-skills', methods=['POST'])
@jwt_required()
def add_or_update_faculty_skill():
    user_id = int(get_jwt_identity())
    faculty = get_faculty(user_id)
    if not faculty:
        return jsonify({'error': 'Faculty profile not found'}), 404

    data = request.get_json() or {}
    skill_id = data.get('skill_id')
    skill_name = data.get('skill_name')
    category = data.get('category', 'Emerging Technologies')
    level = float(data.get('level', 50.0))

    if not skill_id and not skill_name:
        return jsonify({'error': 'skill_id or skill_name is required'}), 400

    if not skill_id and skill_name:
        skill = Skill.query.filter_by(name=skill_name.strip()).first()
        if not skill:
            skill = Skill(name=skill_name.strip(), category=category)
            db.session.add(skill)
            db.session.flush()
        skill_id = skill.id

    fs = FacultySkill.query.filter_by(faculty_id=faculty.faculty_id, skill_id=skill_id).first()
    if not fs:
        fs = FacultySkill(faculty_id=faculty.faculty_id, skill_id=skill_id)
        db.session.add(fs)

    fs.update_level(level)
    db.session.commit()

    if fs.level >= 75.0:
        award_badge_if_eligible(faculty.faculty_id, 'SKILL_IMPROVER')

    # Refresh recommendations based on new skill profile
    generate_personalized_recommendations(faculty.faculty_id)
    log_audit(user_id, 'SKILL_UPDATED', f"Updated skill {fs.skill.name if fs.skill else skill_id} to level {fs.level}")

    return jsonify({
        'message': 'Skill updated successfully',
        'skill': fs.to_dict()
    }), 200

@skills_bp.route('/my-skills/<int:id>', methods=['PUT'])
@jwt_required()
def update_faculty_skill_level(id):
    user_id = int(get_jwt_identity())
    faculty = get_faculty(user_id)
    if not faculty:
        return jsonify({'error': 'Faculty profile not found'}), 404

    fs = FacultySkill.query.filter_by(id=id, faculty_id=faculty.faculty_id).first()
    if not fs:
        return jsonify({'error': 'Faculty skill record not found'}), 404

    data = request.get_json() or {}
    level = float(data.get('level', fs.level))
    fs.update_level(level)
    db.session.commit()

    if fs.level >= 75.0:
        award_badge_if_eligible(faculty.faculty_id, 'SKILL_IMPROVER')

    generate_personalized_recommendations(faculty.faculty_id)
    return jsonify({'message': 'Skill updated', 'skill': fs.to_dict()}), 200

@skills_bp.route('/gaps', methods=['GET'])
@jwt_required()
def get_faculty_skill_gaps():
    user_id = int(get_jwt_identity())
    faculty = get_faculty(user_id)
    if not faculty:
        return jsonify({'error': 'Faculty profile not found'}), 404

    gaps = detect_skill_gaps(faculty.faculty_id)
    return jsonify({
        'faculty_id': faculty.faculty_id,
        'total_gaps': len(gaps),
        'high_priority_count': sum(1 for g in gaps if g['priority'] == 'HIGH PRIORITY'),
        'gaps': gaps
    }), 200
