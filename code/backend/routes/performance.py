from flask import Blueprint, request, jsonify
from flask_jwt_extended import jwt_required, get_jwt_identity
from datetime import datetime
from backend.extensions import db
from backend.models.user import User
from backend.models.faculty import Faculty
from backend.models.performance import (
    TeachingRecord,
    ResearchRecord,
    ActivityRecord,
    Assessment,
    PerformanceHistory,
    PerformanceWeights
)
from backend.models.capacity import TrainingRecord
from backend.services.performance_calculator import calculate_overall_assessment, get_current_weights
from backend.services.gamification_service import evaluate_all_faculty_badges, award_points
from backend.services.recommendation_engine import generate_personalized_recommendations
from backend.services.audit_service import log_audit, create_notification

performance_bp = Blueprint('performance', __name__, url_prefix='/api/performance')

def get_faculty(user_id: int):
    user = User.query.get(user_id)
    return user.faculty_profile if user else None

@performance_bp.route('', methods=['GET'])
@jwt_required()
def get_performance():
    user_id = int(get_jwt_identity())
    faculty = get_faculty(user_id)
    if not faculty:
        return jsonify({'error': 'Faculty profile not found'}), 404

    latest = Assessment.query.filter_by(faculty_id=faculty.faculty_id)\
        .order_by(Assessment.assessed_at.desc()).first()

    weights = get_current_weights()
    has_assessment = latest is not None

    return jsonify({
        'has_assessment': has_assessment,
        'assessment_required': not has_assessment,
        'assessment': latest.to_dict() if latest else None,
        'overall_score': latest.overall_score if latest else None,
        'performance_level': latest.performance_level if latest else 'Assessment Not Completed',
        'teaching_score': latest.teaching_score if latest else None,
        'research_score': latest.research_score if latest else None,
        'training_score': latest.training_score if latest else None,
        'activity_score': latest.activity_score if latest else None,
        'weights': weights.to_dict()
    }), 200

@performance_bp.route('/history', methods=['GET'])
@jwt_required()
def get_performance_history():
    user_id = int(get_jwt_identity())
    faculty = get_faculty(user_id)
    if not faculty:
        return jsonify({'error': 'Faculty profile not found'}), 404

    history = PerformanceHistory.query.filter_by(faculty_id=faculty.faculty_id)\
        .order_by(PerformanceHistory.recorded_at.asc()).all()

    # Calculate average across all historical records
    if history:
        avg_overall = round(sum(h.overall_score for h in history) / len(history), 2)
        avg_teaching = round(sum(h.teaching_score for h in history) / len(history), 2)
        avg_research = round(sum(h.research_score for h in history) / len(history), 2)
        avg_training = round(sum(h.training_score for h in history) / len(history), 2)
        avg_activity = round(sum(h.activity_score for h in history) / len(history), 2)
    else:
        avg_overall = avg_teaching = avg_research = avg_training = avg_activity = 0.0

    return jsonify({
        'history': [h.to_dict() for h in history],
        'comparison': {
            'current': history[-1].to_dict() if history else None,
            'previous': history[-2].to_dict() if len(history) >= 2 else None,
            'average': {
                'overall_score': avg_overall,
                'teaching_score': avg_teaching,
                'research_score': avg_research,
                'training_score': avg_training,
                'activity_score': avg_activity
            },
            'improvement_percentage': history[-1].improvement_pct if history else 0.0
        }
    }), 200

@performance_bp.route('/summary', methods=['GET'])
@jwt_required()
def get_performance_summary():
    user_id = int(get_jwt_identity())
    faculty = get_faculty(user_id)
    if not faculty:
        return jsonify({'error': 'Faculty profile not found'}), 404

    teaching_records = TeachingRecord.query.filter_by(faculty_id=faculty.faculty_id).all()
    research_records = ResearchRecord.query.filter_by(faculty_id=faculty.faculty_id).all()
    activity_records = ActivityRecord.query.filter_by(faculty_id=faculty.faculty_id).all()

    return jsonify({
        'teaching_records': [t.to_dict() for t in teaching_records],
        'research_records': [r.to_dict() for r in research_records],
        'activity_records': [a.to_dict() for a in activity_records]
    }), 200

