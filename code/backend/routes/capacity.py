from flask import Blueprint, request, jsonify
from flask_jwt_extended import jwt_required, get_jwt_identity
from datetime import datetime
from backend.extensions import db
from backend.models.user import User
from backend.models.faculty import Faculty
from backend.models.course import Course, CourseSkill
from backend.models.capacity import TrainingRecord
from backend.models.skill import FacultySkill
from backend.services.gamification_service import award_points, award_badge_if_eligible, evaluate_all_faculty_badges
from backend.services.recommendation_engine import generate_personalized_recommendations
from backend.services.audit_service import log_audit, create_notification

capacity_bp = Blueprint('capacity', __name__, url_prefix='/api')

def get_faculty(user_id: int):
    user = User.query.get(user_id)
    return user.faculty_profile if user else None

@capacity_bp.route('/courses', methods=['GET'])
def get_courses():
    category = request.args.get('category')
    level = request.args.get('level')
    search = request.args.get('search')

    query = Course.query
    if category:
        query = query.filter_by(category=category)
    if level:
        query = query.filter_by(level=level)
    if search:
        query = query.filter(Course.title.ilike(f"%{search}%") | Course.provider.ilike(f"%{search}%"))

    courses = query.order_by(Course.created_at.desc()).all()
    return jsonify([c.to_dict() for c in courses]), 200

@capacity_bp.route('/training/my-training', methods=['GET'])
@jwt_required()
def get_my_trainings():
    user_id = int(get_jwt_identity())
    faculty = get_faculty(user_id)
    if not faculty:
        return jsonify({'error': 'Faculty profile not found'}), 404

    trainings = TrainingRecord.query.filter_by(faculty_id=faculty.faculty_id)\
        .order_by(TrainingRecord.created_at.desc()).all()

    return jsonify([t.to_dict() for t in trainings]), 200

@capacity_bp.route('/training/enroll', methods=['POST'])
@jwt_required()
def enroll_in_course():
    user_id = int(get_jwt_identity())
    faculty = get_faculty(user_id)
    if not faculty:
        return jsonify({'error': 'Faculty profile not found'}), 404

    data = request.get_json() or {}
    course_id = data.get('course_id')
    if not course_id:
        return jsonify({'error': 'course_id is required'}), 400

    course = Course.query.get(course_id)
    if not course:
        return jsonify({'error': 'Course not found'}), 404

    # Check if already enrolled
    existing = TrainingRecord.query.filter_by(
        faculty_id=faculty.faculty_id,
        course_id=course.id
    ).first()
    if existing:
        return jsonify({'message': 'Already enrolled in this course', 'training': existing.to_dict()}), 200

    record = TrainingRecord(
        faculty_id=faculty.faculty_id,
        course_id=course.id,
        title=course.title,
        provider=course.provider,
        category=course.category,
        start_date=datetime.utcnow().date(),
        duration_hours=course.duration_hours,
        completion_status='In Progress',
        score=0.0
    )
    db.session.add(record)
    db.session.commit()

    log_audit(user_id, 'COURSE_ENROLL', f"Enrolled in course {course.title}")
    create_notification(
        user_id=user_id,
        title="Enrolled in Course",
        message=f"You successfully enrolled in '{course.title}'. Happy learning!",
        notif_type="info",
        link="/faculty/capacity-building"
    )

    return jsonify({
        'message': 'Successfully enrolled in course',
        'training': record.to_dict()
    }), 201

@capacity_bp.route('/training/progress', methods=['PUT'])
@jwt_required()
def update_training_progress():
    user_id = int(get_jwt_identity())
    faculty = get_faculty(user_id)
    if not faculty:
        return jsonify({'error': 'Faculty profile not found'}), 404

    data = request.get_json() or {}
    training_id = data.get('training_id')
    if not training_id:
        return jsonify({'error': 'training_id is required'}), 400

    record = TrainingRecord.query.filter_by(id=training_id, faculty_id=faculty.faculty_id).first()
    if not record:
        return jsonify({'error': 'Training record not found'}), 404

    status = data.get('completion_status', record.completion_status)
    score = float(data.get('score', record.score))
    certificate_url = data.get('certificate_url', record.certificate_url)

    was_completed = record.completion_status == 'Completed'
    record.completion_status = status
    record.score = score
    if certificate_url:
        record.certificate_url = certificate_url

    if status == 'Completed' and not was_completed:
        record.end_date = datetime.utcnow().date()
        # Award completion points
        if record.category in ['Certification']:
            award_points(faculty.faculty_id, 'certification', f"Completed certification: {record.title}")
        elif record.category in ['Workshop']:
            award_points(faculty.faculty_id, 'workshop', f"Participated in workshop: {record.title}")
        else:
            award_points(faculty.faculty_id, 'course_completion', f"Completed course: {record.title}")

        # Update skills covered by course
        if record.course_id:
            course_skills = CourseSkill.query.filter_by(course_id=record.course_id).all()
            for cs in course_skills:
                f_skill = FacultySkill.query.filter_by(faculty_id=faculty.faculty_id, skill_id=cs.skill_id).first()
                if f_skill:
                    f_skill.update_level(min(100.0, f_skill.level + cs.target_gain))
                else:
                    new_fs = FacultySkill(faculty_id=faculty.faculty_id, skill_id=cs.skill_id)
                    new_fs.update_level(cs.target_gain)
                    db.session.add(new_fs)

        evaluate_all_faculty_badges(faculty.faculty_id)
        generate_personalized_recommendations(faculty.faculty_id)

    db.session.commit()
    log_audit(user_id, 'TRAINING_PROGRESS', f"Updated training {record.title} to {status}")

    return jsonify({
        'message': 'Training progress updated successfully',
        'training': record.to_dict()
    }), 200

@capacity_bp.route('/training/record-external', methods=['POST'])
@jwt_required()
def record_external_training():
    user_id = int(get_jwt_identity())
    faculty = get_faculty(user_id)
    if not faculty:
        return jsonify({'error': 'Faculty profile not found'}), 404

    data = request.get_json() or {}
    title = data.get('title', '').strip()
    provider = data.get('provider', '').strip()
    category = data.get('category', 'FDP')
    duration_hours = float(data.get('duration_hours', 15.0))
    completion_status = data.get('completion_status', 'Completed')
    certificate_url = data.get('certificate_url')
    score = float(data.get('score', 80.0))

    if not title or not provider:
        return jsonify({'error': 'Title and provider are required'}), 400

    record = TrainingRecord(
        faculty_id=faculty.faculty_id,
        title=title,
        provider=provider,
        category=category,
        start_date=datetime.utcnow().date(),
        end_date=datetime.utcnow().date() if completion_status == 'Completed' else None,
        duration_hours=duration_hours,
        completion_status=completion_status,
        certificate_url=certificate_url,
        score=score
    )
    db.session.add(record)
    db.session.commit()

    if completion_status == 'Completed':
        if category == 'Certification':
            award_points(faculty.faculty_id, 'certification', f"External certification: {title}")
        elif category == 'Workshop':
            award_points(faculty.faculty_id, 'workshop', f"External workshop: {title}")
        else:
            award_points(faculty.faculty_id, 'course_completion', f"Completed {category}: {title}")

        evaluate_all_faculty_badges(faculty.faculty_id)

    log_audit(user_id, 'RECORD_EXTERNAL_TRAINING', f"Recorded {category}: {title}")
    return jsonify({
        'message': 'Training program recorded successfully',
        'training': record.to_dict()
    }), 201
