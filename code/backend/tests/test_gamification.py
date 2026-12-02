from backend.models.user import User
from backend.models.faculty import Faculty
from backend.models.gamification import Goal, Badge, FacultyBadge
from backend.models.capacity import TrainingRecord
from backend.services.gamification_service import award_points, evaluate_all_faculty_badges, get_leaderboard

def test_gamification_points_and_badges(db_session):
    user = User(name="Dr. Game Test", email="gametest@university.edu", password_hash="hash", role="FACULTY")
    db_session.add(user)
    db_session.flush()

    fac = Faculty(faculty_id="FAC_GAME_01", user_id=user.id, designation="Assistant Professor")
    db_session.add(fac)
    db_session.commit()

    # Initial points should be 0
    assert fac.total_points == 0

    # Award points
    pts = award_points("FAC_GAME_01", "course_completion", "Completed Python Course")
    assert pts == 50
    assert fac.total_points == 50

    # Add a completed training record
    tr = TrainingRecord(
        faculty_id="FAC_GAME_01",
        title="FDP on AI",
        provider="NPTEL",
        duration_hours=20.0,
        completion_status="Completed"
    )
    db_session.add(tr)
    db_session.commit()

    # Evaluate badges -> Should award FIRST_TRAINING badge
    evaluate_all_faculty_badges("FAC_GAME_01")
    earned = FacultyBadge.query.filter_by(faculty_id="FAC_GAME_01").all()
    assert len(earned) == 1
    assert earned[0].badge.code == "FIRST_TRAINING"

def test_leaderboard(db_session):
    result = get_leaderboard()
    assert result['enabled'] is True
    assert isinstance(result['leaderboard'], list)
