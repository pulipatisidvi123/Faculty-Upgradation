from backend.models.user import User
from backend.models.faculty import Faculty
from backend.models.skill import Skill, FacultySkill
from backend.services.skill_gap_detector import detect_skill_gaps

def test_skill_gap_detection(db_session):
    user = User(name="Dr. Gap Test", email="gaptest@university.edu", password_hash="hash", role="FACULTY")
    db_session.add(user)
    db_session.flush()

    fac = Faculty(faculty_id="FAC_GAP_01", user_id=user.id, designation="Assistant Professor")
    db_session.add(fac)

    # Add 2 skills: 1 strong (85), 1 deficient (35 - ML)
    s1 = Skill(name="Python Programming", category="Programming")
    s2 = Skill(name="Machine Learning Algorithms", category="Machine Learning")
    db_session.add_all([s1, s2])
    db_session.flush()

    fs1 = FacultySkill(faculty_id="FAC_GAP_01", skill_id=s1.id)
    fs1.update_level(85.0)

    fs2 = FacultySkill(faculty_id="FAC_GAP_01", skill_id=s2.id)
    fs2.update_level(35.0) # Deficit gap

    db_session.add_all([fs1, fs2])
    db_session.commit()

    gaps = detect_skill_gaps("FAC_GAP_01")
    assert len(gaps) == 1
    assert gaps[0]['skill_name'] == "Machine Learning Algorithms"
    assert gaps[0]['current_level'] == 35.0
    assert gaps[0]['priority'] == "HIGH PRIORITY"
