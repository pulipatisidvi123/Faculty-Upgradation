from flask import Blueprint, request, jsonify
from flask_jwt_extended import jwt_required, get_jwt_identity
from datetime import datetime
from backend.extensions import db
from backend.models.user import User
from backend.models.faculty import Faculty
from backend.models.department import Department
from backend.models.performance import (
    Assessment,
    PerformanceWeights,
    PerformanceHistory,
    TeachingRecord,
    ResearchRecord,
    ActivityRecord
)
from backend.models.skill import Skill, FacultySkill, SKILL_CATEGORIES
from backend.models.capacity import TrainingRecord
from backend.models.course import Course, CourseSkill
from backend.models.gamification import Badge, Reward
from backend.models.recommendation import Recommendation
from backend.models.audit import AuditLog
from backend.models.settings import SystemSetting
from backend.services.skill_gap_detector import detect_skill_gaps
from backend.services.performance_calculator import get_current_weights
from backend.services.audit_service import log_audit

admin_bp = Blueprint('admin', __name__, url_prefix='/api/admin')

def require_admin(user_id: int):
    user = User.query.get(user_id)
    if not user or user.role not in ['ADMIN', 'SUPER_ADMIN']:
        return None
    return user

@admin_bp.route('/faculty', methods=['GET'])
@jwt_required()
def get_faculty_directory():
    user_id = int(get_jwt_identity())
    if not require_admin(user_id):
        return jsonify({'error': 'Unauthorized: Admin access required'}), 403

    search = request.args.get('search', '').strip()
    dept_id = request.args.get('department_id')
    designation = request.args.get('designation')
    perf_level = request.args.get('performance_level')
    skill_gap = request.args.get('skill_gap')

    query = Faculty.query

    if dept_id:
        query = query.filter(Faculty.department_id == dept_id)
    if designation:
        query = query.filter(Faculty.designation == designation)
    if search:
        query = query.join(User).filter(
            (Faculty.faculty_id.ilike(f"%{search}%")) |
            (User.name.ilike(f"%{search}%")) |
            (User.email.ilike(f"%{search}%")) |
            (Faculty.designation.ilike(f"%{search}%"))
        )

    all_faculty = query.all()
    results = []

    for f in all_faculty:
        latest = Assessment.query.filter_by(faculty_id=f.faculty_id)\
            .order_by(Assessment.assessed_at.desc()).first()
        gaps = detect_skill_gaps(f.faculty_id)

        # Filter by performance level if requested
        if perf_level:
            if perf_level == 'Assessment Not Completed':
                if latest:
                    continue
            elif not latest or latest.performance_level != perf_level:
                continue

        # Filter by skill gap keyword if requested
        if skill_gap:
            has_gap = any(skill_gap.lower() in g['skill_name'].lower() for g in gaps)
            if not has_gap:
                continue

        results.append({
            'faculty_id': f.faculty_id,
            'user_id': f.user_id,
            'name': f.user.name if f.user else "N/A",
            'email': f.user.email if f.user else "N/A",
            'department_id': f.department_id,
            'department_name': f.department.name if f.department else "N/A",
            'department_code': f.department.code if f.department else "N/A",
            'designation': f.designation,
            'experience': f.experience,
            'total_points': f.total_points,
            'latest_assessment': latest.to_dict() if latest else None,
            'skill_gaps_count': len(gaps),
            'high_priority_gaps': [g['skill_name'] for g in gaps if g['priority'] == 'HIGH PRIORITY']
        })

    return jsonify({
        'total': len(results),
        'faculty': results
    }), 200

