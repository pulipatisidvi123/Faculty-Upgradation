from datetime import datetime
from backend.extensions import db
from backend.models.performance import (
    PerformanceWeights,
    TeachingRecord,
    ResearchRecord,
    ActivityRecord,
    Assessment,
    PerformanceHistory,
    classify_performance_level
)
from backend.models.capacity import TrainingRecord

def get_current_weights():
    weights = PerformanceWeights.query.order_by(PerformanceWeights.updated_at.desc()).first()
    if not weights:
        weights = PerformanceWeights(
            teaching_weight=0.40,
            research_weight=0.30,
            training_weight=0.20,
            activity_weight=0.10
        )
        db.session.add(weights)
        db.session.commit()
    return weights

def calculate_training_score(faculty_id: str, academic_year: str = None) -> float:
    query = TrainingRecord.query.filter_by(faculty_id=faculty_id)
    records = query.all()
    if not records:
        return 0.0
    
    total_hours = sum(r.duration_hours for r in records if r.completion_status == 'Completed')
    completed_count = sum(1 for r in records if r.completion_status == 'Completed')
    cert_fdp_count = sum(1 for r in records if r.completion_status == 'Completed' and r.category in ['FDP', 'Certification'])
    avg_score = sum(r.score for r in records if r.score > 0) / max(1, sum(1 for r in records if r.score > 0))
    
    # Normalized score out of 100:
    # 40% based on training hours (target: 40 hrs)
    hours_component = min(100.0, (total_hours / 40.0) * 100.0) * 0.40
    # 30% based on completed count & certifications (target: 4 completed)
    count_component = min(100.0, (completed_count * 15.0 + cert_fdp_count * 10.0)) * 0.30
    # 30% based on average training performance / assessment score
    score_component = (avg_score if avg_score > 0 else 75.0) * 0.30
    
    return round(min(100.0, hours_component + count_component + score_component), 2)

def calculate_activity_score(faculty_id: str, academic_year: str = None) -> float:
    query = ActivityRecord.query.filter_by(faculty_id=faculty_id)
    if academic_year:
        query = query.filter_by(academic_year=academic_year)
    records = query.all()
    if not records:
        return 0.0
    
    total_hours = sum(r.hours_spent for r in records)
    total_score = sum(r.score for r in records)
    activity_count = len(records)
    
    # Target: 5 activities or 50 hours
    hours_component = min(100.0, (total_hours / 50.0) * 100.0) * 0.40
    count_component = min(100.0, activity_count * 20.0) * 0.40
    eval_component = (min(100.0, total_score / max(1, activity_count))) * 0.20
    
    return round(min(100.0, hours_component + count_component + eval_component), 2)

def calculate_overall_assessment(faculty_id: str, academic_year: str, semester: str,
                                 teaching_score: float = None,
                                 research_score: float = None,
                                 training_score: float = None,
                                 activity_score: float = None) -> Assessment:
    weights = get_current_weights()
    
    # Teaching score lookup or calculation if not passed
    if teaching_score is None:
        t_rec = TeachingRecord.query.filter_by(faculty_id=faculty_id, academic_year=academic_year, semester=semester).first()
        teaching_score = t_rec.calculate_score() if t_rec else 0.0

    # Research score lookup or calculation if not passed
    if research_score is None:
        r_rec = ResearchRecord.query.filter_by(faculty_id=faculty_id, academic_year=academic_year).first()
        research_score = r_rec.calculate_score() if r_rec else 0.0

    # Training score calculation
    if training_score is None:
        training_score = calculate_training_score(faculty_id, academic_year)

    # Activity score calculation
    if activity_score is None:
        activity_score = calculate_activity_score(faculty_id, academic_year)

    # Calculate overall weighted performance score
    overall_score = round(
        (teaching_score * weights.teaching_weight) +
        (research_score * weights.research_weight) +
        (training_score * weights.training_weight) +
        (activity_score * weights.activity_weight),
        2
    )
    overall_score = min(100.0, max(0.0, overall_score))
    performance_level = classify_performance_level(overall_score)

    # Check for existing assessment or create new
    assessment = Assessment.query.filter_by(
        faculty_id=faculty_id,
        academic_year=academic_year,
        semester=semester
    ).first()

    if not assessment:
        assessment = Assessment(
            faculty_id=faculty_id,
            academic_year=academic_year,
            semester=semester
        )
        db.session.add(assessment)

    assessment.teaching_score = round(teaching_score, 2)
    assessment.research_score = round(research_score, 2)
    assessment.training_score = round(training_score, 2)
    assessment.activity_score = round(activity_score, 2)
    assessment.overall_score = overall_score
    assessment.performance_level = performance_level
    assessment.assessed_at = datetime.utcnow()
    db.session.flush()

    # Calculate historical improvement percentage
    prev_history = PerformanceHistory.query.filter_by(faculty_id=faculty_id)\
        .order_by(PerformanceHistory.recorded_at.desc()).first()

    improvement_pct = 0.0
    if prev_history and prev_history.overall_score > 0:
        improvement_pct = round(((overall_score - prev_history.overall_score) / prev_history.overall_score) * 100.0, 2)

    # Create historical tracking entry
    history_entry = PerformanceHistory(
        faculty_id=faculty_id,
        assessment_id=assessment.id,
        period_label=f"{academic_year} {semester}",
        overall_score=overall_score,
        teaching_score=round(teaching_score, 2),
        research_score=round(research_score, 2),
        training_score=round(training_score, 2),
        activity_score=round(activity_score, 2),
        improvement_pct=improvement_pct,
        recorded_at=datetime.utcnow()
    )
    db.session.add(history_entry)
    db.session.commit()

    return assessment