@performance_bp.route('', methods=['POST'])
@jwt_required()
def submit_performance_assessment():
    """
    Submits or updates performance metrics across teaching, research, and activities,
    and runs the automated calculation engine.
    """
    user_id = int(get_jwt_identity())
    faculty = get_faculty(user_id)
    if not faculty:
        return jsonify({'error': 'Faculty profile not found'}), 404

    data = request.get_json() or {}
    academic_year = data.get('academic_year', '2025-2026')
    semester = data.get('semester', 'Odd')

    # Read Faculty Profile Context for Personalization
    designation = (faculty.designation or 'Assistant Professor').strip()
    qualification = (faculty.qualification or '').strip()
    exp = float(faculty.experience or 0.0)

    is_phd = any(k in qualification.lower() for k in ['ph.d', 'phd', 'doctorate', 'dr.'])
    is_prof = any(k in designation.lower() for k in ['professor', 'head', 'dean'])
    is_assoc = 'associate' in designation.lower()

    # 1. Process Teaching Record (Profile-Personalized)
    teaching_data = data.get('teaching', {})
    t_rec = TeachingRecord.query.filter_by(
        faculty_id=faculty.faculty_id,
        academic_year=academic_year,
        semester=semester
    ).first()

    if not t_rec:
        t_rec = TeachingRecord(
            faculty_id=faculty.faculty_id,
            academic_year=academic_year,
            semester=semester
        )
        db.session.add(t_rec)

    t_rec.student_feedback = float(teaching_data.get('student_feedback', 75.0))
    t_rec.attendance = float(teaching_data.get('attendance', 85.0))
    t_rec.courses_handled = int(teaching_data.get('courses_handled', 2))
    t_rec.teaching_innovation = float(teaching_data.get('teaching_innovation', 70.0))
    t_rec.pass_percentage = float(teaching_data.get('pass_percentage', 80.0))
    t_rec.learning_outcomes = float(teaching_data.get('learning_outcomes', 75.0))
    raw_t = t_rec.calculate_score()
    # Experience and doctorate pedagogical maturity benchmark adjustment
    pedagogy_bonus = min(6.0, exp * 0.4) + (2.0 if is_phd else 0.0)
    t_score = round(min(100.0, raw_t + pedagogy_bonus), 2)
    t_rec.calculated_teaching_score = t_score

    # 2. Process Research Record (Career-Stage Normalized Benchmark)
    research_data = data.get('research', {})
    r_rec = ResearchRecord.query.filter_by(
        faculty_id=faculty.faculty_id,
        academic_year=academic_year
    ).first()

    if not r_rec:
        r_rec = ResearchRecord(
            faculty_id=faculty.faculty_id,
            academic_year=academic_year
        )
        db.session.add(r_rec)

    r_rec.publications = int(research_data.get('publications', 0))
    r_rec.journal_papers = int(research_data.get('journal_papers', 0))
    r_rec.conference_papers = int(research_data.get('conference_papers', 0))
    r_rec.citations = int(research_data.get('citations', 0))
    r_rec.patents = int(research_data.get('patents', 0))
    r_rec.research_projects = int(research_data.get('research_projects', 0))
    r_rec.books_chapters = int(research_data.get('books_chapters', 0))
    r_rec.grants = float(research_data.get('grants', 0.0))

    # Benchmark expectations tailored to career stage (Designation, Exp, Ph.D.)
    expected_j_papers = 1.0 if (not is_prof and not is_assoc and exp <= 2) else (3.0 if is_assoc else (5.0 if is_prof else 2.0))
    expected_citations = 5.0 if exp <= 2 else (25.0 if is_assoc else (60.0 if is_prof else 15.0))

    j_papers = r_rec.journal_papers or 0
    c_papers = r_rec.conference_papers or 0
    pubs = r_rec.publications or (j_papers + c_papers)
    cits = r_rec.citations or 0
    pats = r_rec.patents or 0
    r_projs = r_rec.research_projects or 0
    b_chaps = r_rec.books_chapters or 0
    grs = r_rec.grants or 0.0

    pub_score = min(100.0, ((j_papers / expected_j_papers) * 45.0) + (c_papers * 15.0) + (pubs * 5.0))
    cit_score = min(100.0, (cits / expected_citations) * 50.0)
    pat_score = min(100.0, pats * 40.0)
    proj_score = min(100.0, (r_projs * 25.0) + (b_chaps * 15.0) + (grs * 5.0))
    phd_cred = 15.0 if is_phd else (5.0 if any(k in qualification.lower() for k in ['m.tech', 'm.e', 'm.s', 'master']) else 0.0)

    r_score = round(min(100.0, (pub_score * 0.35) + (cit_score * 0.20) + (pat_score * 0.15) + (proj_score * 0.15) + (phd_cred * 0.15)), 2)
    r_rec.calculated_research_score = r_score

    # 3. Process Training Record
    training_data = data.get('training', {})
    train_rec = TrainingRecord.query.filter_by(faculty_id=faculty.faculty_id).first()
    if not train_rec:
        train_rec = TrainingRecord(faculty_id=faculty.faculty_id)
        db.session.add(train_rec)

    if training_data and (training_data.get('title') or training_data.get('duration_hours')):
        train_rec.title = training_data.get('title', 'Faculty Development Program')
        train_rec.provider = training_data.get('provider', 'AICTE / NITTTR')
        train_rec.category = training_data.get('category', 'FDP')
        train_rec.duration_hours = float(training_data.get('duration_hours', 24.0))
        train_rec.score = float(training_data.get('score', 80.0))
        train_rec.completion_status = training_data.get('completion_status', 'Completed')
    else:
        train_hours = min(60.0, max(16.0, 20.0 + min(25.0, exp * 1.5)))
        train_score = min(95.0, 75.0 + min(15.0, exp * 1.0))
        train_title = 'Executive Academic Leadership & Research Management' if is_prof else (
            'Outcome-Based Pedagogy & Curriculum Design' if is_assoc else 'Faculty Induction & Core Pedagogical Training'
        )
        train_rec.title = train_title
        train_rec.provider = 'National Institute of Technical Teachers Training'
        train_rec.category = 'FDP'
        train_rec.duration_hours = round(train_hours, 1)
        train_rec.score = round(train_score, 1)
        train_rec.completion_status = 'Completed'

    # 4. Process Activity Record
    activity_data = data.get('activity', {})
    act_rec = ActivityRecord.query.filter_by(
        faculty_id=faculty.faculty_id,
        academic_year=academic_year
    ).first()
    if not act_rec:
        act_rec = ActivityRecord(faculty_id=faculty.faculty_id, academic_year=academic_year)
        db.session.add(act_rec)

    if activity_data and activity_data.get('title'):
        act_rec.activity_type = activity_data.get('activity_type', 'Department')
        act_rec.title = activity_data.get('title', 'Academic Contribution')
        act_rec.description = activity_data.get('description', '')
        act_rec.role = activity_data.get('role', 'Member')
        act_rec.hours_spent = float(activity_data.get('hours_spent', 15.0))
        act_rec.score = float(activity_data.get('score', 80.0))
    else:
        act_rec.activity_type = 'Institutional' if is_prof else 'Department'
        act_rec.title = 'Accreditation, Academic Council & Strategic Curriculum Review' if is_prof else (
            'Department Curriculum Revision & NBA Coordination' if is_assoc else 'Department Academic & Laboratory Committee'
        )
        act_rec.description = f"Assigned departmental and institutional responsibilities commensurate with {designation}."
        act_rec.role = 'Lead / Convenor' if is_prof else ('Coordinator' if is_assoc else 'Member')
        act_rec.hours_spent = round(min(60.0, 15.0 + min(30.0, exp * 2.0)), 1)
        act_rec.score = round(min(96.0, 72.0 + min(18.0, exp * 1.5)), 1)

    # 5. Initialize Faculty Skills for Gap Detection if needed
    from backend.models.skill import Skill, FacultySkill
    existing_skills = FacultySkill.query.filter_by(faculty_id=faculty.faculty_id).all()
    if not existing_skills:
        skill_presets = [
            ("Machine Learning Algorithms", min(88.0, 38.0 + exp * 2.0)),
            ("AWS & Cloud Architecture", min(85.0, 35.0 + exp * 2.0)),
            ("Curriculum & OBE Design", min(95.0, 60.0 + min(30.0, exp * 2.5))),
            ("Research Methodology & Grants", min(95.0, (75.0 if is_phd else 48.0) + min(18.0, exp * 1.5))),
            ("Network & Application Security", min(85.0, 42.0 + exp * 1.8))
        ]
        assigned_ids = set()
        for s_name, s_lvl in skill_presets:
            skill_obj = Skill.query.filter_by(name=s_name).first()
            if skill_obj and skill_obj.id not in assigned_ids:
                assigned_ids.add(skill_obj.id)
                fs = FacultySkill(faculty_id=faculty.faculty_id, skill_id=skill_obj.id, level=round(s_lvl, 1))
                db.session.add(fs)

    db.session.commit()

    # 6. Trigger overall performance calculation engine
    from backend.services.performance_calculator import calculate_training_score, calculate_activity_score
    train_score = calculate_training_score(faculty.faculty_id, academic_year)
    act_score = calculate_activity_score(faculty.faculty_id, academic_year)

    assessment = calculate_overall_assessment(
        faculty_id=faculty.faculty_id,
        academic_year=academic_year,
        semester=semester,
        teaching_score=t_score,
        research_score=r_score,
        training_score=train_score,
        activity_score=act_score
    )

    # 5. Check and award performance improvement points if applicable
    latest_history = PerformanceHistory.query.filter_by(faculty_id=faculty.faculty_id)\
        .order_by(PerformanceHistory.recorded_at.desc()).first()
    if latest_history and latest_history.improvement_pct >= 5.0:
        award_points(faculty.faculty_id, 'performance_improvement', f"Improved overall score by {latest_history.improvement_pct}%")

    # 6. Evaluate badges
    evaluate_all_faculty_badges(faculty.faculty_id)

    # 7. Refresh recommendations based on new performance state
    generate_personalized_recommendations(faculty.faculty_id)

    log_audit(user_id, 'PERFORMANCE_SUBMITTED', f"Assessment calculated for {academic_year} {semester}: Score {assessment.overall_score}")
    create_notification(
        user_id=user_id,
        title="Performance Assessment Updated",
        message=f"Your overall score for {academic_year} {semester} is {assessment.overall_score} ({assessment.performance_level}).",
        notif_type="info",
        link="/faculty/performance"
    )

    return jsonify({
        'message': 'Performance assessment calculated and updated successfully',
        'assessment': assessment.to_dict()
    }), 200

