from backend.models.user import User
from backend.models.faculty import Faculty
from backend.models.skill import Skill, FacultySkill
from backend.models.course import Course, CourseSkill
from backend.models.capacity import TrainingRecord
from backend.services.recommendation_engine import generate_personalized_recommendations

def test_course_recommendations(db_session):
    user = User(name="Dr. Rec Test", email="rectest@university.edu", password_hash="hash", role="FACULTY")
    db_session.add(user)
    db_session.flush()

    fac = Faculty(faculty_id="FAC_REC_01", user_id=user.id, designation="Assistant Professor", experience=2.0)
    db_session.add(fac)

    # Add skill with gap
    skill = Skill(name="Machine Learning Algorithms", category="Machine Learning")
    db_session.add(skill)
    db_session.flush()

    fs = FacultySkill(faculty_id="FAC_REC_01", skill_id=skill.id)
    fs.update_level(38.0)
    db_session.add(fs)

    # Add 2 Courses: 1 addresses ML gap, 1 is general
    c1 = Course(
        title="Applied Machine Learning with Scikit-Learn",
        provider="Coursera",
        category="Machine Learning",
        level="Beginner",
        duration_hours=20.0
    )
    c2 = Course(
        title="General College Administration",
        provider="Internal",
        category="Management",
        level="Beginner",
        duration_hours=10.0
    )
    db_session.add_all([c1, c2])
    db_session.flush()

    cs1 = CourseSkill(course_id=c1.id, skill_id=skill.id, target_gain=25.0)
    db_session.add(cs1)
    db_session.commit()

    recs = generate_personalized_recommendations("FAC_REC_01")
    assert len(recs) >= 1
    top_rec = recs[0]
    assert top_rec['course']['id'] == c1.id
    assert "Machine Learning" in top_rec['reason']
