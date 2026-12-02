import sys
import os
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..')))

from backend.app import create_app
from backend.extensions import db
from backend.models.user import User
from backend.models.faculty import Faculty
from backend.models.department import Department
from backend.models.performance import Assessment
from backend.services.assessment_quiz_service import (
    determine_faculty_track,
    get_questions_for_faculty,
    evaluate_and_submit_quiz,
    FOUNDATION_QUESTIONS,
    ADVANCED_QUESTIONS
)

def run_verification():
    app = create_app('testing')
    with app.app_context():
        db.create_all()
        print("=" * 60)
        print("RUNNING MANUAL EXAMINATION FLOW VERIFICATION")
        print("=" * 60)

        # Ensure department exists
        dept = Department.query.filter_by(code='CSE').first()
        if not dept:
            dept = Department(name='Computer Science and Engineering', code='CSE')
            db.session.add(dept)
            db.session.commit()

        # Clean existing test users if any
        for email in ['john_junior@university.edu', 'sarah_senior@university.edu']:
            u = User.query.filter_by(email=email).first()
            if u:
                if u.faculty_profile:
                    Assessment.query.filter_by(faculty_id=u.faculty_profile.faculty_id).delete()
                    db.session.delete(u.faculty_profile)
                db.session.delete(u)
        db.session.commit()

        # -------------------------------------------------------------
        # TEST 1: Junior Faculty Registration & Unassessed Initial State
        # -------------------------------------------------------------
        print("\n--- TEST 1: Junior Faculty Registration & Initial Unassessed State ---")
        junior_user = User(
            name="John Junior",
            email="john_junior@university.edu",
            password_hash="test_hashed_password",
            role="FACULTY",
            is_active=True
        )
        db.session.add(junior_user)
        db.session.commit()

        junior_faculty = Faculty(
            faculty_id="FAC_TEST_JR01",
            user_id=junior_user.id,
            department_id=dept.id,
            designation="Assistant Professor",
            qualification="M.Tech in Software Engineering",
            experience=1.5
        )
        db.session.add(junior_faculty)
        db.session.commit()

        # Check DB state
        ass = Assessment.query.filter_by(faculty_id=junior_faculty.faculty_id).first()
        assert ass is None, "ERROR: Assessment record must NOT exist upon registration!"
        print("[PASS] Assessment record does NOT exist for newly registered faculty.")

        track = determine_faculty_track(junior_faculty)
        assert track == 'foundation', f"ERROR: Expected foundation track, got {track}"
        print(f"[PASS] Track correctly assigned: {track}")

        quiz_payload = get_questions_for_faculty(junior_faculty)
        assert quiz_payload['track_code'] == 'foundation'
        assert len(quiz_payload['questions']) == 20
        # Verify no answers leaked
        for q in quiz_payload['questions']:
            assert 'correct_option' not in q, f"SECURITY ERROR: correct_option found in client payload for {q['id']}!"
            assert 'explanation' not in q, f"SECURITY ERROR: explanation found in client payload for {q['id']}!"
        print("[PASS] 20 questions delivered with answers and explanations securely withheld.")

        # -------------------------------------------------------------
        # TEST 2: Manual Answer Submission & Grading for Junior Faculty
        # -------------------------------------------------------------
        print("\n--- TEST 2: Manual Submission & Automated Grading for Junior Faculty ---")
        # Let's craft specific answers against FOUNDATION_QUESTIONS:
        # Teaching: 4 correct, 1 wrong (Q5 wrong) -> 4/5 = 80.0%
        # Research: 3 correct, 2 wrong (Q4, Q5 wrong) -> 3/5 = 60.0%
        # Training: 4 correct, 1 wrong (Q5 wrong) -> 4/5 = 80.0%
        # Activities: 5 correct, 0 wrong -> 5/5 = 100.0%
        q_map = {q["id"]: q for q in FOUNDATION_QUESTIONS}
        submitted_answers = {}

        for q in FOUNDATION_QUESTIONS:
            dim = q["dimension"]
            qid = q["id"]
            correct_key = q["correct_option"]
            # Intentionally pick wrong answers for specific questions
            if qid in ["FT_T05", "FT_R04", "FT_R05", "FT_TR05"]:
                # Pick a wrong key
                wrong_key = 'A' if correct_key != 'A' else 'B'
                submitted_answers[qid] = wrong_key
            else:
                submitted_answers[qid] = correct_key

        eval_result = evaluate_and_submit_quiz(
            faculty=junior_faculty,
            user_answers=submitted_answers,
            academic_year='2025-2026',
            semester='Odd'
        )

        dim_scores = eval_result['dimension_scores']
        print(f"Teaching Score:   {dim_scores['Teaching']['score']} (Correct: {dim_scores['Teaching']['correct']}/5)")
        print(f"Research Score:   {dim_scores['Research']['score']} (Correct: {dim_scores['Research']['correct']}/5)")
        print(f"Training Score:   {dim_scores['Training']['score']} (Correct: {dim_scores['Training']['correct']}/5)")
        print(f"Activities Score: {dim_scores['Activities']['score']} (Correct: {dim_scores['Activities']['correct']}/5)")
        print(f"Overall Score:    {eval_result['overall_score']} ({eval_result['performance_level']})")

        assert dim_scores['Teaching']['score'] == 80.0
        assert dim_scores['Research']['score'] == 60.0
        assert dim_scores['Training']['score'] == 80.0
        assert dim_scores['Activities']['score'] == 100.0
        # Expected overall: 0.4*80 + 0.3*60 + 0.2*80 + 0.1*100 = 32 + 18 + 16 + 10 = 76.0
        assert eval_result['overall_score'] == 76.0
        assert eval_result['performance_level'] == 'Very Good'
        print("[PASS] Dimension scores and overall weighted score matched exact mathematical expectations.")

        # Verify DB persistence
        saved_ass = Assessment.query.filter_by(faculty_id=junior_faculty.faculty_id).first()
        assert saved_ass is not None
        assert saved_ass.overall_score == 76.0
        assert saved_ass.performance_level == 'Very Good'
        print("[PASS] Assessment correctly persisted to database.")

        # Verify review list
        assert len(eval_result['review']) == 20
        assert eval_result['total_correct'] == 16
        print("[PASS] Review report contains all 20 questions with answers and explanations.")

        # -------------------------------------------------------------
        # TEST 3: Senior Faculty Personalization & Distinct Track Evaluation
        # -------------------------------------------------------------
        print("\n--- TEST 3: Senior Faculty Personalization & Advanced Track ---")
        senior_user = User(
            name="Dr. Sarah Senior",
            email="sarah_senior@university.edu",
            password_hash="test_hashed_password",
            role="FACULTY",
            is_active=True
        )
        db.session.add(senior_user)
        db.session.commit()

        senior_faculty = Faculty(
            faculty_id="FAC_TEST_SR01",
            user_id=senior_user.id,
            department_id=dept.id,
            designation="Professor & Dean",
            qualification="Ph.D. in Computer Science",
            experience=15.0
        )
        db.session.add(senior_faculty)
        db.session.commit()

        senior_track = determine_faculty_track(senior_faculty)
        assert senior_track == 'advanced', f"ERROR: Expected advanced track, got {senior_track}"
        print(f"[PASS] Senior faculty correctly assigned: {senior_track} track.")

        senior_quiz = get_questions_for_faculty(senior_faculty)
        assert senior_quiz['track_code'] == 'advanced'
        assert "Advanced" in senior_quiz['track_title']
        print("[PASS] Senior faculty received personalized Advanced Track questions.")

        # Simulate 100% correct answers on the advanced examination
        sr_answers = {q["id"]: q["correct_option"] for q in ADVANCED_QUESTIONS}
        sr_eval = evaluate_and_submit_quiz(
            faculty=senior_faculty,
            user_answers=sr_answers,
            academic_year='2025-2026',
            semester='Odd'
        )

        print(f"Senior Overall Score: {sr_eval['overall_score']} ({sr_eval['performance_level']})")
        assert sr_eval['overall_score'] == 100.0
        assert sr_eval['performance_level'] == 'Excellent'
        assert sr_eval['total_correct'] == 20
        print("[PASS] Senior faculty scored 100.0 / 100 (Excellent) on advanced examination.")

        print("\n" + "=" * 60)
        print("ALL VERIFICATION CHECKS PASSED SUCCESSFULLY!")
        print("=" * 60)

if __name__ == '__main__':
    run_verification()