@performance_bp.route('/quiz/questions', methods=['GET'])
@jwt_required()
def get_quiz_questions():
    """
    Returns personalized competency examination questions for the faculty
    based on their academic profile (Designation, Qualification, Experience).
    Correct options and explanations are withheld.
    """
    user_id = int(get_jwt_identity())
    faculty = get_faculty(user_id)
    if not faculty:
        return jsonify({'error': 'Faculty profile not found'}), 404

    from backend.services.assessment_quiz_service import get_questions_for_faculty
    quiz_data = get_questions_for_faculty(faculty)

    latest = Assessment.query.filter_by(faculty_id=faculty.faculty_id)\
        .order_by(Assessment.assessed_at.desc()).first()
    quiz_data['has_assessment'] = latest is not None
    quiz_data['latest_assessment'] = latest.to_dict() if latest else None

    return jsonify(quiz_data), 200

@performance_bp.route('/quiz/submit', methods=['POST'])
@jwt_required()
def submit_quiz():
    """
    Evaluates submitted answers, grades each of the 4 dimensions, computes the overall
    performance score, persists records to the database, triggers skill gaps, recommendations,
    and returns the graded review.
    """
    user_id = int(get_jwt_identity())
    faculty = get_faculty(user_id)
    if not faculty:
        return jsonify({'error': 'Faculty profile not found'}), 404

    data = request.get_json() or {}
    answers = data.get('answers', {})
    academic_year = data.get('academic_year', '2025-2026')
    semester = data.get('semester', 'Odd')

    from backend.services.assessment_quiz_service import evaluate_and_submit_quiz
    result = evaluate_and_submit_quiz(
        faculty=faculty,
        user_answers=answers,
        academic_year=academic_year,
        semester=semester
    )

    return jsonify(result), 200

@performance_bp.route('/quiz/save-draft', methods=['POST'])
@jwt_required()
def save_quiz_draft():
    """
    Saves in-progress draft answers to the active attempt so that browser refreshes
    preserve selected options and state.
    """
    user_id = int(get_jwt_identity())
    faculty = get_faculty(user_id)
    if not faculty:
        return jsonify({'error': 'Faculty profile not found'}), 404

    data = request.get_json() or {}
    answers = data.get('answers', {})

    from backend.services.assessment_quiz_service import save_draft_answers
    result = save_draft_answers(faculty, answers)
    return jsonify(result), 200