@admin_bp.route('/faculty/<string:faculty_id>', methods=['GET'])
@jwt_required()
def get_faculty_detail(faculty_id):
    user_id = int(get_jwt_identity())
    if not require_admin(user_id):
        return jsonify({'error': 'Unauthorized: Admin access required'}), 403

    faculty = Faculty.query.filter_by(faculty_id=faculty_id).first()
    if not faculty:
        return jsonify({'error': 'Faculty not found'}), 404

    latest_assessment = Assessment.query.filter_by(faculty_id=faculty_id)\
        .order_by(Assessment.assessed_at.desc()).first()
    
    history = PerformanceHistory.query.filter_by(faculty_id=faculty_id)\
        .order_by(PerformanceHistory.recorded_at.asc()).all()

    skills = FacultySkill.query.filter_by(faculty_id=faculty_id).all()
    gaps = detect_skill_gaps(faculty_id)
    trainings = TrainingRecord.query.filter_by(faculty_id=faculty_id).all()
    recs = Recommendation.query.filter_by(faculty_id=faculty_id).all()
    badges = faculty.earned_badges.all()
    goals = faculty.goals.all()

    return jsonify({
        'faculty': faculty.to_dict(include_details=True),
        'latest_assessment': latest_assessment.to_dict() if latest_assessment else None,
        'history': [h.to_dict() for h in history],
        'skills': [s.to_dict() for s in skills],
        'skill_gaps': gaps,
        'trainings': [t.to_dict() for t in trainings],
        'recommendations': [r.to_dict() for r in recs],
        'badges': [b.to_dict() for b in badges],
        'goals': [g.to_dict() for g in goals]
    }), 200

@admin_bp.route('/statistics', methods=['GET'])
@jwt_required()
def get_university_statistics():
    user_id = int(get_jwt_identity())
    if not require_admin(user_id):
        return jsonify({'error': 'Unauthorized: Admin access required'}), 403

    total_faculty = Faculty.query.count()
    all_assessments = Assessment.query.all()

    if all_assessments:
        avg_performance = round(sum(a.overall_score for a in all_assessments) / len(all_assessments), 2)
        avg_teaching = round(sum(a.teaching_score for a in all_assessments) / len(all_assessments), 2)
        avg_research = round(sum(a.research_score for a in all_assessments) / len(all_assessments), 2)
        avg_training = round(sum(a.training_score for a in all_assessments) / len(all_assessments), 2)
        avg_activity = round(sum(a.activity_score for a in all_assessments) / len(all_assessments), 2)
    else:
        avg_performance = avg_teaching = avg_research = avg_training = avg_activity = 0.0

    # Training completion rate
    total_trainings = TrainingRecord.query.count()
    completed_trainings = TrainingRecord.query.filter_by(completion_status='Completed').count()
    training_completion_rate = round((completed_trainings / max(1, total_trainings)) * 100.0, 1)

    # Performance level distribution
    perf_distribution = {
        'Excellent': 0,
        'Very Good': 0,
        'Good': 0,
        'Needs Improvement': 0,
        'Critical Improvement Needed': 0
    }
    needing_improvement_count = 0
    faculty_summary_list = []

    for f in Faculty.query.all():
        latest = Assessment.query.filter_by(faculty_id=f.faculty_id)\
            .order_by(Assessment.assessed_at.desc()).first()
        if latest:
            level = latest.performance_level
            perf_distribution[level] = perf_distribution.get(level, 0) + 1
            if level in ['Needs Improvement', 'Critical Improvement Needed']:
                needing_improvement_count += 1
            faculty_summary_list.append({
                'faculty_id': f.faculty_id,
                'name': f.user.name if f.user else "Faculty",
                'department': f.department.name if f.department else "N/A",
                'overall_score': latest.overall_score,
                'performance_level': latest.performance_level
            })

    # Sort top performers
    faculty_summary_list.sort(key=lambda x: x['overall_score'], reverse=True)
    top_performing_faculty = faculty_summary_list[:5]

    # Department-wise averages
    departments = Department.query.all()
    dept_stats = []
    for d in departments:
        fac_in_dept = Faculty.query.filter_by(department_id=d.id).all()
        dept_scores = []
        for f in fac_in_dept:
            ass = Assessment.query.filter_by(faculty_id=f.faculty_id)\
                .order_by(Assessment.assessed_at.desc()).first()
            if ass:
                dept_scores.append(ass.overall_score)
        
        dept_stats.append({
            'department_id': d.id,
            'name': d.name,
            'code': d.code,
            'faculty_count': len(fac_in_dept),
            'avg_score': round(sum(dept_scores) / max(1, len(dept_scores)), 2) if dept_scores else 0.0
        })

    # Most common skill gaps university-wide
    gap_counter = {}
    for f in Faculty.query.all():
        for gap in detect_skill_gaps(f.faculty_id):
            s_name = gap['skill_name']
            gap_counter[s_name] = gap_counter.get(s_name, 0) + 1

    common_gaps = [{'skill': k, 'count': v} for k, v in sorted(gap_counter.items(), key=lambda x: x[1], reverse=True)[:6]]

    return jsonify({
        'total_faculty': total_faculty,
        'average_performance': avg_performance,
        'average_teaching': avg_teaching,
        'average_research': avg_research,
        'average_training': avg_training,
        'average_activity': avg_activity,
        'needing_improvement_count': needing_improvement_count,
        'training_completion_rate': training_completion_rate,
        'total_trainings': total_trainings,
        'completed_trainings': completed_trainings,
        'performance_distribution': perf_distribution,
        'top_performing_faculty': top_performing_faculty,
        'department_statistics': dept_stats,
        'common_skill_gaps': common_gaps
    }), 200

