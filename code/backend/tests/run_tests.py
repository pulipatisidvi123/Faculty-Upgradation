"""
Standalone Automated Test Runner for PRJ_131
Runs all unit and integration tests with detailed terminal reporting.
Can be executed as: python backend/tests/run_tests.py
"""

import os
import sys
import unittest

# Ensure project root is in sys.path
BASE_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..'))
sys.path.insert(0, BASE_DIR)

from backend.app import create_app
from backend.extensions import db
from backend.models.user import User
from backend.models.faculty import Faculty
from backend.models.department import Department
from backend.models.skill import Skill, FacultySkill
from backend.models.course import Course, CourseSkill
from backend.models.capacity import TrainingRecord
from backend.models.performance import (
    TeachingRecord,
    ResearchRecord,
    PerformanceWeights,
    classify_performance_level
)
from backend.services.performance_calculator import calculate_overall_assessment
from backend.services.skill_gap_detector import detect_skill_gaps
from backend.services.recommendation_engine import generate_personalized_recommendations
from backend.services.gamification_service import (
    award_points,
    evaluate_all_faculty_badges,
    init_default_rewards_and_badges,
    get_leaderboard
)
from backend.ml.prediction import predict_development_needs

class TestFacultyPlatform(unittest.TestCase):

    @classmethod
    def setUpClass(cls):
        cls.app = create_app('testing')
        cls.ctx = cls.app.app_context()
        cls.ctx.push()
        db.create_all()
        init_default_rewards_and_badges()

    @classmethod
    def tearDownClass(cls):
        db.session.remove()
        db.drop_all()
        cls.ctx.pop()

    def setUp(self):
        self.client = self.app.test_client()
        # Clean data before each test
        for table in reversed(db.metadata.sorted_tables):
            db.session.execute(table.delete())
        init_default_rewards_and_badges()
        
        # Add basic weights and department
        weights = PerformanceWeights(teaching_weight=0.40, research_weight=0.30, training_weight=0.20, activity_weight=0.10)
        dept = Department(name="Computer Science", code="CSE")
        db.session.add_all([weights, dept])
        db.session.commit()

    def test_01_user_registration_and_login(self):
        print("\n[TEST 1] Testing User Registration and Authentication...")
        reg_res = self.client.post('/api/auth/register', json={
            "name": "Dr. Test Runner",
            "email": "runner@university.edu",
            "password": "Password@123",
            "designation": "Assistant Professor"
        })
        self.assertEqual(reg_res.status_code, 201)
        data = reg_res.get_json()
        self.assertIn('access_token', data)

        login_res = self.client.post('/api/auth/login', json={
            "email": "runner@university.edu",
            "password": "Password@123"
        })
        self.assertEqual(login_res.status_code, 200)
        self.assertIn('access_token', login_res.get_json())
        print(" -> PASSED: Registration and JWT Login verified.")

    def test_02_performance_calculation_formula(self):
        print("\n[TEST 2] Testing Performance Calculation Engine...")
        user = User(name="Faculty Test", email="fac_test@university.edu", password_hash="hash", role="FACULTY")
        db.session.add(user)
        db.session.flush()

        fac = Faculty(faculty_id="FAC_TEST_001", user_id=user.id, designation="Assistant Professor")
        db.session.add(fac)
        db.session.commit()

        # Weighted calculation: 80*0.4 + 70*0.3 + 60*0.2 + 50*0.1 = 32 + 21 + 12 + 5 = 70.0
        assessment = calculate_overall_assessment(
            faculty_id="FAC_TEST_001",
            academic_year="2025-2026",
            semester="Odd",
            teaching_score=80.0,
            research_score=70.0,
            training_score=60.0,
            activity_score=50.0
        )
        self.assertEqual(assessment.overall_score, 70.0)
        self.assertEqual(assessment.performance_level, "Good")
        print(" -> PASSED: Weighted assessment calculated correctly (70.0 -> Good).")

    def test_03_skill_gap_detection(self):
        print("\n[TEST 3] Testing Prioritized Skill Gap Detection...")
        user = User(name="Skill Test", email="skill_test@university.edu", password_hash="hash", role="FACULTY")
        db.session.add(user)
        db.session.flush()

        fac = Faculty(faculty_id="FAC_TEST_002", user_id=user.id, designation="Assistant Professor")
        db.session.add(fac)

        sk = Skill(name="Machine Learning Algorithms", category="Machine Learning")
        db.session.add(sk)
        db.session.flush()

        fs = FacultySkill(faculty_id="FAC_TEST_002", skill_id=sk.id)
        fs.update_level(35.0)  # Deficit gap
        db.session.add(fs)
        db.session.commit()

        gaps = detect_skill_gaps("FAC_TEST_002")
        self.assertEqual(len(gaps), 1)
        self.assertEqual(gaps[0]['skill_name'], "Machine Learning Algorithms")
        self.assertEqual(gaps[0]['priority'], "HIGH PRIORITY")
        print(" -> PASSED: ML deficit 35/100 detected as HIGH PRIORITY gap.")

    def test_04_recommendation_engine(self):
        print("\n[TEST 4] Testing Personalized Recommendation Engine...")
        user = User(name="Rec Test", email="rec_test@university.edu", password_hash="hash", role="FACULTY")
        db.session.add(user)
        db.session.flush()

        fac = Faculty(faculty_id="FAC_TEST_003", user_id=user.id, designation="Assistant Professor")
        db.session.add(fac)

        sk = Skill(name="Machine Learning Algorithms", category="Machine Learning")
        c = Course(title="Applied ML Bootcamp", provider="Coursera", category="Machine Learning", duration_hours=20.0)
        db.session.add_all([sk, c])
        db.session.flush()

        fs = FacultySkill(faculty_id="FAC_TEST_003", skill_id=sk.id)
        fs.update_level(38.0)
        cs = CourseSkill(course_id=c.id, skill_id=sk.id, target_gain=25.0)
        db.session.add_all([fs, cs])
        db.session.commit()

        recs = generate_personalized_recommendations("FAC_TEST_003")
        self.assertGreaterEqual(len(recs), 1)
        self.assertIn("Machine Learning", recs[0]['reason'])
        print(" -> PASSED: AI Recommendation matched gap with transparent rationale.")

    def test_05_gamification_points_and_badges(self):
        print("\n[TEST 5] Testing Gamification & Badges Engine...")
        user = User(name="Game Test", email="game_test@university.edu", password_hash="hash", role="FACULTY")
        db.session.add(user)
        db.session.flush()

        fac = Faculty(faculty_id="FAC_TEST_004", user_id=user.id, designation="Assistant Professor")
        db.session.add(fac)
        db.session.commit()

        pts = award_points("FAC_TEST_004", "course_completion", "Completed course")
        self.assertEqual(pts, 50)
        self.assertEqual(fac.total_points, 50)

        tr = TrainingRecord(
            faculty_id="FAC_TEST_004",
            title="Pedagogy FDP",
            provider="NPTEL",
            completion_status="Completed",
            duration_hours=20.0
        )
        db.session.add(tr)
        db.session.commit()

        evaluate_all_faculty_badges("FAC_TEST_004")
        self.assertEqual(fac.earned_badges.count(), 1)
        self.assertEqual(fac.earned_badges.first().badge.code, "FIRST_TRAINING")
        print(" -> PASSED: Points awarded (+50) and FIRST_TRAINING badge auto-unlocked.")

    def test_06_real_ml_pipeline(self):
        print("\n[TEST 6] Testing Real Machine Learning Pipeline...")
        sample_input = {
            'teaching_score': 85.0,
            'research_score': 40.0,
            'training_score': 65.0,
            'activity_score': 70.0,
            'avg_skill_level': 60.0,
            'experience_years': 4.0,
            'training_hours': 20.0,
            'research_outputs': 1.0,
            'student_feedback': 88.0
        }
        pred = predict_development_needs(sample_input)
        self.assertIn('predicted_category', pred)
        self.assertIn('confidence_percentage', pred)
        self.assertIn('class_probabilities', pred)
        self.assertIn('feature_importances', pred)
        print(f" -> PASSED: ML predicted '{pred['predicted_category']}' with {pred['confidence_percentage']}% confidence.")

if __name__ == '__main__':
    print("=" * 70)
    print(" PRJ_131 - AUTOMATED TEST SUITE EXECUTION")
    print("=" * 70)
    unittest.main(verbosity=2)
