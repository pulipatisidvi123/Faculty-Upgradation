from backend.models.performance import classify_performance_level, TeachingRecord, ResearchRecord
from backend.services.performance_calculator import calculate_overall_assessment, get_current_weights
from backend.models.faculty import Faculty
from backend.models.user import User

def test_performance_classification_tiers():
    assert classify_performance_level(95.0) == 'Excellent'
    assert classify_performance_level(90.0) == 'Excellent'
    assert classify_performance_level(84.5) == 'Very Good'
    assert classify_performance_level(75.0) == 'Very Good'
    assert classify_performance_level(65.0) == 'Good'
    assert classify_performance_level(50.0) == 'Needs Improvement'
    assert classify_performance_level(35.0) == 'Critical Improvement Needed'

def test_teaching_record_score_calculation():
    trec = TeachingRecord(
        faculty_id="FAC_TEST_01",
        academic_year="2025-2026",
        semester="Odd",
        student_feedback=80.0,
        attendance=90.0,
        courses_handled=2,
        teaching_innovation=70.0,
        pass_percentage=85.0,
        learning_outcomes=75.0
    )
    score = trec.calculate_score()
    assert 0 <= score <= 100
    assert score > 70.0

def test_overall_assessment_calculation(db_session):
    user = User(name="Prof. Perf", email="perf@university.edu", password_hash="hash", role="FACULTY")
    db_session.add(user)
    db_session.flush()

    fac = Faculty(faculty_id="FAC_PERF_01", user_id=user.id, designation="Assistant Professor")
    db_session.add(fac)
    db_session.commit()

    # Calculate with fixed values
    # Teaching=80 * 0.40 = 32.0
    # Research=70 * 0.30 = 21.0
    # Training=60 * 0.20 = 12.0
    # Activity=70 * 0.10 = 7.0
    # Expected overall = 32 + 21 + 12 + 7 = 72.0
    assessment = calculate_overall_assessment(
        faculty_id="FAC_PERF_01",
        academic_year="2025-2026",
        semester="Odd",
        teaching_score=80.0,
        research_score=70.0,
        training_score=60.0,
        activity_score=70.0
    )

    assert assessment.overall_score == 72.0
    assert assessment.performance_level == "Good"