@admin_bp.route('/departments', methods=['GET'])
@jwt_required()
def get_department_analytics():
    user_id = int(get_jwt_identity())
    if not require_admin(user_id):
        return jsonify({'error': 'Unauthorized: Admin access required'}), 403

    departments = Department.query.all()
    results = []

    for d in departments:
        faculties = Faculty.query.filter_by(department_id=d.id).all()
        t_scores, r_scores, tr_scores, a_scores, o_scores = [], [], [], [], []
        dept_gap_counter = {}

        for f in faculties:
            latest = Assessment.query.filter_by(faculty_id=f.faculty_id)\
                .order_by(Assessment.assessed_at.desc()).first()
            if latest:
                t_scores.append(latest.teaching_score)
                r_scores.append(latest.research_score)
                tr_scores.append(latest.training_score)
                a_scores.append(latest.activity_score)
                o_scores.append(latest.overall_score)

            for g in detect_skill_gaps(f.faculty_id):
                dept_gap_counter[g['skill_name']] = dept_gap_counter.get(g['skill_name'], 0) + 1

        top_gaps = [{'skill': k, 'count': v} for k, v in sorted(dept_gap_counter.items(), key=lambda x: x[1], reverse=True)[:3]]

        results.append({
            'department_id': d.id,
            'name': d.name,
            'code': d.code,
            'faculty_count': len(faculties),
            'avg_overall': round(sum(o_scores)/len(o_scores), 2) if o_scores else 0.0,
            'avg_teaching': round(sum(t_scores)/len(t_scores), 2) if t_scores else 0.0,
            'avg_research': round(sum(r_scores)/len(r_scores), 2) if r_scores else 0.0,
            'avg_training': round(sum(tr_scores)/len(tr_scores), 2) if tr_scores else 0.0,
            'avg_activity': round(sum(a_scores)/len(a_scores), 2) if a_scores else 0.0,
            'top_skill_gaps': top_gaps
        })

    return jsonify(results), 200

@admin_bp.route('/settings/weights', methods=['GET', 'PUT'])
@jwt_required()
def manage_performance_weights():
    user_id = int(get_jwt_identity())
    if not require_admin(user_id):
        return jsonify({'error': 'Unauthorized: Admin access required'}), 403

    weights = get_current_weights()

    if request.method == 'PUT':
        data = request.get_json() or {}
        t_w = float(data.get('teaching_weight', weights.teaching_weight))
        r_w = float(data.get('research_weight', weights.research_weight))
        tr_w = float(data.get('training_weight', weights.training_weight))
        a_w = float(data.get('activity_weight', weights.activity_weight))

        # Validate weights sum to 1.0 (allow minor float rounding tolerance)
        total_sum = round(t_w + r_w + tr_w + a_w, 2)
        if total_sum != 1.00:
            return jsonify({'error': f'Performance weights must sum exactly to 1.00 (current sum: {total_sum})'}), 400

        weights.teaching_weight = t_w
        weights.research_weight = r_w
        weights.training_weight = tr_w
        weights.activity_weight = a_w
        weights.updated_by = user_id
        weights.updated_at = datetime.utcnow()
        db.session.commit()

        log_audit(user_id, 'UPDATE_WEIGHTS', f"Updated performance weights: T={t_w}, R={r_w}, Tr={tr_w}, A={a_w}")
        return jsonify({'message': 'Performance weights updated successfully', 'weights': weights.to_dict()}), 200

    return jsonify(weights.to_dict()), 200

@admin_bp.route('/settings/leaderboard', methods=['PUT'])
@jwt_required()
def toggle_leaderboard():
    user_id = int(get_jwt_identity())
    if not require_admin(user_id):
        return jsonify({'error': 'Unauthorized: Admin access required'}), 403

    data = request.get_json() or {}
    enabled = str(data.get('enabled', True)).lower()
    SystemSetting.set_value('leaderboard_enabled', enabled, 'Controls visibility of faculty public leaderboard')
    log_audit(user_id, 'TOGGLE_LEADERBOARD', f"Set leaderboard_enabled to {enabled}")

    return jsonify({'message': f'Leaderboard visibility updated to {enabled}', 'enabled': enabled == 'true'}), 200

@admin_bp.route('/courses', methods=['POST'])
@jwt_required()
def create_course():
    user_id = int(get_jwt_identity())
    if not require_admin(user_id):
        return jsonify({'error': 'Unauthorized: Admin access required'}), 403

    data = request.get_json() or {}
    title = data.get('title', '').strip()
    provider = data.get('provider', '').strip()
    category = data.get('category', 'Artificial Intelligence')
    level = data.get('level', 'Intermediate')
    duration_hours = float(data.get('duration_hours', 20.0))
    description = data.get('description', '')
    url = data.get('url', '')
    skill_ids = data.get('skill_ids', [])

    if not title or not provider:
        return jsonify({'error': 'Title and provider are required'}), 400

    course = Course(
        title=title,
        provider=provider,
        category=category,
        level=level,
        duration_hours=duration_hours,
        description=description,
        url=url
    )
    db.session.add(course)
    db.session.flush()

    for s_id in skill_ids:
        cs = CourseSkill(course_id=course.id, skill_id=int(s_id), target_gain=20.0)
        db.session.add(cs)

    db.session.commit()
    log_audit(user_id, 'CREATE_COURSE', f"Admin created course: {title}")

    return jsonify({'message': 'Course created successfully', 'course': course.to_dict()}), 201

@admin_bp.route('/audit-logs', methods=['GET'])
@jwt_required()
def get_audit_logs():
    user_id = int(get_jwt_identity())
    if not require_admin(user_id):
        return jsonify({'error': 'Unauthorized: Admin access required'}), 403

    logs = AuditLog.query.order_by(AuditLog.timestamp.desc()).limit(100).all()
    return jsonify([l.to_dict() for l in logs]), 200

@admin_bp.route('/faculty/<string:faculty_id>/assess', methods=['POST'])
@jwt_required()
def admin_assess_faculty(faculty_id):
    user_id = int(get_jwt_identity())
    if not require_admin(user_id):
        return jsonify({'error': 'Unauthorized: Admin access required'}), 403

    faculty = Faculty.query.filter_by(faculty_id=faculty_id).first()
    if not faculty:
        return jsonify({'error': 'Faculty not found'}), 404

    from backend.services.performance_calculator import calculate_overall_assessment, initialize_faculty_baseline
    from backend.services.recommendation_engine import generate_personalized_recommendations
    from backend.services.gamification_service import evaluate_all_faculty_badges

    latest = Assessment.query.filter_by(faculty_id=faculty_id)\
        .order_by(Assessment.assessed_at.desc()).first()

    if not latest:
        assessment = initialize_faculty_baseline(faculty)
    else:
        assessment = calculate_overall_assessment(
            faculty_id=faculty_id,
            academic_year=latest.academic_year or '2025-2026',
            semester=latest.semester or 'Odd'
        )
        evaluate_all_faculty_badges(faculty_id)
        generate_personalized_recommendations(faculty_id)

    log_audit(user_id, 'ADMIN_ASSESS_FACULTY', f"Admin recalculated assessment for {faculty_id}: Score {assessment.overall_score}")
    create_notification(
        user_id=faculty.user_id,
        title="Performance Assessment Evaluated",
        message=f"Administrator has evaluated your performance assessment. Current score: {assessment.overall_score} ({assessment.performance_level}).",
        notif_type="info",
        link="/faculty/performance"
    )

    return jsonify({
        'message': 'Faculty performance assessment evaluated successfully',
        'assessment': assessment.to_dict()
    }), 200
